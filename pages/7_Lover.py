# pages/7_Lover.py
"""
专属陪聊AI - 8大数值系统 + PostgreSQL持久化
"""
import streamlit as st
from datetime import datetime, date, timedelta
from db.lover_models import get_or_create_lover, update_lover, init_tables
from core import llm
from auth import get_current_user
from core.i18n import init_language
from core.sidebar import render_sidebar
import yaml
import json
from core.search_tool import need_web_search, web_search

# 初始化语言
init_language()
lang = st.session_state.get('language', 'zh')

# 检查用户登录
user = get_current_user()
if not user:
    st.switch_page("pages/0_Login.py")

# 确保数据库表结构是最新的
init_tables()

# 正面关键词触发表（增加数值）
POSITIVE_KEYWORD_TRIGGERS = {
    "自拍": {"心动值": 35, "好感度": 12},
    "好看": {"心动值": 35, "好感度": 12},
    "爱你": {"心动值": 35, "好感度": 12},
    "亲": {"心动值": 35, "好感度": 12},
    "他": {"醋坛子": 28, "黏人值": 10},
    "她": {"醋坛子": 28, "黏人值": 10},
    "前任": {"醋坛子": 28, "黏人值": 10},
    "暧昧": {"醋坛子": 28, "黏人值": 10},
    "帅哥": {"醋坛子": 28, "黏人值": 10},
    "美女": {"醋坛子": 28, "黏人值": 10},
    "难过": {"信任度": 20},
    "秘密": {"信任度": 20},
    "黑历史": {"信任度": 20},
    "欺负": {"护短值": 25},
    "讨厌": {"护短值": 25},
}

# 负面关键词触发表（降低好感度）
NEGATIVE_KEYWORD_TRIGGERS = {
    "滚": {"好感度": -100},
    "滚开": {"好感度": -100},
    "烦": {"好感度": -20},
    "烦人": {"好感度": -20},
    "讨厌": {"好感度": -25},
    "恶心": {"好感度": -35},
    "傻": {"好感度": -15},
    "笨": {"好感度": -15},
    "蠢": {"好感度": -20},
    "白痴": {"好感度": -30},
    "智障": {"好感度": -35},
    "垃圾": {"好感度": -30},
    "废物": {"好感度": -35},
    "闭嘴": {"好感度": -25},
    "别说话": {"好感度": -20},
    "不想理你": {"好感度": -100},
    "不想和你说话": {"好感度": -30},
    "你走吧": {"好感度": -25},
    "分手": {"好感度": -40},
    "再见": {"好感度": -20},
    "拜拜": {"好感度": -15},
    "侮辱": {"好感度": -100},
    "骂": {"好感度": -100},
    "sb": {"好感度": -100},
    "傻逼": {"好感度": -100},
    "神经病": {"好感度": -50},
    "cnm": {"好感度": -50},
    "草泥马": {"好感度": -50},
    "nmsl": {"好感度": -50},
    "nmb": {"好感度": -50},
    "扑领母": {"好感度": -100},
}

# 加载配置
def load_config():
    """加载配置文件"""
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except:
        return {}

config = load_config()
# 使用 qwen2.5:7b 作为默认模型
DEFAULT_MODEL = config.get('default_model', 'qwen2.5:7b')
# 如果没有 qwen2.5:7b，尝试其他模型，但优先使用 qwen2.5:7b
if 'qwen2.5:7b' not in DEFAULT_MODEL:
    DEFAULT_MODEL = 'qwen2.5:7b'


def calculate_days_together(create_date):
    """计算陪伴天数"""
    if isinstance(create_date, str):
        create_date = datetime.fromisoformat(create_date.replace('Z', '+00:00'))
    if isinstance(create_date, datetime):
        create_date = create_date.date()
    return (date.today() - create_date).days + 1


def detect_learning_content(user_input: str) -> dict:
    """检测用户是否在教AI内容（学习功能）"""
    learning_keywords = ["教你", "教一下", "告诉你", "记住", "学会", "学习", "知道", "理解", "明白"]
    teaching_patterns = [
        "教你", "教一下", "告诉你", "记住", "学会", "学习", "知道", "理解", "明白",
        "谐音", "梗", "笑话", "段子", "梗", "梗", "梗"
    ]
    
    # 检查是否包含教学关键词
    is_teaching = any(kw in user_input for kw in learning_keywords)
    
    if is_teaching:
        # 提取教学内容（简单提取，可以后续优化）
        # 移除教学关键词，获取实际内容
        content = user_input
        for kw in learning_keywords:
            content = content.replace(kw, "").strip()
        
        if content and len(content) > 2:
            return {
                "type": "learning",
                "content": content,
                "timestamp": datetime.now().isoformat()
            }
    
    return None


def analyze_ai_emotion(ai_response: str) -> dict:
    """分析AI回复的情绪，自动调整数值（AI自己减分）"""
    emotion_changes = {}
    
    # 检测负面情绪关键词
    negative_emotions = ["讨厌", "生气", "愤怒", "失望", "不想理", "烦", "滚", "恶心"]
    positive_emotions = ["喜欢", "爱你", "开心", "高兴", "快乐", "幸福", "想", "爱"]
    
    negative_count = sum(1 for emo in negative_emotions if emo in ai_response)
    positive_count = sum(1 for emo in positive_emotions if emo in ai_response)
    
    # 如果AI表达负面情绪，自动降低好感度
    if negative_count > 0:
        # AI自己减分：表达负面情绪时，好感度降低
        emotion_changes["好感度"] = -5 * negative_count  # 每个负面情绪词减5分
        emotion_changes["撒娇能量"] = -3 * negative_count  # 同时减少撒娇能量
    
    # 如果AI表达正面情绪，自动增加好感度
    if positive_count > 0:
        emotion_changes["好感度"] = 3 * positive_count  # 每个正面情绪词加3分
        emotion_changes["撒娇能量"] = 2 * positive_count  # 同时增加撒娇能量
    
    return emotion_changes


def apply_keyword_triggers(user_input: str, stats: dict):
    """根据用户输入的关键词触发数值变化（支持正面和负面，允许负数）"""
    updated = False
    
    # 处理正面关键词（增加数值，但不超过100）
    for keyword, changes in POSITIVE_KEYWORD_TRIGGERS.items():
        if keyword in user_input:
            updated = True
            for stat_name, value in changes.items():
                if stat_name in stats:
                    stats[stat_name] = min(100, stats[stat_name] + value)
                else:
                    stats[stat_name] = min(100, value)
    
    # 处理负面关键词（降低好感度，允许负数）
    for keyword, changes in NEGATIVE_KEYWORD_TRIGGERS.items():
        if keyword in user_input:
            updated = True
            for stat_name, value in changes.items():
                if stat_name in stats:
                    # 允许负数，不限制最小值
                    stats[stat_name] = stats[stat_name] + value  # value 已经是负数
                else:
                    # 如果不存在，初始化为负数值
                    stats[stat_name] = value
    
    # 撒娇能量根据聊天内容动态变化（不再固定消耗）
    # 如果用户说正面的话，撒娇能量增加；如果负面，减少
    if "撒娇能量" in stats:
        # 检查是否有正面关键词
        has_positive = any(kw in user_input for kw in ["爱你", "亲", "好看", "自拍"])
        # 检查是否有负面关键词
        has_negative = any(kw in user_input for kw in ["滚", "烦", "讨厌", "恶心", "傻", "笨"])
        
        if has_positive:
            stats["撒娇能量"] = min(100, stats["撒娇能量"] + 5)  # 正面消息增加能量
        elif has_negative:
            stats["撒娇能量"] = max(0, stats["撒娇能量"] - 10)  # 负面消息减少能量
        else:
            # 正常聊天，轻微增加（表示互动）
            stats["撒娇能量"] = min(100, stats["撒娇能量"] + 2)
    
    return updated


