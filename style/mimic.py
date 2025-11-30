"""
风格仿写模块

基于提取的风格特征，生成相同风格的新内容。
"""

from typing import Dict, Any, Optional
from core.llm import get_client, chat
from core.prompts import get_prompt_manager, GENERATE_NOTE_PROMPT
from .extractor import StyleExtractor


def generate_with_style(product: str, template_name: str, style_text: str, model: str = None):
    """
    关键函数：带着提取出的风格去生成新笔记
    
    Args:
        product: 商品/主题
        template_name: 模板名称
        style_text: 提取的风格特征文本
        model: 使用的模型（可选）
        
    Returns:
        生成的新笔记内容
    """
    messages = [
        {
            "role": "system", 
            "content": f"""你现在必须完全变成下面这位博主的语气和风格写作！

她的风格特征如下（必须100%遵守）：

{style_text}

"""
        },
        {
            "role": "user", 
            "content": GENERATE_NOTE_PROMPT.format(
                product=product,
                template_name=template_name if template_name != "随机选一个" else "爆款种草风格"
            )
        }
    ]
    return chat(messages, model=model)


# 为了向后兼容，保留原有的类接口
class StyleMimic:
    """
    风格仿写器
    
    根据提取的风格特征，生成相同风格的新内容。
    """
    
    def __init__(self):
        """初始化风格仿写器"""
        self.llm_client = get_client()
        self.prompt_manager = get_prompt_manager()
        self.extractor = StyleExtractor()
    
    def mimic(
        self,
        reference_content: str,
        new_topic: str,
        extract_style: bool = True,
        style_features: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        基于参考内容生成相同风格的新内容
        
        Args:
            reference_content: 参考笔记内容
            new_topic: 新主题
            extract_style: 是否先提取风格（如果为False，需提供style_features）
            style_features: 风格特征（如果extract_style为False，必须提供）
            
        Returns:
            生成结果字典，包含：
            - content: 生成的新内容
            - title: 提取的标题
            - style_features: 使用的风格特征
            - metadata: 元数据
        """
        # 提取风格特征
        if extract_style:
            style_features = self.extractor.extract(reference_content)
        elif style_features is None:
            raise ValueError("如果 extract_style 为 False，必须提供 style_features")
        
        # 格式化风格描述
        style_description = self._format_style_for_prompt(style_features)
        
        # 获取系统提示词
        system_prompt = self.prompt_manager.get_system_prompt()
        
        # 获取风格模仿提示词
        user_prompt = self.prompt_manager.get_style_mimic_prompt(
            style_description=style_description,
            new_topic=new_topic
        )
        
        # 调用 LLM 生成
        try:
            generated_content = self.llm_client.generate(
                prompt=user_prompt,
                system=system_prompt
            )
            
            # 提取标题
            title = self._extract_title(generated_content)
            
            # 格式化内容
            formatted_content = self._format_content(generated_content)
            
            return {
                'content': formatted_content,
                'title': title,
                'style_features': style_features,
                'metadata': {
                    'new_topic': new_topic,
                    'model': self.llm_client.model_name,
                    'temperature': self.llm_client.temperature
                }
            }
            
        except Exception as e:
            return {
                'content': f"生成失败: {str(e)}",
                'title': "生成失败",
                'style_features': style_features,
                'metadata': {},
                'error': str(e)
            }
    
    def _format_style_for_prompt(self, style_features: Dict[str, Any]) -> str:
        """
        将风格特征格式化为提示词
        
        Args:
            style_features: 风格特征字典
            
        Returns:
            格式化的风格描述文本
        """
        desc = "参考风格特征：\n\n"
        
        # 语言风格和语气
        desc += f"语言风格：{style_features.get('language_style', '轻松活泼')}\n"
        desc += f"语气特点：{style_features.get('tone', '亲切自然')}\n"
        
        # 表情使用
        emoji_info = f"表情使用：{style_features.get('emoji_usage', '适中')}"
        if style_features.get('unique_emojis'):
            emoji_list = ', '.join(style_features['unique_emojis'][:5])
            emoji_info += f"（常用表情：{emoji_list}）"
        desc += emoji_info + "\n"
        
        # 分段和句式
        desc += f"分段风格：{style_features.get('paragraph_style', '短段落')} "
        desc += f"（平均段落长度约 {style_features.get('avg_paragraph_length', 50)} 字）\n"
        desc += f"句式特点：{style_features.get('sentence_structure', '简洁明了')}\n"
        
        # 互动方式
        desc += f"互动引导：{style_features.get('interaction_style', '鼓励互动')}\n"
        
        # 整体描述
        if style_features.get('overall_description'):
            desc += f"\n整体风格描述：\n{style_features['overall_description']}\n"
        
        # 统计信息
        desc += f"\n参考数据：\n"
        desc += f"- 表情密度：{style_features.get('emoji_density', 0):.1f} 个/100字\n"
        desc += f"- 感叹号使用：{style_features.get('exclamation_usage', 0)} 次\n"
        desc += f"- 问号使用：{style_features.get('question_usage', 0)} 次\n"
        
        return desc
    
    def _extract_title(self, content: str) -> str:
        """
        从生成内容中提取标题
        
        Args:
            content: 生成的内容
            
        Returns:
            提取的标题
        """
        lines = content.strip().split('\n')
        if lines:
            first_line = lines[0].strip()
            if len(first_line) < 50:
                return first_line.replace('#', '').strip()
        return "未命名笔记"
    
    def _format_content(self, content: str) -> str:
        """
        格式化生成的内容
        
        Args:
            content: 原始生成内容
            
        Returns:
            格式化后的内容
        """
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
    
    def batch_mimic(
        self,
        reference_content: str,
        new_topics: list
    ) -> list:
        """
        批量生成相同风格的内容
        
        Args:
            reference_content: 参考内容
            new_topics: 新主题列表
            
        Returns:
            生成结果列表
        """
        # 先提取一次风格
        style_features = self.extractor.extract(reference_content)
        
        # 批量生成
        results = []
        for topic in new_topics:
            result = self.mimic(
                reference_content="",  # 不再需要，因为已经提取了风格
                new_topic=topic,
                extract_style=False,
                style_features=style_features
            )
            results.append(result)
        
        return results
