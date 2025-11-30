"""
笔记生成主逻辑模块

基于模板和 LLM 生成完整的小红书风格笔记。
"""

from core.llm import chat
from core.prompts import SYSTEM_PROMPT, GENERATE_NOTE_PROMPT


def generate_full_note(product: str, template_name: str = "", model: str = None):
    """
    生成完整的小红书笔记
    
    Args:
        product: 商品/主题
        template_name: 模板名称（如果为空则随机选择）
        model: 模型名称（可选，完全由页面传进来）
    
    Returns:
        生成的完整笔记内容
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": GENERATE_NOTE_PROMPT.format(
            product=product,
            template_name=template_name if template_name != "随机选一个" else "爆款种草风格"
        )}
    ]
    
    return chat(messages, model=model)  # 模型完全由页面传进来


# 为了向后兼容，保留原有的 NoteGenerator 类
from typing import Optional, Dict, Any
from core.llm import get_client
from core.prompts import get_prompt_manager


class NoteGenerator:
    """
    笔记生成器（向后兼容）
    
    负责根据主题和模板生成完整的小红书风格笔记。
    """
    
    def __init__(self):
        """初始化笔记生成器"""
        self.llm_client = get_client()
        self.prompt_manager = get_prompt_manager()
        from .templates import get_template_manager
        self.template_manager = get_template_manager()
    
    def generate(
        self,
        topic: str,
        template_id: Optional[str] = None,
        custom_template: Optional[str] = None,
        additional_requirements: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        生成完整笔记（向后兼容）
        
        Args:
            topic: 笔记主题
            template_id: 模板ID（可选）
            custom_template: 自定义模板描述（可选）
            additional_requirements: 额外要求（可选）
            
        Returns:
            生成结果字典
        """
        # 使用新的生成函数
        template_name = ""
        if template_id:
            template_info = self.template_manager.get_template(template_id)
            template_name = template_info.get('name', '')
        
        if custom_template:
            template_name = custom_template
        
        try:
            generated_content = generate_full_note(
                product=topic,
                template_name=template_name,
                model=self.llm_client.model_name
            )
            
            # 提取标题和内容
            title = self._extract_title(generated_content)
            formatted_content = self._format_content(generated_content)
            
            return {
                'content': formatted_content,
                'title': title,
                'template_used': {
                    'id': template_id or 'random',
                    'name': template_name or '随机',
                    'category': '通用'
                },
                'metadata': {
                    'topic': topic,
                    'model': self.llm_client.model_name,
                    'temperature': self.llm_client.temperature
                }
            }
        except Exception as e:
            return {
                'content': f"生成失败: {str(e)}",
                'title': "生成失败",
                'template_used': {},
                'metadata': {},
                'error': str(e)
            }
    
    def _extract_title(self, content: str) -> str:
        """从生成内容中提取标题"""
        lines = content.strip().split('\n')
        if lines:
            first_line = lines[0].strip()
            if len(first_line) < 50:
                return first_line.replace('#', '').strip()
        return "未命名笔记"
    
    def _format_content(self, content: str) -> str:
        """格式化生成的内容"""
        content = content.replace('##', '').replace('#', '')
        lines = content.split('\n')
        formatted_lines = []
        for line in lines:
            line = line.strip()
            if line:
                formatted_lines.append(line)
            elif formatted_lines:
                formatted_lines.append('')
        return '\n'.join(formatted_lines)
    
    def batch_generate(self, topics: list, template_id: Optional[str] = None) -> list:
        """批量生成笔记"""
        results = []
        for topic in topics:
            result = self.generate(topic, template_id)
            results.append(result)
        return results