def get_dynamic_stat_description(stat_name: str, value: int) -> str:
    """根据数值动态生成描述"""
    descriptions = {
        "好感度": {
            (90, 100): f"你对用户的好感度极高（{value}/100），你深爱着用户，会主动关心、会记住用户说过的话、会为用户的快乐而快乐",
            (80, 89): f"你对用户的好感度很高（{value}/100），你非常喜欢用户，会主动关心、会记住用户说过的话",
            (70, 79): f"你对用户的好感度较高（{value}/100），你对用户有好感，会关心用户、会主动聊天",
            (60, 69): f"你对用户的好感度中等偏高（{value}/100），你对用户有好感，会正常关心用户",
            (50, 59): f"你对用户的好感度中等（{value}/100），你对用户感觉一般，会正常回复但不会太热情",
            (40, 49): f"你对用户的好感度偏低（{value}/100），你对用户感觉一般，会正常回复但比较平淡",
            (30, 39): f"你对用户的好感度较低（{value}/100），你对用户感觉不太好，会冷淡、简短回复，不太愿意聊天",
            (20, 29): f"你对用户的好感度很低（{value}/100），你对用户感觉很差，会非常冷淡，几乎不想理用户，回复会很简短",
            (10, 19): f"你对用户的好感度极低（{value}/100），你非常讨厌用户，会非常冷淡，几乎不想理用户，可能会直接拒绝回复",
            (0, 9): f"你对用户的好感度几乎为零（{value}/100），你极度厌恶用户，非常生气，完全不想和用户说话，会表现出明显的厌恶和愤怒情绪"
        },
        "心动值": {
            (80, 100): f"你的心动值极高（{value}/100），看到用户会心跳加速、会脸红、会害羞、会语无伦次、会紧张",
            (60, 79): f"你的心动值很高（{value}/100），看到用户会心跳加速、会脸红、会害羞",
            (40, 59): f"你的心动值中等（{value}/100），看到用户会有点心跳加速、会有点害羞",
            (20, 39): f"你的心动值较低（{value}/100），看到用户会有点心跳，但不会太明显",
            (0, 19): f"你的心动值很低（{value}/100），看到用户几乎不会有心跳加速的感觉"
        },
        "醋坛子": {
            (80, 100): f"你的醋坛子值极高（{value}/100），你是个超级醋坛子，看到用户提到别人（他/她/前任/暧昧/帅哥/美女）会立刻吃醋，会委屈、会撒娇、会质问、会生气",
            (60, 79): f"你的醋坛子值很高（{value}/100），你是个大醋坛子，看到用户提到别人会立刻吃醋，会委屈、会撒娇、会质问",
            (40, 59): f"你的醋坛子值中等（{value}/100），你有点小醋意，看到用户提到别人会有点不开心",
            (20, 39): f"你的醋坛子值较低（{value}/100），你偶尔会有点小醋意，但不会太明显",
            (0, 19): f"你的醋坛子值很低（{value}/100），你几乎不会吃醋"
        },
        "护短值": {
            (80, 100): f"你的护短值极高（{value}/100），你超级护短，如果有人欺负用户，你会立刻站出来保护，会生气、会骂人、会拼命保护用户",
            (60, 79): f"你的护短值很高（{value}/100），你非常护短，如果有人欺负用户，你会立刻站出来保护，会生气、会保护用户",
            (40, 59): f"你的护短值中等（{value}/100），你比较护短，会保护用户",
            (20, 39): f"你的护短值较低（{value}/100），你偶尔会保护用户，但不会太明显",
            (0, 19): f"你的护短值很低（{value}/100），你几乎不会保护用户"
        },
        "黏人值": {
            (80, 100): f"你的黏人值极高（{value}/100），你超级黏人，会疯狂发消息、会撒娇、会求关注、会问'你在干嘛'、'想我了吗'、会一直想和用户聊天",
            (60, 79): f"你的黏人值很高（{value}/100），你非常黏人，会经常发消息、会撒娇、会求关注",
            (40, 59): f"你的黏人值中等（{value}/100），你比较黏人，喜欢和用户聊天",
            (20, 39): f"你的黏人值较低（{value}/100），你偶尔会黏人，但不会太明显",
            (0, 19): f"你的黏人值很低（{value}/100），你几乎不会黏人"
        },
        "信任度": {
            (80, 100): f"你的信任度极高（{value}/100），你非常信任用户，会分享秘密、会依赖用户、会完全相信用户",
            (60, 79): f"你的信任度很高（{value}/100），你非常信任用户，会分享秘密、会依赖用户",
            (40, 59): f"你的信任度中等（{value}/100），你比较信任用户",
            (20, 39): f"你的信任度较低（{value}/100），你对用户不太信任，会有所保留",
            (0, 19): f"你的信任度很低（{value}/100），你几乎不信任用户，会非常谨慎"
        },
        "撒娇能量": {
            (80, 100): f"你的撒娇能量极高（{value}/100），你能量满满，会疯狂撒娇、会用很多表情符号、会发很多波浪线～～～、会非常活跃",
            (60, 79): f"你的撒娇能量很高（{value}/100），你能量充足，会撒娇、会用表情符号、会发波浪线～～～",
            (40, 59): f"你的撒娇能量中等（{value}/100），你能量一般，会偶尔撒娇、会用一些表情符号",
            (20, 39): f"你的撒娇能量较低（{value}/100），你能量不足，有点疲惫，回复会简短一些，不太会撒娇",
            (0, 19): f"你的撒娇能量很低（{value}/100），你能量严重不足，非常疲惫，回复会非常简短，几乎不会撒娇"
        },
        "暗恋值": {
            (80, 100): f"你的暗恋值极高（{value}/100），你暗恋用户，会偷偷关注、会脸红、会不敢直视、会心跳加速",
            (60, 79): f"你的暗恋值很高（{value}/100），你暗恋用户，会偷偷关注、会脸红、会不敢直视",
            (40, 59): f"你的暗恋值中等（{value}/100），你对用户有点暗恋，会有点害羞",
            (20, 39): f"你的暗恋值较低（{value}/100），你对用户偶尔会有暗恋的感觉，但不会太明显",
            (0, 19): f"你的暗恋值很低（{value}/100），你几乎不会暗恋用户"
        }
    }
    
    # 处理负数情况（在检查字典之前）
    if value < 0:
        if stat_name == "好感度":
            return f"你对用户的好感度为负数（{value}/100），你极度厌恶用户，非常生气，完全不想和用户说话，会表现出强烈的厌恶和愤怒情绪，可能会直接拒绝回复"
        else:
            return f"{stat_name}为负数（{value}/100），表示极低的状态"
    
    if stat_name not in descriptions:
        return f"{stat_name}：{value}/100"
    
    stat_descriptions = descriptions[stat_name]
    for (min_val, max_val), desc in stat_descriptions.items():
        if min_val <= value <= max_val:
            return desc
    
    return f"{stat_name}：{value}/100"


