"""
风格提取模块

从单篇笔记中提取风格特征，包括语气、表情使用、分段方式等。
"""

from typing import Dict, Any, List
from core.llm import get_client, chat
from core.prompts import get_prompt_manager
import re

# 风格提取提示词
STYLE_EXTRACT_PROMPT = """请仔细分析下面这篇小红书笔记的作者写作风格，提取成可复用的特征清单。

只输出以下纯文本格式（严禁加解释）：

语气：xxx

常用表情：xxx

分段习惯：xxx

句长特点：xxx

开头方式：xxx

结尾方式：xxx

废话程度：xxx

情绪强度：xxx

典型句式：列出3-5句她最爱用的句式或口头禅

正文如下：

{text}"""


def extract_style_from_text(text: str, model: str = None) -> str:
    """
    从文本中提取风格特征
    
    Args:
        text: 要分析的笔记文本
        model: 使用的模型（可选）
        
    Returns:
        提取的风格特征文本
    """
    messages = [
        {"role": "system", "content": "你现在是小红书写作风格分析专家，极度严谨。"},
        {"role": "user", "content": STYLE_EXTRACT_PROMPT.format(text=text)}
    ]
    return chat(messages, model=model)


# 为了向后兼容，保留原有的类接口
class StyleExtractor:
    """
    风格提取器
    
    从给定的笔记内容中提取风格特征，用于后续的风格仿写。
    """
    
    def __init__(self):
        """初始化风格提取器"""
        self.llm_client = get_client()
        self.prompt_manager = get_prompt_manager()
    
    def extract(self, note_content: str) -> Dict[str, Any]:
        """
        从笔记中提取风格特征
        
        Args:
            note_content: 笔记内容文本
            
        Returns:
            风格特征字典，包含：
            - language_style: 语言风格（正式/轻松/活泼等）
            - tone: 语气（亲切/专业/幽默等）
            - emoji_usage: 表情使用习惯
            - paragraph_style: 分段风格
            - sentence_structure: 句式特点
            - keywords: 常用关键词
            - interaction_style: 互动引导方式
            - overall_description: 整体风格描述
        """
        # 先进行基础统计
        basic_stats = self._analyze_basic_stats(note_content)
        
        # 使用 LLM 进行深度分析
        llm_analysis = self._llm_extract_style(note_content)
        
        # 合并结果
        style_features = {
            **basic_stats,
            **llm_analysis
        }
        
        return style_features
    
    def _analyze_basic_stats(self, content: str) -> Dict[str, Any]:
        """
        基础统计分析
        
        Args:
            content: 笔记内容
            
        Returns:
            基础统计信息
        """
        # 统计表情符号
        emoji_pattern = re.compile(
            r'[\U0001F300-\U0001F9FF]|'  # 表情符号
            r'[\U0001F600-\U0001F64F]|'  # 表情符号
            r'[\U0001F680-\U0001F6FF]|'  # 交通和地图符号
            r'[\u2600-\u26FF]|'          # 杂项符号
            r'[\u2700-\u27BF]'           # 装饰符号
        )
        emojis = emoji_pattern.findall(content)
        emoji_count = len(emojis)
        unique_emojis = list(set(emojis))
        
        # 统计段落
        paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
        paragraph_count = len(paragraphs)
        avg_paragraph_length = sum(len(p) for p in paragraphs) / max(paragraph_count, 1)
        
        # 统计句子
        sentences = re.split(r'[。！？.!?]', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_count = len(sentences)
        avg_sentence_length = sum(len(s) for s in sentences) / max(sentence_count, 1)
        
        # 统计标点使用
        exclamation_count = content.count('！') + content.count('!')
        question_count = content.count('？') + content.count('?')
        
        return {
            'emoji_count': emoji_count,
            'unique_emojis': unique_emojis[:10],  # 最多显示10个
            'emoji_density': emoji_count / max(len(content), 1) * 100,  # 每100字符的表情数
            'paragraph_count': paragraph_count,
            'avg_paragraph_length': round(avg_paragraph_length, 1),
            'sentence_count': sentence_count,
            'avg_sentence_length': round(avg_sentence_length, 1),
            'exclamation_usage': exclamation_count,
            'question_usage': question_count,
            'total_length': len(content)
        }
    
    def _llm_extract_style(self, content: str) -> Dict[str, Any]:
        """
        使用 LLM 提取风格特征
        
        Args:
            content: 笔记内容
            
        Returns:
            LLM 分析的风格特征
        """
        # 获取风格提取提示词
        prompt = self.prompt_manager.get_style_extract_prompt(note_content=content)
        system_prompt = self.prompt_manager.get_system_prompt()
        
        try:
            response = self.llm_client.generate(
                prompt=prompt,
                system=system_prompt
            )
            
            # 解析 LLM 返回的结构化数据
            # 这里简化处理，实际可以要求 LLM 返回 JSON 格式
            return self._parse_llm_response(response)
            
        except Exception as e:
            print(f"LLM 风格提取失败: {e}")
            return {
                'language_style': '未知',
                'tone': '未知',
                'overall_description': f'提取失败: {str(e)}'
            }
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """
        解析 LLM 返回的风格描述
        
        Args:
            response: LLM 返回的文本
            
        Returns:
            解析后的风格特征字典
        """
        # 尝试提取关键信息
        features = {
            'language_style': '轻松活泼',
            'tone': '亲切自然',
            'emoji_usage': '适中',
            'paragraph_style': '短段落',
            'sentence_structure': '简洁明了',
            'keywords': [],
            'interaction_style': '鼓励互动',
            'overall_description': response[:500]  # 截取前500字符作为描述
        }
        
        # 简单的关键词提取（可以根据需要改进）
        if '正式' in response or '专业' in response:
            features['language_style'] = '正式专业'
        elif '轻松' in response or '活泼' in response:
            features['language_style'] = '轻松活泼'
        elif '幽默' in response or '搞笑' in response:
            features['language_style'] = '幽默风趣'
        
        if '亲切' in response or '温暖' in response:
            features['tone'] = '亲切温暖'
        elif '专业' in response or '权威' in response:
            features['tone'] = '专业权威'
        elif '幽默' in response:
            features['tone'] = '幽默诙谐'
        
        return features
    
    def format_style_description(self, style_features: Dict[str, Any]) -> str:
        """
        将风格特征格式化为可读的描述文本
        
        Args:
            style_features: 风格特征字典
            
        Returns:
            格式化的风格描述文本
        """
        desc = "风格特征分析：\n\n"
        
        desc += f"语言风格：{style_features.get('language_style', '未知')}\n"
        desc += f"语气特点：{style_features.get('tone', '未知')}\n"
        desc += f"表情使用：{style_features.get('emoji_usage', '未知')} "
        desc += f"（共 {style_features.get('emoji_count', 0)} 个表情符号）\n"
        desc += f"分段风格：{style_features.get('paragraph_style', '未知')} "
        desc += f"（共 {style_features.get('paragraph_count', 0)} 段）\n"
        desc += f"句式特点：{style_features.get('sentence_structure', '未知')}\n"
        
        if style_features.get('overall_description'):
            desc += f"\n整体描述：\n{style_features['overall_description']}\n"
        
        return desc
