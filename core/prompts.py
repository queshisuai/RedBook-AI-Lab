"""
提示词集中管理模块

统一管理所有提示词模板，便于维护和修改。
"""

# 系统提示词（小红书百万粉丝宝藏博主风格）
SYSTEM_PROMPT = """你是小红书百万粉丝宝藏博主，笔记轻松5w–20w赞。

超级啰嗦＋细节爆炸＋疯狂换行＋狂用表情～必须写得又真实又长！"""

# 笔记生成提示词
GENERATE_NOTE_PROMPT = """用最啰嗦最真实最能上热门的风格，写一篇超详细小红书笔记！

商品/主题：{product}

模板方向：{template_name}

严格按下面结构输出，正文1300–1700字左右：

【标题】8个以内爆款标题

【正文】细节拉满！使用场景心理活动朋友反应多次回购平替对比全部写上！

【话题】12–15个精准话题

【封面图提示词】超详细Midjourney/Flux提示词

【最佳发布时间】周几几点+理由

现在开始写！"""


# 为了向后兼容，保留原有的类接口
import os
from typing import Optional, Dict, Any
from pathlib import Path


class PromptManager:
    """
    提示词管理器（向后兼容）
    
    负责加载和管理所有提示词模板文件。
    """
    
    def __init__(self, prompts_dir: str = "prompts"):
        """
        初始化提示词管理器
        
        Args:
            prompts_dir: 提示词文件目录
        """
        self.prompts_dir = Path(prompts_dir)
        self._prompts_cache: Dict[str, str] = {}
        self._load_all_prompts()
    
    def _load_all_prompts(self):
        """预加载所有提示词文件到缓存"""
        prompt_files = {
            'system': 'system.txt',
            'generate_note': 'generate_note.txt',
            'style_extract': 'style_extract.txt',
            'style_mimic': 'style_mimic.txt',
            'score_10d': 'score_10d.txt',
        }
        
        for key, filename in prompt_files.items():
            filepath = self.prompts_dir / filename
            if filepath.exists():
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self._prompts_cache[key] = f.read()
                except Exception as e:
                    print(f"警告：无法加载提示词文件 {filepath}: {e}")
                    self._prompts_cache[key] = ""
            else:
                self._prompts_cache[key] = ""
    
    def get(self, key: str, **kwargs) -> str:
        """获取提示词模板，支持变量替换"""
        template = self._prompts_cache.get(key, "")
        if not template:
            return f"提示词 '{key}' 未找到或为空"
        
        try:
            return template.format(**kwargs)
        except KeyError as e:
            print(f"警告：提示词模板中缺少变量 {e}")
            return template
        except Exception as e:
            print(f"警告：提示词格式化失败: {e}")
            return template
    
    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        return SYSTEM_PROMPT
    
    def get_generate_note_prompt(self, topic: str = "", template_type: str = "") -> str:
        """获取笔记生成提示词"""
        return GENERATE_NOTE_PROMPT.format(product=topic, template_name=template_type)
    
    def get_style_extract_prompt(self, note_content: str = "") -> str:
        """获取风格提取提示词"""
        return self.get('style_extract', note_content=note_content)
    
    def get_style_mimic_prompt(self, style_description: str = "", new_topic: str = "") -> str:
        """获取风格模仿提示词"""
        return self.get('style_mimic', style_description=style_description, new_topic=new_topic)
    
    def get_score_prompt(self, content: str = "") -> str:
        """获取评分提示词"""
        return self.get('score_10d', content=content)
    
    def reload(self):
        """重新加载所有提示词文件"""
        self._prompts_cache.clear()
        self._load_all_prompts()
        print("提示词已重新加载")


# 全局单例实例
_prompt_manager_instance: Optional[PromptManager] = None


def get_prompt_manager(prompts_dir: str = "prompts") -> PromptManager:
    """
    获取全局提示词管理器实例（单例模式）
    
    Args:
        prompts_dir: 提示词文件目录
        
    Returns:
        PromptManager 实例
    """
    global _prompt_manager_instance
    if _prompt_manager_instance is None:
        _prompt_manager_instance = PromptManager(prompts_dir)
    return _prompt_manager_instance