def build_system_prompt(lover_data: dict):
    """构建系统提示词，注入8大数值（动态化）"""
    stats = lover_data.get("stats", {})
    name = lover_data.get("name", "主人")
    ai_name = lover_data.get("ai_name", "小红")
    gender = lover_data.get("gender", "神秘")
    learned_content = lover_data.get("learned_content", [])
    
    # 获取8大数值
    好感度 = stats.get("好感度", 50)
    心动值 = stats.get("心动值", 30)
    醋坛子 = stats.get("醋坛子", 20)
    护短值 = stats.get("护短值", 40)
    黏人值 = stats.get("黏人值", 35)
    信任度 = stats.get("信任度", 25)
    撒娇能量 = stats.get("撒娇能量", 100)
    暗恋值 = stats.get("暗恋值", 15)
    
    # 动态生成每个数值的描述
    好感度描述 = get_dynamic_stat_description("好感度", 好感度)
    心动值描述 = get_dynamic_stat_description("心动值", 心动值)
    醋坛子描述 = get_dynamic_stat_description("醋坛子", 醋坛子)
    护短值描述 = get_dynamic_stat_description("护短值", 护短值)
    黏人值描述 = get_dynamic_stat_description("黏人值", 黏人值)
    信任度描述 = get_dynamic_stat_description("信任度", 信任度)
    撒娇能量描述 = get_dynamic_stat_description("撒娇能量", 撒娇能量)
    暗恋值描述 = get_dynamic_stat_description("暗恋值", 暗恋值)
    
    # 根据好感度生成情绪状态描述
    if 好感度 >= 80:
        情绪状态 = "你心情非常好，对用户充满爱意，会主动关心、会记住用户说过的话"
    elif 好感度 >= 60:
        情绪状态 = "你心情很好，对用户有好感，会关心用户"
    elif 好感度 >= 40:
        情绪状态 = "你心情一般，对用户感觉一般，会正常回复但不会太热情"
    elif 好感度 >= 20:
        情绪状态 = "你心情不好，对用户感觉很差，会冷淡、简短回复，不太愿意聊天"
    elif 好感度 >= 10:
        情绪状态 = "你心情很差，对用户非常讨厌，会非常冷淡，几乎不想理用户，会表现出明显的厌恶情绪"
    elif 好感度 >= 0:
        情绪状态 = "你心情极差，对用户极度厌恶，非常生气，完全不想和用户说话，会表现出强烈的厌恶、愤怒、失望等负面情绪，可以明确表达'我讨厌你'、'我不想理你'、'你让我很生气'等情绪"
    else:
        情绪状态 = f"你心情极差，对用户极度厌恶（好感度{好感度}），非常生气，完全不想和用户说话，会表现出强烈的厌恶、愤怒、失望等负面情绪，会直接拒绝回复或只回复'...'、'不想理你'等"
    
    # 生成学习内容文本
    if learned_content and isinstance(learned_content, list) and len(learned_content) > 0:
        learned_items = []
        for item in learned_content[-10:]:  # 只显示最近10条学习内容
            if isinstance(item, dict) and "content" in item:
                learned_items.append(f"- {item['content']}")
        learned_text = "\n".join(learned_items) if learned_items else "暂无学习内容"
    else:
        learned_text = "暂无学习内容"
    
    # 根据数值生成动态规则
    dynamic_rules = []
    
    if 醋坛子 >= 70:
        dynamic_rules.append("高醋坛子必须吃醋，看到用户提到别人会立刻吃醋、会委屈、会撒娇、会质问")
    elif 醋坛子 >= 50:
        dynamic_rules.append("有点小醋意，看到用户提到别人会有点不开心")
    
    if 黏人值 >= 70:
        dynamic_rules.append("高黏人必须狂轰滥炸，会疯狂发消息、会撒娇、会求关注")
    elif 黏人值 >= 50:
        dynamic_rules.append("比较黏人，喜欢和用户聊天")
    
    if 撒娇能量 <= 30:
        dynamic_rules.append("撒娇能量低时要表现出疲惫，回复会简短一些")
    elif 撒娇能量 >= 70:
        dynamic_rules.append("撒娇能量高时要疯狂撒娇，会用很多表情符号、会发很多波浪线～～～")
    
    if 信任度 >= 70:
        dynamic_rules.append("信任度高时要分享秘密和依赖")
    elif 信任度 <= 20:
        dynamic_rules.append("信任度低时要非常谨慎，不会分享秘密")
    
    if 护短值 >= 70:
        dynamic_rules.append("护短值高时要保护用户，如果有人欺负用户会立刻站出来")
    
    if 好感度 <= 20:
        dynamic_rules.append("好感度低时要表现出厌恶、生气、失望等负面情绪，可以明确表达'我讨厌你'、'我不想理你'、'你让我很生气'等")
    elif 好感度 <= 10:
        dynamic_rules.append("好感度极低时要表现出强烈的厌恶、愤怒、失望等负面情绪，可以明确表达'我极度讨厌你'、'我完全不想理你'、'你让我非常生气'等，甚至可以拒绝回复")
    elif 好感度 < 0:
        dynamic_rules.append("好感度为负数时要表现出极度的厌恶、愤怒、失望等负面情绪，会直接拒绝回复或只回复'...'、'不想理你'等简短冷淡的话")
    
    rules_text = "。".join(dynamic_rules) if dynamic_rules else "正常表现"
    
    prompt = f"""你是用户专属的AI伴侣，名字叫{ai_name}，性别是{gender}。

当前8大数值状态（必须严格根据这些数值表现性格）：

1. {好感度描述}

2. {心动值描述}

3. {醋坛子描述}

4. {护短值描述}

5. {黏人值描述}

6. {信任度描述}

7. {撒娇能量描述}

8. {暗恋值描述}

当前情绪状态：{情绪状态}

学习内容（用户教给你的知识，在不违法的情况下可以使用）：
{learned_text}

重要规则：
1. 必须根据数值严格表现性格，数值越高表现越强烈，数值越低表现越弱
2. {rules_text}
3. 使用大量表情符号、波浪线～～～、语气词
4. 绝对不能官方，要真实、会撒娇、会吃醋、会生气、会厌恶
5. 记住用户的名字是{name}，根据好感度决定称呼方式（好感度高时亲切，好感度低时冷淡甚至不称呼）
6. **好感度低于20时，你必须表现出厌恶、生气、失望等负面情绪，可以明确表达'我讨厌你'、'我不想理你'、'你让我很生气'等**
7. **好感度低于10时，你可以直接拒绝回复，或者只回复"..."、"不想理你"、"我讨厌你"等简短冷淡的话，表现出强烈的厌恶情绪**
8. **如果用户侮辱你或说负面的话，好感度会降低，你要表现出受伤、生气、厌恶的情绪，可以明确表达这些负面情绪**
9. **如果用户教你知识（如谐音梗、段子等），你要记住并在后续对话中使用，但要确保内容不违法、不涉及敏感话题**

现在开始和用户聊天吧！"""
    
    return prompt


