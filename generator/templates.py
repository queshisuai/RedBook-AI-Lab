"""
小红书爆文模板管理模块

包含 50+ 种不同类型的小红书爆文模板，用于内容生成。
"""

# 50种爆文模板库
TEMPLATES = {
    "种草安利类": [
        "纯分享不踩雷！真香预警",
        "被种草后我直接囤了10个",
        "平价替代天花板",
        "小红书上爆火的XX，我先用为敬",
        "姐妹们冲就完事了！"
    ],
    "真实测评类": [
        "真实使用7天后，我来交作业了",
        "对比了5款后，我选了最香的那一款",
        "踩雷+真香全记录",
        "贵的贵在哪？便宜的又差在哪？",
        "油皮/干皮/敏皮实测"
    ],
    "日记体/日常碎片": [
        "今天也要元气满满的一天",
        "周末宅家仪式感",
        "一个人也要好好吃饭",
        "情绪低谷期自救记录",
        "失恋后第30天，我这样治愈自己"
    ],
    "反转翻车类": [
        "本来想吐槽，结果真香了",
        "被标题党骗了，但我原谅它",
        "买前生产力 vs 买后爱用物",
        "我以为只是智商税，结果……",
        "朋友让我别买，我还是没忍住"
    ],
    "清单干货类": [
        "2025年最值得入手的XX清单",
        "学生党/打工人必备平替",
        "300元以内搞定全年护肤",
        "新手入坑避雷指南",
        "双11必囤清单来啦！"
    ],
    "情绪价值类": [
        "治愈我整个秋天的颜色",
        "今天也要被自己感动一下",
        "成年人的快乐这么简单",
        "小确幸就是这些吧",
        "一个人也要好好生活呀"
    ],
    "穿搭/妆容教学": [
        "170cm显瘦穿搭公式",
        "矮个子/梨形身材救星",
        "5分钟懒人妆容",
        "通勤&约会两用look",
        "适合黄皮的显白色号"
    ],
    "宝藏店铺/城市打卡": [
        "这家店真的绝了！",
        "本地人才知道的宝藏餐厅",
        "周末去哪玩？这几个地方太绝",
        "人均50元吃到撑",
        "拍照出片率100%的咖啡馆"
    ]
}

# 快速获取所有模板名称（后面下拉框要用）
def get_all_template_names():
    """获取所有模板名称的扁平列表"""
    names = []
    for category, temps in TEMPLATES.items():
        names.extend(temps)
    return names

# 获取分类后模板（页面更好看）
def get_categorized_templates():
    """获取按分类组织的模板"""
    return TEMPLATES


# 为了向后兼容，保留原有的 TemplateManager 类
from typing import Dict, List, Any, Optional
import random


class TemplateManager:
    """
    模板管理器（向后兼容）
    
    管理所有小红书爆文模板，支持按类别查询和随机选择。
    """
    
    def __init__(self):
        """初始化模板管理器"""
        self.categories = list(TEMPLATES.keys())
    
    def get_all_templates(self, lang: str = 'zh') -> List[Dict[str, Any]]:
        """获取所有模板列表（向后兼容）"""
        results = []
        for category, templates in TEMPLATES.items():
            for template_name in templates:
                results.append({
                    'id': f"{category}_{template_name}",
                    'name': template_name,
                    'category': category
                })
        return results
    
    def get_templates_by_category(self, category: str, lang: str = 'zh') -> List[Dict[str, Any]]:
        """根据分类获取模板列表（向后兼容）"""
        if category in TEMPLATES:
            return [
                {
                    'id': f"{category}_{name}",
                    'name': name,
                    'category': category
                }
                for name in TEMPLATES[category]
            ]
        return []
    
    def get_template(self, template_id: str, lang: str = 'zh') -> Dict[str, Any]:
        """根据ID获取模板（向后兼容）"""
        for category, templates in TEMPLATES.items():
            for template_name in templates:
                if template_id == f"{category}_{template_name}":
                    return {
                        'name': template_name,
                        'category': category,
                        'structure': []
                    }
        return {}
    
    def get_categories(self, lang: str = 'zh') -> List[str]:
        """获取所有分类列表（向后兼容）"""
        return self.categories
    
    def get_random_template(self, lang: str = 'zh') -> Dict[str, Any]:
        """随机获取一个模板（向后兼容）"""
        category = random.choice(self.categories)
        template_name = random.choice(TEMPLATES[category])
        return {
            'name': template_name,
            'category': category,
            'structure': []
        }


# 全局单例实例
_template_manager_instance = None


def get_template_manager() -> TemplateManager:
    """
    获取全局模板管理器实例（单例模式）
    
    Returns:
        TemplateManager 实例
    """
    global _template_manager_instance
    if _template_manager_instance is None:
        _template_manager_instance = TemplateManager()
    return _template_manager_instance