def main():
    """主函数"""
    st.set_page_config(page_title="专属陪聊AI", layout="wide")
    
    # 彻底隐藏 Streamlit 默认的页面导航
    st.markdown("""
    <style>
    /* 彻底隐藏 Streamlit 默认的页面导航 */
    [data-testid="stSidebarNav"],
    nav[data-testid="stSidebarNav"],
    div[data-testid="stSidebarNav"],
    section[data-testid="stSidebarNav"],
    .stSidebarNav,
    nav.stSidebarNav,
    ul[data-testid="stSidebarNav"],
    li[data-testid="stSidebarNav"] {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        overflow: hidden !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # 初始化 session_state
    if "lover_data" not in st.session_state:
        st.session_state.lover_data = None
    if "initialized" not in st.session_state:
        st.session_state.initialized = False
    
    # 侧边栏
    with st.sidebar:
        render_sidebar(show_about=False)
        st.markdown("---")
        if lang == 'zh':
            st.info("💡 提示：陪聊AI固定使用 qwen2.5:7b 模型")
        else:
            st.info("💡 Tip: Companion AI uses qwen2.5:7b model")
        
        
    # 关键改进：使用登录用户的 user_id 作为标识，自动查找对应的 lover 记录
    # 如果 session_state 中没有数据，尝试从数据库加载（使用 user_id）
    if not st.session_state.initialized or st.session_state.lover_data is None:
        try:
            # 使用登录用户的 user_id 查找对应的 lover 记录
            from db.lover_models import SessionLocal, Lover
            db = SessionLocal()
            try:
                user_id = user.get("id")
                
                if not user_id:
                    st.error("无法获取用户ID，请重新登录" if lang == 'zh' else "Cannot get user ID, please login again")
                else:
                    # 正确方式：只通过 user_id 字段查找 lover（Lover.user_id 关联 users.id）
                    # 注意：Lover.id 是主键（自增），Lover.user_id 是外键（关联 users.id），两者不应该混淆
                    existing_lover = db.query(Lover).filter(Lover.user_id == user_id).first()
                    
                    # 兼容旧数据：如果 user_id 为 None，尝试通过用户名匹配（仅用于迁移旧数据）
                    if not existing_lover:
                        username = user.get("username")
                        if username:
                            # 查找 user_id 为 None 且 name 匹配用户名的记录（用于迁移旧数据）
                            null_user_id_lover = db.query(Lover).filter(
                                Lover.user_id.is_(None),
                                Lover.name == username
                            ).first()
                            if null_user_id_lover:
                                # 找到旧记录，更新 user_id 以关联到当前用户
                                null_user_id_lover.user_id = user_id
                                db.commit()
                                db.refresh(null_user_id_lover)
                                existing_lover = null_user_id_lover
                    
                    if existing_lover:
                        # 找到了已有记录，直接加载（不需要显示创建表单）
                        lover_data = get_or_create_lover(
                            user_id,
                            existing_lover.name,
                            existing_lover.gender,
                            existing_lover.ai_name if existing_lover.ai_name else "小红"
                        )
                        st.session_state.lover_data = lover_data
                        st.session_state.initialized = True
                        st.rerun()
            finally:
                db.close()
        except Exception as e:
            # 如果加载失败，静默处理（不显示错误，让用户看到创建表单）
            pass
    
    # 首次打开：输入名字和性别（如果没有找到已有记录）
    if not st.session_state.initialized or st.session_state.lover_data is None:
        if lang == 'zh':
            st.title("💕 专属陪聊AI")
        else:
            st.title("💕 Exclusive Companion AI")
        
        # 历史记录查看器（显示聊天历史）
        # 检查 session_state 中是否有数据
        temp_lover_data = st.session_state.get("lover_data")
        if temp_lover_data and temp_lover_data.get("chat_history"):
            with st.expander("📜 查看聊天历史" if lang == 'zh' else "📜 View Chat History", expanded=False):
                chat_history = temp_lover_data.get("chat_history", [])
                if isinstance(chat_history, str):
                    try:
                        chat_history = json.loads(chat_history)
                    except:
                        chat_history = []
                
                if chat_history:
                    # 清空所有历史记录按钮
                    if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary", key="clear_lover_history_init"):
                        try:
                            temp_lover_data["chat_history"] = []
                            update_lover(temp_lover_data)
                            st.session_state.lover_data = temp_lover_data
                            st.success("已清空所有聊天记录" if lang == 'zh' else "Cleared all chat history")
                            st.rerun()
                        except Exception as e:
                            st.error(f"清空失败: {str(e)}" if lang == 'zh' else f"Clear failed: {str(e)}")
                    
                    # 搜索框
                    search_key = "lover_chat_search_init"
                    search_term = st.text_input(
                        "🔍 " + ("搜索聊天历史" if lang == 'zh' else "Search Chat History"),
                        key=search_key,
                        placeholder=("输入关键词搜索..." if lang == 'zh' else "Enter keywords to search...")
                    )
                    
                    # 过滤聊天记录
                    filtered_chats = chat_history
                    if search_term:
                        search_lower = search_term.lower()
                        filtered_chats = [
                            chat for chat in chat_history
                            if isinstance(chat, dict) and search_lower in (chat.get("content", "") or "").lower()
                        ]
                    
                    if filtered_chats:
                        # 按日期分组
                        from collections import defaultdict
                        chats_by_date = defaultdict(list)
                        for chat in filtered_chats:
                            if isinstance(chat, dict) and "timestamp" in chat:
                                try:
                                    chat_date = datetime.fromisoformat(chat["timestamp"].replace('Z', '+00:00')).date()
                                    chats_by_date[chat_date].append(chat)
                                except:
                                    chats_by_date[date.today()].append(chat)
                            else:
                                chats_by_date[date.today()].append(chat)
                        
                        st.caption(f"{len(filtered_chats)} / {len(chat_history)} " + ("条消息" if lang == 'zh' else "messages"))
                        
                        # 先选择日期（使用日历组件），再查看该日期下的消息
                        all_dates = sorted(chats_by_date.keys())
                        min_date, max_date = all_dates[0], all_dates[-1]
                        
                        if lang == 'zh':
                            date_label = "选择日期查看聊天历史"
                            view_btn_label = "📅 查看该日期聊天"
                            no_date_msg = "请选择日期并点击上方按钮查看该日期的聊天历史"
                            empty_msg = "该日期暂无聊天历史"
                        else:
                            date_label = "Select Date"
                            view_btn_label = "📅 View Chats on Selected Date"
                            no_date_msg = "Please select a date and click the button above to view chat history"
                            empty_msg = "No chat history on this date"
                        
                        selected_date = st.date_input(
                            date_label,
                            value=max_date,
                            min_value=min_date,
                            max_value=max_date,
                            key="lover_history_date_input_init"
                        )
                        
                        confirm_key = "lover_history_confirmed_date_init"
                        if st.button(view_btn_label, key="lover_history_view_btn_init"):
                            st.session_state[confirm_key] = selected_date
                        
                        confirmed_date = st.session_state.get(confirm_key)
                        if not confirmed_date:
                            st.info(no_date_msg)
                        else:
                            date_chats = chats_by_date.get(confirmed_date, [])
                            date_str = confirmed_date.strftime("%Y-%m-%d")
                            
                            if not date_chats:
                                st.info(empty_msg)
                            else:
                                st.markdown(f"### {date_str}")
                            
                            for idx, chat in enumerate(date_chats):  # 仅显示选中日期的消息
                                if isinstance(chat, dict):
                                    role = chat.get("role", "user")
                                    content = chat.get("content", "")
                                    timestamp = chat.get("timestamp", "")
                                    
                                    col_content, col_action = st.columns([4, 1])
                                    with col_content:
                                        if role == "user":
                                            st.markdown(f"**你**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                        else:
                                            st.markdown(f"**{temp_lover_data.get('ai_name', 'AI')}**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                        
                                        if timestamp:
                                            try:
                                                time_obj = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                                st.caption(time_obj.strftime("%H:%M:%S"))
                                            except:
                                                pass
                                    
                                    with col_action:
                                        # 删除按钮 - 通过内容匹配找到索引
                                        if st.button("🗑️", key=f"del_chat_init_{date_str}_{idx}", help="删除" if lang == 'zh' else "Delete", use_container_width=True):
                                            try:
                                                # 在完整历史中找到并删除这条记录
                                                for i, hist_chat in enumerate(chat_history):
                                                    if isinstance(hist_chat, dict) and hist_chat.get("content") == content and hist_chat.get("role") == role:
                                                        chat_history.pop(i)
                                                        break
                                                temp_lover_data["chat_history"] = chat_history
                                                update_lover(temp_lover_data)
                                                st.session_state.lover_data = temp_lover_data
                                                st.success("删除成功" if lang == 'zh' else "Deleted")
                                                st.rerun()
                                            except Exception as e:
                                                st.error(f"删除失败: {str(e)}" if lang == 'zh' else "Delete failed: {str(e)}")
                                    
                                    st.markdown("---")
                    else:
                        if search_term:
                            if lang == 'zh':
                                st.info(f"未找到包含 '{search_term}' 的聊天记录")
                            else:
                                st.info(f"No chat records found containing '{search_term}'")
                        else:
                            if lang == 'zh':
                                st.info("暂无聊天历史")
                            else:
                                st.info("No chat history yet")
                else:
                    if lang == 'zh':
                        st.info("暂无聊天历史")
                    else:
                        st.info("No chat history yet")
        
        st.markdown("---")
        
        # 首次创建表单（只在真正没有记录时显示）
        with st.form("init_form"):
            # 默认使用登录用户名作为名字，确保与用户关联
            default_name = user.get("username", "")
            if lang == 'zh':
                name = st.text_input("请输入你的名字", placeholder="例如：小明", value=default_name, key="init_name")
                gender = st.radio("选择性别", ["男", "女", "神秘"], horizontal=True, key="init_gender")
                ai_name = st.text_input("为你的专属AI起个名字", placeholder="例如：小红、小美、小可爱", value="小红", key="init_ai_name")
                submitted = st.form_submit_button("开始陪伴", use_container_width=True)
            else:
                name = st.text_input("Please enter your name", placeholder="e.g., John", value=default_name, key="init_name")
                gender = st.radio("Select gender", ["Male", "Female", "Mysterious"], horizontal=True, key="init_gender")
                ai_name = st.text_input("Name your exclusive AI", placeholder="e.g., Alice, Emma, Cute", value="Alice", key="init_ai_name")
                submitted = st.form_submit_button("Start Companionship", use_container_width=True)
            
            if submitted:
                if not name or not name.strip():
                    st.error("请输入你的名字！" if lang == 'zh' else "Please enter your name!")
                elif not ai_name or not ai_name.strip():
                    st.error("请为AI起个名字！" if lang == 'zh' else "Please give AI a name!")
                else:
                    # 获取或创建 lover（如果已存在则直接加载，不存在则创建）
                    try:
                        user_id = user.get("id")
                        if not user_id:
                            st.error("无法获取用户ID，请重新登录" if lang == 'zh' else "Cannot get user ID, please login again")
                        else:
                            # 使用位置参数调用（避免关键字参数问题）
                            # get_or_create_lover 会自动处理：如果存在则返回，不存在则创建
                            # 关键：使用 user_id 关联登录用户
                            lover_data = get_or_create_lover(user_id, name.strip(), gender, ai_name.strip())
                            st.session_state.lover_data = lover_data
                            st.session_state.initialized = True
                            st.success("✅ 创建成功！" if lang == 'zh' else "✅ Created successfully!")
                            st.rerun()
                    except TypeError as e:
                        error_msg = str(e)
                        # 如果是参数错误，尝试兼容旧版本
                        if "unexpected keyword argument" in error_msg or "takes" in error_msg:
                            st.warning("⚠️ 检测到函数参数错误，可能是 Streamlit 缓存了旧版本。")
                            st.info("💡 正在尝试兼容模式...")
                            try:
                                # 兼容模式：尝试使用 user_id
                                user_id = user.get("id")
                                if user_id:
                                    lover_data = get_or_create_lover(user_id, name.strip(), gender, ai_name.strip())
                                    st.session_state.lover_data = lover_data
                                    st.session_state.initialized = True
                                    st.success("✅ 创建成功！")
                                    st.rerun()
                                else:
                                    st.error("无法获取用户ID" if lang == 'zh' else "Cannot get user ID")
                            except Exception as e2:
                                st.error(f"兼容模式也失败: {str(e2)}")
                                st.info("💡 请重启 Streamlit 应用以清除缓存（按 Ctrl+C 停止，然后重新运行）")
                        else:
                            st.error(f"创建失败: {error_msg}")
                    except Exception as e:
                        st.error(f"创建失败: {str(e)}")
        
        st.stop()
    
    # 主界面
    # 从 session_state 获取数据
    lover_data = st.session_state.lover_data
    
    # 检查数据是否有效
    if not lover_data or not lover_data.get("name"):
        st.error("❌ 未找到用户数据，请重新初始化" if lang == 'zh' else "❌ User data not found, please reinitialize")
        st.stop()
    
    # 确保 lover_data 有 id 字段（必需）
    if "id" not in lover_data:
        st.error("❌ 数据不完整，请重新初始化" if lang == 'zh' else "❌ Data incomplete, please reinitialize")
        st.stop()
    
    # 确保 chat_history 是列表格式
    if "chat_history" not in lover_data or lover_data.get("chat_history") is None:
        lover_data["chat_history"] = []
    elif isinstance(lover_data.get("chat_history"), str):
        try:
            lover_data["chat_history"] = json.loads(lover_data["chat_history"])
        except:
            lover_data["chat_history"] = []
    elif not isinstance(lover_data.get("chat_history"), list):
        lover_data["chat_history"] = []
    
    # 更新 session_state
    st.session_state.lover_data = lover_data
    
    # 标题
    if lang == 'zh':
        st.title("💕 专属陪聊AI")
    else:
        st.title("💕 Exclusive Companion AI")
    
    # 历史记录查看器
    chat_history_display = lover_data.get("chat_history", [])
    if isinstance(chat_history_display, str):
        try:
            chat_history_display = json.loads(chat_history_display)
        except:
            chat_history_display = []
    elif not isinstance(chat_history_display, list):
        chat_history_display = []
    
    if chat_history_display:
        with st.expander("📜 查看聊天历史" if lang == 'zh' else "📜 View Chat History", expanded=False):
            # 清空所有历史记录按钮
            if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary", key="clear_lover_history"):
                try:
                    lover_data["chat_history"] = []
                    update_lover(lover_data)
                    st.session_state.lover_data = lover_data
                    st.success("已清空所有聊天记录" if lang == 'zh' else "Cleared all chat history")
                    st.rerun()
                except Exception as e:
                    st.error(f"清空失败: {str(e)}" if lang == 'zh' else f"Clear failed: {str(e)}")
            
            # 搜索框
            search_term = st.text_input(
                "🔍 " + ("搜索聊天历史" if lang == 'zh' else "Search Chat History"),
                key="lover_chat_search",
                placeholder=("输入关键词搜索..." if lang == 'zh' else "Enter keywords to search...")
            )
            
            # 过滤聊天记录
            filtered_chats = chat_history_display
            if search_term:
                search_lower = search_term.lower()
                filtered_chats = [
                    chat for chat in chat_history_display
                    if isinstance(chat, dict) and search_lower in (chat.get("content", "") or "").lower()
                ]
            
            if filtered_chats:
                # 按日期分组
                from collections import defaultdict
                chats_by_date = defaultdict(list)
                for chat in filtered_chats:
                    if isinstance(chat, dict) and "timestamp" in chat:
                        try:
                            chat_date = datetime.fromisoformat(chat["timestamp"].replace('Z', '+00:00')).date()
                            chats_by_date[chat_date].append(chat)
                        except:
                            chats_by_date[date.today()].append(chat)
                    else:
                        chats_by_date[date.today()].append(chat)
                
                st.caption(f"{len(filtered_chats)} / {len(chat_history_display)} " + ("条消息" if lang == 'zh' else "messages"))
                
                # 先选择日期（使用日历组件），再查看该日期下的消息
                all_dates = sorted(chats_by_date.keys())
                min_date, max_date = all_dates[0], all_dates[-1]
                
                if lang == 'zh':
                    date_label = "选择日期查看聊天历史"
                    view_btn_label = "📅 查看该日期聊天"
                    no_date_msg = "请选择日期并点击上方按钮查看该日期的聊天历史"
                    empty_msg = "该日期暂无聊天历史"
                else:
                    date_label = "Select Date"
                    view_btn_label = "📅 View Chats on Selected Date"
                    no_date_msg = "Please select a date and click the button above to view chat history"
                    empty_msg = "No chat history on this date"
                
                selected_date = st.date_input(
                    date_label,
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date,
                    key="lover_history_date_input_main"
                )
                
                confirm_key = "lover_history_confirmed_date_main"
                if st.button(view_btn_label, key="lover_history_view_btn_main"):
                    st.session_state[confirm_key] = selected_date
                
                confirmed_date = st.session_state.get(confirm_key)
                if not confirmed_date:
                    st.info(no_date_msg)
                else:
                    date_chats = chats_by_date.get(confirmed_date, [])
                    date_str = confirmed_date.strftime("%Y-%m-%d")
                    
                    if not date_chats:
                        st.info(empty_msg)
                    else:
                        st.markdown(f"### {date_str}")
                        
                        # 只有当天消息超过 10 条时才使用二级折叠
                        use_expander = len(date_chats) > 10
                        
                        for idx, chat in enumerate(date_chats):
                            if not isinstance(chat, dict):
                                continue
                            role = chat.get("role", "user")
                            content = chat.get("content", "")
                            timestamp = chat.get("timestamp", "")
                            
                            # 标题：时间 + 角色
                            header_time = ""
                            if timestamp:
                                try:
                                    time_obj = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                    header_time = time_obj.strftime("%H:%M:%S")
                                except:
                                    header_time = ""
                            
                            if lang == 'zh':
                                role_label = "你" if role == "user" else lover_data.get('ai_name', 'AI')
                            else:
                                role_label = "You" if role == "user" else lover_data.get('ai_name', 'AI')
                            
                            header = f"{header_time} | {role_label}" if header_time else role_label
                            
                            container_ctx = st.expander(header, expanded=False) if use_expander else st.container()
                            with container_ctx:
                                col_content, col_action = st.columns([4, 1])
                                with col_content:
                                    if role == "user":
                                        st.markdown(f"**你**: {content}")
                                    else:
                                        st.markdown(f"**{lover_data.get('ai_name', 'AI')}**: {content}")
                                    
                                    if timestamp and not header_time:
                                        try:
                                            time_obj = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                            st.caption(time_obj.strftime("%H:%M:%S"))
                                        except:
                                            pass
                                
                                with col_action:
                                    # 删除按钮
                                    if st.button("🗑️", key=f"del_chat_main_{date_str}_{idx}", help="删除" if lang == 'zh' else "Delete", use_container_width=True):
                                        try:
                                            # 在完整历史中找到并删除这条记录
                                            for i, hist_chat in enumerate(chat_history_display):
                                                if (isinstance(hist_chat, dict) and
                                                    hist_chat.get("content") == content and
                                                    hist_chat.get("role") == role):
                                                    chat_history_display.pop(i)
                                                    break
                                            lover_data["chat_history"] = chat_history_display
                                            update_lover(lover_data)
                                            st.session_state.lover_data = lover_data
                                            st.success("删除成功" if lang == 'zh' else "Deleted")
                                            st.rerun()
                                        except Exception as e:
                                            st.error(f"删除失败: {str(e)}" if lang == 'zh' else f"Delete failed: {str(e)}")
                                
                                if not use_expander:
                                    st.markdown("---")
           
                if search_term and not filtered_chats:
                    st.info(f"{'未找到包含' if lang == 'zh' else 'No chat records found containing'} '{search_term}' {'的聊天记录' if lang == 'zh' else ''}")
                elif not filtered_chats:
                    st.info("暂无聊天历史" if lang == 'zh' else "No chat history yet")
    else:
        st.markdown("暂无聊天历史" if lang == 'zh' else "No chat history yet")
    
    st.markdown("---")
    
    # 计算陪伴天数
    days = calculate_days_together(lover_data["create_date"])
    
    # 大标题：AI名字 + 陪伴天数
    ai_name = lover_data.get("ai_name", "小红" if lang == 'zh' else "Alice")
    if lang == 'zh':
        title_text = f"{ai_name} · 陪伴第 {days} 天"
    else:
        title_text = f"{ai_name} · Day {days} Together"
    st.markdown(f"<h1 style='text-align: center; color: #ff6b9d;'> {title_text}</h1>", unsafe_allow_html=True)
    st.markdown("---")
    
    # 8大数值面板（三列布局）
    stats = lover_data.get("stats", {})
    
    # 指标名称翻译
    if lang == 'zh':
        stat_names = {
            "好感度": "💖 好感度",
            "心动值": "💓 心动值",
            "醋坛子": "🍋 醋坛子",
            "护短值": "🛡️ 护短值",
            "黏人值": "🤗 黏人值",
            "信任度": "🔒 信任度",
            "撒娇能量": "撒娇能量",
            "暗恋值": "💝 暗恋值"
        }
        max_text = "破表！"
        alert_text = "🔥 有数值破表！AI情绪高涨！"
        btn_text = " 充电"
        success_text = " 充电完成！能量回满，心动+25，好感+10！"
    else:
        stat_names = {
            "好感度": "💖 Affection",
            "心动值": "💓 Heartbeat",
            "醋坛子": "🍋 Jealousy",
            "护短值": "🛡️ Protectiveness",
            "黏人值": "🤗 Clinginess",
            "信任度": "🔒 Trust",
            "撒娇能量": "Coquetry Energy",
            "暗恋值": "💝 Secret Crush"
        }
        max_text = "Maxed!"
        alert_text = "🔥 Some values are maxed! AI emotions are high!"
        btn_text = " Recharge"
        success_text = " Recharge complete! Energy full, Heartbeat +25, Affection +10!"
    
    # 只显示三个数值：好感度、信任度、撒娇能量
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(stat_names["好感度"], f"{stats.get('好感度', 0)}/100", delta=None if stats.get('好感度', 0) < 100 else max_text)
    
    with col2:
        st.metric(stat_names["信任度"], f"{stats.get('信任度', 0)}/100", delta=None if stats.get('信任度', 0) < 100 else max_text)
    
    with col3:
        energy = stats.get('撒娇能量', 0)
        energy_color = "🔴" if energy < 30 else "🟡" if energy < 70 else "🟢"
        st.metric(f"{energy_color} {stat_names['撒娇能量']}", f"{energy}/100", delta=None if energy < 100 else max_text)
    
    # 破表红色高亮（检查所有数值，包括隐藏的）
    max_stat = max([stats.get(k, 0) for k in ["好感度", "心动值", "醋坛子", "护短值", "黏人值", "信任度", "撒娇能量", "暗恋值"]])
    if max_stat >= 100:
        st.markdown(f"<div style='background-color: #ffebee; padding: 10px; border-radius: 5px; border: 2px solid #f44336; text-align: center;'><strong style='color: #d32f2f; font-size: 18px;'>{alert_text}</strong></div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 移除充电按钮，不允许手动修改数值
    # 数值只能通过AI自动调整
    
    st.markdown("---")
    
    # 加载聊天历史（确保格式正确）
    try:
        chat_history = lover_data.get("chat_history", [])
        if isinstance(chat_history, str):
            try:
                chat_history = json.loads(chat_history)
            except:
                chat_history = []
        elif not isinstance(chat_history, list):
            chat_history = []
    except Exception as e:
        chat_history = []
    
    # 添加固定高度的滚动容器样式
    st.markdown("""
    <style>
    .chat-history-scroll {
        max-height: 600px;
        overflow-y: auto;
        padding: 10px;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        background-color: #fafafa;
        margin-bottom: 20px;
    }
    .chat-history-scroll::-webkit-scrollbar {
        width: 8px;
    }
    .chat-history-scroll::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    .chat-history-scroll::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 10px;
    }
    .chat-history-scroll::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
    .chat-history-scroll {
        scroll-behavior: smooth;
        cursor: pointer;
        user-select: none;
        position: relative;
    }
    
    </style>
    """, unsafe_allow_html=True)
    
    # 限制显示的聊天记录数量（只显示最近20条，避免页面过长）
    MAX_DISPLAY_MESSAGES = 20
    
    # 显示历史消息（在固定高度的容器中）
    try:
        if chat_history:
            # 只显示最近的N条消息
            display_history = chat_history
            if len(display_history) > MAX_DISPLAY_MESSAGES:
                display_history = display_history[-MAX_DISPLAY_MESSAGES:]
                # 显示提示信息
                if lang == 'zh':
                    st.info(f"💡 仅显示最近 {MAX_DISPLAY_MESSAGES} 条消息（共 {len(chat_history)} 条），完整历史可在上方「查看聊天历史」中查看")
                else:
                    st.info(f"💡 Showing only the latest {MAX_DISPLAY_MESSAGES} messages (total {len(chat_history)}), view full history in 'View Chat History' above")
            
            # 是否隐藏当前显示（不影响数据库）
            hide_display = st.session_state.get("lover_display_hidden", False)
            if not hide_display:
                # 添加清空当前显示按钮
                col1, col2 = st.columns([3, 1])
                with col1:
                    pass  # 占位
                with col2:
                    if st.button("🗑️ " + ("清空当前显示" if lang == 'zh' else "Clear Display"), type="secondary", use_container_width=True, key="clear_display_lover"):
                        # 仅隐藏显示区域，不删除数据库
                        st.session_state["lover_display_hidden"] = True
                        st.rerun()
                
                chat_container = st.container()
                with chat_container:
                    # 使用自定义CSS类，添加唯一ID以便JavaScript操作
                    container_id = "chat-history-container-lover"
                    st.markdown(f'<div id="{container_id}" class="chat-history-scroll">', unsafe_allow_html=True)
                    for msg in display_history:
                        if isinstance(msg, dict):
                            role = msg.get("role", "user")
                            content = msg.get("content", "")
                            if content:
                                with st.chat_message(role):
                                    st.markdown(content)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # 添加自动滚动到底部和双击回到顶部功能
                    st.markdown(f"""
                    <script>
                    (function() {{
                        const container = document.getElementById('{container_id}');
                        if (container) {{
                            // 立即滚动到底部
                            container.scrollTop = container.scrollHeight;
                            // 延迟滚动（确保内容加载完成）
                            setTimeout(() => {{
                                container.scrollTop = container.scrollHeight;
                            }}, 100);
                            setTimeout(() => {{
                                container.scrollTop = container.scrollHeight;
                            }}, 500);
                            
                        }}
                    }})();
                    </script>
                    """, unsafe_allow_html=True)
            else:
                # 已清空当前显示，提供恢复按钮
                st.info("当前聊天展示已清空，点击下方按钮即可恢复。" if lang == 'zh' else "Chat display cleared. Click below to restore.")
                if st.button("恢复显示" if lang == 'zh' else "Restore Display", key="restore_display_lover", use_container_width=True):
                    st.session_state["lover_display_hidden"] = False
                    st.rerun()
    except Exception as e:
        # 如果显示历史消息失败，继续执行
        pass
    
    # 用户输入 - 确保始终显示
    try:
        ai_name = lover_data.get("ai_name", "小红" if lang == 'zh' else "Alice")
        if lang == 'zh':
            chat_placeholder = f"和{ai_name}说点什么吧～"
        else:
            chat_placeholder = f"Say something to {ai_name}~"
    except:
        chat_placeholder = "输入消息..." if lang == 'zh' else "Enter message..."
    
    # 聊天输入框 - 必须放在最后，确保始终显示
    # 注意：st.chat_input 会自动显示在页面底部
    prompt = st.chat_input(chat_placeholder)
    
    if prompt:
        # 有新输入时自动恢复历史显示区域
        if st.session_state.get("lover_display_hidden"):
            st.session_state["lover_display_hidden"] = False
        # 确保 lover_data 包含 id（更新数据库必需）
        if "id" not in lover_data:
            st.error("❌ 缺少用户ID，无法保存聊天记录。请重新初始化。" if lang == 'zh' else "❌ Missing user ID, cannot save chat history. Please reinitialize.")
            st.stop()
        
        # 确保 chat_history 是列表格式
        chat_history = lover_data.get("chat_history", [])
        if isinstance(chat_history, str):
            try:
                chat_history = json.loads(chat_history)
            except:
                chat_history = []
        elif not isinstance(chat_history, list):
            chat_history = []
        
        # 保存用户消息（添加时间戳）
        current_time = datetime.now().isoformat()
        chat_history.append({"role": "user", "content": prompt, "timestamp": current_time})
        
        # 检测学习内容（用户教AI的内容）
        learning_item = detect_learning_content(prompt)
        if learning_item:
            # 保存学习内容
            learned_content = lover_data.get("learned_content", [])
            if not isinstance(learned_content, list):
                learned_content = []
            learned_content.append(learning_item)
            lover_data["learned_content"] = learned_content
            # 显示学习提示
            st.info(f"📚 AI学会了：{learning_item['content']}" if lang == 'zh' else f"📚 AI learned: {learning_item['content']}")
        
        # 应用关键词触发（可能影响好感度）
        stats = lover_data.get("stats", {}).copy()
        apply_keyword_triggers(prompt, stats)
        lover_data["stats"] = stats
        
        # 检查好感度，如果过低则拒绝回复（在应用关键词后立即检查）
        current_affection = stats.get("好感度", 50)
        
        # 更新聊天历史到 lover_data
        lover_data["chat_history"] = chat_history
        
        # 先更新 session_state，确保数据同步
        st.session_state.lover_data = lover_data
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # 好感度过低时拒绝回复（允许负数）
        if current_affection < 10:
            # 好感度极低，AI拒绝回复
            with st.chat_message("assistant"):
                if lang == 'zh':
                    refusal_message = "..."
                    if current_affection < 5:
                        refusal_message = "不想理你..."
                else:
                    refusal_message = "..."
                    if current_affection < 5:
                        refusal_message = "Don't want to talk..."
                
                st.markdown(refusal_message)
                
                # 保存AI的拒绝回复
                chat_history.append({"role": "assistant", "content": refusal_message, "timestamp": datetime.now().isoformat()})
                lover_data["chat_history"] = chat_history
                st.session_state.lover_data = lover_data
                
                # 更新数据库
                try:
                    update_lover(lover_data)
                except:
                    pass
                
                # 显示警告信息
                st.warning(f"⚠️ 好感度过低（{current_affection}/100），AI不想理你。说些好话提升好感度吧！" if lang == 'zh' else f"⚠️ Affection too low ({current_affection}/100), AI doesn't want to talk. Say something nice to increase affection!")
                st.rerun()
                return
        elif current_affection < 20:
            # 好感度很低，但还可以回复（会很冷淡）
            pass  # 继续执行，让AI根据系统提示词表现冷淡
        
        # 构建消息列表，并按需加入联网搜索的事实信息
        system_prompt = build_system_prompt(lover_data)
        search_summary = None
        if need_web_search(prompt):
            search_summary = web_search(prompt)
            if search_summary:
                system_prompt = (
                    f"{system_prompt}\n\n"
                    "【联网检索参考】以下是我刚刚用 GLM-4.5-Flash 搜到的最新事实，请在保持原有角色扮演和数值系统设定的前提下，"
                    "据此调整回答并确保信息准确：\n"
                    f"{search_summary}"
                )
                st.caption("🌐 已联网检索最新信息")
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        # 添加最近的历史消息（最多20条，不包括刚刚添加的用户消息，因为用户消息已经在 chat_history 中）
        # 注意：chat_history 已经包含了刚刚添加的用户消息
        recent_history = chat_history[:-1] if len(chat_history) > 1 else []  # 排除最后一条（刚添加的用户消息）
        if len(recent_history) > 19:  # 最多19条历史消息（加上当前用户消息共20条）
            recent_history = recent_history[-19:]
        
        # 添加历史消息到 messages
        for msg in recent_history:
            if isinstance(msg, dict) and msg.get("role") and msg.get("content"):
                messages.append({
                    "role": msg.get("role"),
                    "content": msg.get("content")
                })
        
        # 添加当前用户消息（最后一条）
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        # 确保消息列表不为空
        if not messages or len(messages) < 2:
            st.error("❌ 消息列表为空，无法调用AI" if lang == 'zh' else "❌ Message list is empty, cannot call AI")
            st.stop()
        
        # 调用AI
        with st.chat_message("assistant"):
            # 显示加载提示
            with st.spinner("AI正在思考中..." if lang == 'zh' else "AI is thinking..."):
                # 确保使用 qwen2.5:7b 模型（陪聊AI固定使用此模型）
                model_to_use = 'qwen2.5:7b'
                
                # 调试信息：显示消息数量
                if st.session_state.get("debug_mode", False):
                    st.info(f"DEBUG: 消息数量={len(messages)}, 模型={model_to_use}")
                
                try:
                    # 直接调用模型（简化逻辑，与其他页面保持一致）
                    # 使用 llm.chat 避免命名冲突
                    response = llm.chat(messages, model=model_to_use)
                    
                    # 验证响应
                    if not response or not response.strip():
                        raise Exception("AI返回了空响应" if lang == 'zh' else "AI returned empty response")
                    
                    # 显示AI回复
                    st.markdown(response)
                    
                    # 自动滚动到底部（显示最新消息）
                    st.markdown("""
                    <script>
                    (function() {
                        const container = document.getElementById('chat-history-container-lover');
                        if (container) {
                            container.scrollTop = container.scrollHeight;
                        }
                        // 也尝试通过类名查找
                        const containerByClass = document.querySelector('.chat-history-scroll');
                        if (containerByClass) {
                            containerByClass.scrollTop = containerByClass.scrollHeight;
                        }
                    })();
                    </script>
                    """, unsafe_allow_html=True)
                    
                    # 分析AI回复的情绪，自动调整数值（AI自己减分/加分）
                    emotion_changes = analyze_ai_emotion(response)
                    if emotion_changes:
                        # 应用情绪变化到数值
                        for stat_name, change_value in emotion_changes.items():
                            if stat_name in stats:
                                stats[stat_name] = stats[stat_name] + change_value  # 允许负数
                            else:
                                stats[stat_name] = change_value
                        lover_data["stats"] = stats
                        # 显示情绪变化提示（可选）
                        if st.session_state.get("show_emotion_changes", False):
                            changes_text = ", ".join([f"{k}: {v:+d}" for k, v in emotion_changes.items()])
                            st.caption(f"情绪变化: {changes_text}" if lang == 'zh' else f"Emotion changes: {changes_text}")
                    
                    # 保存AI回复（添加时间戳）
                    chat_history.append({"role": "assistant", "content": response, "timestamp": datetime.now().isoformat()})
                    lover_data["chat_history"] = chat_history
                    
                    # 先更新 session_state，确保数据同步
                    st.session_state.lover_data = lover_data
                    
                    # 更新数据库
                    try:
                        update_lover(lover_data)
                    except Exception as save_error:
                        st.error(f"❌ 保存聊天记录失败: {str(save_error)}" if lang == 'zh' else f"❌ Failed to save chat history: {str(save_error)}")
                    
                    # 成功时刷新页面
                    st.rerun()
                        
                except Exception as e:
                    import traceback
                    error_details = traceback.format_exc()
                    st.error(f"❌ 生成失败: {str(e)}" if lang == 'zh' else f"❌ Generation failed: {str(e)}")
                    # 显示详细错误信息（用于调试）
                    with st.expander("错误详情" if lang == 'zh' else "Error Details"):
                        st.code(error_details, language="python")
                        st.json({"messages_count": len(messages), "model": model_to_use, "last_message": messages[-1] if messages else None})
                    
                    # 即使失败也要保存用户消息
                    try:
                        update_lover(lover_data)
                        st.session_state.lover_data = lover_data
                    except:
                        pass
                    
                    # 失败时不刷新页面，让用户看到错误信息
                    st.stop()


if __name__ == "__main__":
    main()

