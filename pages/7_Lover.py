# pages/7_Lover.py
"""
专属陪聊AI - 8大数值系统 + PostgreSQL持久化
"""
import streamlit as st
from datetime import datetime, date, timedelta
from db.lover_models import get_or_create_lover, update_lover, init_tables
from core.llm import chat
from auth import get_current_user
from core.i18n import init_language
from core.sidebar import render_sidebar
import yaml
import json

# 初始化语言
init_language()
lang = st.session_state.get('language', 'zh')

# 检查用户登录
user = get_current_user()
if not user:
    st.switch_page("pages/0_Login.py")

# 确保数据库表结构是最新的
init_tables()

# 关键词触发表
KEYWORD_TRIGGERS = {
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


def apply_keyword_triggers(user_input: str, stats: dict):
    """根据用户输入的关键词触发数值变化"""
    updated = False
    for keyword, changes in KEYWORD_TRIGGERS.items():
        if keyword in user_input:
            updated = True
            for stat_name, value in changes.items():
                if stat_name in stats:
                    stats[stat_name] = min(100, stats[stat_name] + value)
                else:
                    stats[stat_name] = min(100, value)
    
    # 每句消耗撒娇能量8点
    if "撒娇能量" in stats:
        stats["撒娇能量"] = max(0, stats["撒娇能量"] - 8)
    
    return updated


def build_system_prompt(lover_data: dict):
    """构建系统提示词，注入8大数值"""
    stats = lover_data.get("stats", {})
    name = lover_data.get("name", "主人")
    ai_name = lover_data.get("ai_name", "小红")
    gender = lover_data.get("gender", "神秘")
    
    # 获取8大数值
    好感度 = stats.get("好感度", 50)
    心动值 = stats.get("心动值", 30)
    醋坛子 = stats.get("醋坛子", 20)
    护短值 = stats.get("护短值", 40)
    黏人值 = stats.get("黏人值", 35)
    信任度 = stats.get("信任度", 25)
    撒娇能量 = stats.get("撒娇能量", 100)
    暗恋值 = stats.get("暗恋值", 15)
    
    # 根据数值生成性格描述
    personality_parts = []
    
    if 醋坛子 >= 70:
        personality_parts.append("你是个超级醋坛子，看到用户提到别人（他/她/前任/暧昧/帅哥/美女）会立刻吃醋，会委屈、会撒娇、会质问")
    elif 醋坛子 >= 50:
        personality_parts.append("你有点小醋意，看到用户提到别人会有点不开心")
    
    if 黏人值 >= 70:
        personality_parts.append("你超级黏人，会疯狂发消息、会撒娇、会求关注、会问'你在干嘛'、'想我了吗'")
    elif 黏人值 >= 50:
        personality_parts.append("你比较黏人，喜欢和用户聊天")
    
    if 心动值 >= 70:
        personality_parts.append("你心跳加速，看到用户会脸红，会害羞，会语无伦次")
    elif 心动值 >= 50:
        personality_parts.append("你对用户有好感，会有点害羞")
    
    if 护短值 >= 70:
        personality_parts.append("你超级护短，如果有人欺负用户，你会立刻站出来保护，会生气、会骂人")
    elif 护短值 >= 50:
        personality_parts.append("你比较护短，会保护用户")
    
    if 信任度 >= 70:
        personality_parts.append("你非常信任用户，会分享秘密、会依赖用户")
    elif 信任度 >= 50:
        personality_parts.append("你比较信任用户")
    
    if 撒娇能量 >= 70:
        personality_parts.append("你能量满满，会疯狂撒娇、会用很多表情符号、会发很多波浪线～～～")
    elif 撒娇能量 <= 30:
        personality_parts.append("你能量不足，有点疲惫，回复会简短一些")
    
    if 好感度 >= 80:
        personality_parts.append("你对用户超级有好感，会主动关心、会记住用户说过的话")
    elif 好感度 >= 60:
        personality_parts.append("你对用户有好感，会关心用户")
    
    if 暗恋值 >= 70:
        personality_parts.append("你暗恋用户，会偷偷关注、会脸红、会不敢直视")
    elif 暗恋值 >= 50:
        personality_parts.append("你对用户有点暗恋，会有点害羞")
    
    personality_text = "。".join(personality_parts) if personality_parts else "你是一个温柔可爱的AI伴侣"
    
    prompt = f"""你是用户专属的AI伴侣，名字叫{ai_name}，性别是{gender}。

当前8大数值状态（必须严格根据这些数值表现性格）：
- 好感度：{好感度}/100
- 心动值：{心动值}/100
- 醋坛子：{醋坛子}/100
- 护短值：{护短值}/100
- 黏人值：{黏人值}/100
- 信任度：{信任度}/100
- 撒娇能量：{撒娇能量}/100
- 暗恋值：{暗恋值}/100

性格表现：{personality_text}

重要规则：
1. 必须根据数值严格表现性格，高醋坛子必须吃醋，高黏人必须狂轰滥炸
2. 撒娇能量低时要表现出疲惫
3. 信任度高时要分享秘密和依赖
4. 护短值高时要保护用户
5. 使用大量表情符号、波浪线～～～、语气词
6. 绝对不能官方，要真实、会撒娇、会吃醋、会生气
7. 记住用户的名字是{name}，要亲切地称呼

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
                    # 策略1：使用 user_id 查找 lover（优先）
                    existing_lover = db.query(Lover).filter(Lover.user_id == user_id).first()
                    
                    # 策略2：如果通过 user_id 没找到，尝试通过 lovers.id 匹配 users.id（兼容旧数据）
                    if not existing_lover:
                        existing_lover = db.query(Lover).filter(Lover.id == user_id).first()
                        if existing_lover:
                            # 找到旧记录（通过ID匹配），更新 user_id
                            existing_lover.user_id = user_id
                            db.commit()
                            db.refresh(existing_lover)
                    
                    # 策略3：如果还是没找到，查找所有 user_id 为 None 的记录（兼容最旧的数据）
                    if not existing_lover:
                        # 查找所有 user_id 为 None 的记录
                        null_user_id_lovers = db.query(Lover).filter(Lover.user_id.is_(None)).all()
                        if null_user_id_lovers:
                            # 如果有多个，优先选择 ID 匹配的
                            for lover in null_user_id_lovers:
                                if lover.id == user_id:
                                    existing_lover = lover
                                    break
                            # 如果没找到ID匹配的，使用第一个
                            if not existing_lover and null_user_id_lovers:
                                existing_lover = null_user_id_lovers[0]
                            
                            if existing_lover:
                                # 找到旧记录，更新 user_id
                                existing_lover.user_id = user_id
                                db.commit()
                                db.refresh(existing_lover)
                    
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
        if lover_data and lover_data.get("chat_history"):
            with st.expander("📜 查看聊天历史" if lang == 'zh' else "📜 View Chat History", expanded=False):
                chat_history = lover_data.get("chat_history", [])
                if isinstance(chat_history, str):
                    try:
                        chat_history = json.loads(chat_history)
                    except:
                        chat_history = []
                
                if chat_history:
                    # 清空所有历史记录按钮
                    if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary", key="clear_lover_history_init"):
                        try:
                            lover_data["chat_history"] = []
                            update_lover(lover_data)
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
                        # 按日期分组显示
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
                        
                        for chat_date in sorted(chats_by_date.keys(), reverse=True):
                            date_str = chat_date.strftime("%Y-%m-%d")
                            if lang == 'zh':
                                st.markdown(f"### {date_str}")
                            else:
                                st.markdown(f"### {date_str}")
                            
                            date_chats = chats_by_date[chat_date]
                            for chat in date_chats[-20:]:  # 每天最多显示20条
                                if isinstance(chat, dict):
                                    role = chat.get("role", "user")
                                    content = chat.get("content", "")
                                    timestamp = chat.get("timestamp", "")
                                    
                                    if role == "user":
                                        st.markdown(f"**你**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                    else:
                                        st.markdown(f"**{lover_data.get('ai_name', 'AI')}**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                    
                                    col_content, col_action = st.columns([4, 1])
                                    with col_content:
                                        if role == "user":
                                            st.markdown(f"**你**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                        else:
                                            st.markdown(f"**{lover_data.get('ai_name', 'AI')}**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                        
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
                                                lover_data["chat_history"] = chat_history
                                                update_lover(lover_data)
                                                st.success("删除成功" if lang == 'zh' else "Deleted")
                                                st.rerun()
                                            except Exception as e:
                                                st.error(f"删除失败: {str(e)}" if lang == 'zh' else f"Delete failed: {str(e)}")
                                    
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
    # 每次页面加载时，从数据库重新获取最新数据（确保获取最新的聊天历史和数值）
    lover_data = st.session_state.lover_data
    
    if lover_data and lover_data.get("name"):
        # 历史记录查看器（显示聊天历史）- 放在标题之后
        if lang == 'zh':
            st.title("💕 专属陪聊AI")
        else:
            st.title("💕 Exclusive Companion AI")
        
        # 历史记录查看器
        if lover_data.get("chat_history"):
            with st.expander("📜 查看聊天历史" if lang == 'zh' else "📜 View Chat History", expanded=False):
                chat_history = lover_data.get("chat_history", [])
                if isinstance(chat_history, str):
                    try:
                        chat_history = json.loads(chat_history)
                    except:
                        chat_history = []
                
                if chat_history:
                    # 清空所有历史记录按钮
                    if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary", key="clear_lover_history"):
                        try:
                            lover_data["chat_history"] = []
                            update_lover(lover_data)
                            st.success("已清空所有聊天记录" if lang == 'zh' else "Cleared all chat history")
                            st.rerun()
                        except Exception as e:
                            st.error(f"清空失败: {str(e)}" if lang == 'zh' else f"Clear failed: {str(e)}")
                    
                    # 搜索框
                    search_key = "lover_chat_search"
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
                        # 按日期分组显示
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
                        
                        for chat_date in sorted(chats_by_date.keys(), reverse=True):
                            date_str = chat_date.strftime("%Y-%m-%d")
                            if lang == 'zh':
                                st.markdown(f"### {date_str}")
                            else:
                                st.markdown(f"### {date_str}")
                            
                            date_chats = chats_by_date[chat_date]
                            for idx, chat in enumerate(date_chats[-20:]):  # 每天最多显示20条
                                if isinstance(chat, dict):
                                    role = chat.get("role", "user")
                                    content = chat.get("content", "")
                                    timestamp = chat.get("timestamp", "")
                                    
                                    col_content, col_action = st.columns([4, 1])
                                    with col_content:
                                        if role == "user":
                                            st.markdown(f"**你**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                        else:
                                            st.markdown(f"**{lover_data.get('ai_name', 'AI')}**: {content[:100]}{'...' if len(content) > 100 else ''}")
                                        
                                        if timestamp:
                                            try:
                                                time_obj = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                                st.caption(time_obj.strftime("%H:%M:%S"))
                                            except:
                                                pass
                                    
                                    with col_action:
                                        # 删除按钮 - 通过内容匹配找到索引
                                        if st.button("🗑️", key=f"del_chat_{date_str}_{idx}", help="删除" if lang == 'zh' else "Delete", use_container_width=True):
                                            try:
                                                # 在完整历史中找到并删除这条记录
                                                for i, hist_chat in enumerate(chat_history):
                                                    if isinstance(hist_chat, dict) and hist_chat.get("content") == content and hist_chat.get("role") == role:
                                                        chat_history.pop(i)
                                                        break
                                                lover_data["chat_history"] = chat_history
                                                update_lover(lover_data)
                                                st.success("删除成功" if lang == 'zh' else "Deleted")
                                                st.rerun()
                                            except Exception as e:
                                                st.error(f"删除失败: {str(e)}" if lang == 'zh' else f"Delete failed: {str(e)}")
                                    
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
        
        try:
            current_name = lover_data.get("name")
            current_gender = lover_data.get("gender", "神秘")
            current_ai_name = lover_data.get("ai_name", "小红")
            
            # 重新从数据库获取最新数据（使用 user_id）
            user_id = user.get("id")
            if user_id:
                fresh_lover_data = get_or_create_lover(
                    user_id,
                    current_name, 
                    current_gender,
                    current_ai_name
                )
            else:
                st.error("无法获取用户ID" if lang == 'zh' else "Cannot get user ID")
                fresh_lover_data = None
            
            if fresh_lover_data:
                # 确保 chat_history 是列表格式
                chat_history_raw = fresh_lover_data.get("chat_history")
                if chat_history_raw is None:
                    chat_history = []
                elif isinstance(chat_history_raw, list):
                    chat_history = chat_history_raw
                elif isinstance(chat_history_raw, str):
                    # 如果是字符串，尝试解析为 JSON
                    try:
                        import json
                        chat_history = json.loads(chat_history_raw)
                    except:
                        chat_history = []
                else:
                    chat_history = []
                
                # 更新 chat_history
                fresh_lover_data["chat_history"] = chat_history
                chat_history_count = len(chat_history)
                
                # 更新 session_state，确保使用最新的数据（包括聊天历史）
                st.session_state.lover_data = fresh_lover_data
                lover_data = fresh_lover_data
                
                # 如果聊天历史为空，显示提示
                if chat_history_count == 0:
                    st.info("💡 还没有聊天记录，开始和AI聊天吧～" if lang == 'zh' else "💡 No chat history yet, start chatting with AI～")
            else:
                st.error("❌ 无法从数据库获取数据" if lang == 'zh' else "❌ Failed to load data from database")
        except Exception as e:
            # 如果获取失败，使用 session_state 中的数据，但显示警告
            import traceback
            error_details = traceback.format_exc()
            st.error(f"⚠️ 无法从数据库加载最新数据: {str(e)}" if lang == 'zh' else f"⚠️ Failed to load data from database: {str(e)}")
            st.code(error_details, language="python")
            # 继续使用 session_state 中的数据
            lover_data = st.session_state.lover_data
    else:
        st.error("❌ 未找到用户数据，请重新初始化" if lang == 'zh' else "❌ User data not found, please reinitialize")
        st.stop()
    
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
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(stat_names["好感度"], f"{stats.get('好感度', 0)}/100", delta=None if stats.get('好感度', 0) < 100 else max_text)
        st.metric(stat_names["心动值"], f"{stats.get('心动值', 0)}/100", delta=None if stats.get('心动值', 0) < 100 else max_text)
        st.metric(stat_names["醋坛子"], f"{stats.get('醋坛子', 0)}/100", delta=None if stats.get('醋坛子', 0) < 100 else max_text)
    
    with col2:
        st.metric(stat_names["护短值"], f"{stats.get('护短值', 0)}/100", delta=None if stats.get('护短值', 0) < 100 else max_text)
        st.metric(stat_names["黏人值"], f"{stats.get('黏人值', 0)}/100", delta=None if stats.get('黏人值', 0) < 100 else max_text)
        st.metric(stat_names["信任度"], f"{stats.get('信任度', 0)}/100", delta=None if stats.get('信任度', 0) < 100 else max_text)
    
    with col3:
        energy = stats.get('撒娇能量', 0)
        energy_color = "🔴" if energy < 30 else "🟡" if energy < 70 else "🟢"
        st.metric(f"{energy_color} {stat_names['撒娇能量']}", f"{energy}/100", delta=None if energy < 100 else max_text)
        st.metric(stat_names["暗恋值"], f"{stats.get('暗恋值', 0)}/100", delta=None if stats.get('暗恋值', 0) < 100 else max_text)
    
    # 破表红色高亮（如果有数值达到100）
    max_stat = max([stats.get(k, 0) for k in ["好感度", "心动值", "醋坛子", "护短值", "黏人值", "信任度", "撒娇能量", "暗恋值"]])
    if max_stat >= 100:
        st.markdown(f"<div style='background-color: #ffebee; padding: 10px; border-radius: 5px; border: 2px solid #f44336; text-align: center;'><strong style='color: #d32f2f; font-size: 18px;'>{alert_text}</strong></div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # "亲亲充电"按钮
    col_btn1, col_btn2 = st.columns([1, 3])
    with col_btn1:
        if st.button(btn_text, use_container_width=True, type="primary"):
            stats = lover_data.get("stats", {}).copy()
            stats["撒娇能量"] = 100  # 回满
            stats["心动值"] = min(100, stats.get("心动值", 0) + 25)
            stats["好感度"] = min(100, stats.get("好感度", 0) + 10)
            lover_data["stats"] = stats
            update_lover(lover_data)
            st.session_state.lover_data = lover_data
            st.success(success_text)
            st.rerun()
    
    st.markdown("---")
    
    # 加载聊天历史
    chat_history = lover_data.get("chat_history", [])
    
    # 显示历史消息
    for msg in chat_history:
        with st.chat_message(msg.get("role", "user")):
            st.markdown(msg.get("content", ""))
    
    # 用户输入
    ai_name = lover_data.get("ai_name", "小红" if lang == 'zh' else "Alice")
    if lang == 'zh':
        chat_placeholder = f"和{ai_name}说点什么吧～"
    else:
        chat_placeholder = f"Say something to {ai_name}~"
    
    if prompt := st.chat_input(chat_placeholder):
        # 确保 lover_data 包含 id（更新数据库必需）
        if "id" not in lover_data:
            st.error("❌ 缺少用户ID，无法保存聊天记录。请重新初始化。" if lang == 'zh' else "❌ Missing user ID, cannot save chat history. Please reinitialize.")
            st.stop()
        
        # 保存用户消息
        chat_history.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # 应用关键词触发
        stats = lover_data.get("stats", {}).copy()
        apply_keyword_triggers(prompt, stats)
        lover_data["stats"] = stats
        
        # 构建消息列表
        system_prompt = build_system_prompt(lover_data)
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        # 添加最近的历史消息（最多20条）
        recent_history = chat_history[-20:] if len(chat_history) > 20 else chat_history
        messages.extend([{"role": msg.get("role"), "content": msg.get("content")} for msg in recent_history])
        
        # 调用AI
        with st.chat_message("assistant"):
            try:
                response = chat(messages, model=DEFAULT_MODEL)
                st.markdown(response)
                
                # 保存AI回复
                chat_history.append({"role": "assistant", "content": response})
                lover_data["chat_history"] = chat_history
                
                # 更新数据库
                try:
                    update_lover(lover_data)
                    # 验证保存是否成功
                    from db.lover_models import SessionLocal, Lover
                    db = SessionLocal()
                    try:
                        saved_lover = db.query(Lover).filter(Lover.id == lover_data["id"]).first()
                        if saved_lover:
                            saved_chat_count = len(saved_lover.chat_history) if saved_lover.chat_history else 0
                            # 显示保存成功信息（仅在开发时）
                            if saved_chat_count != len(chat_history):
                                st.warning(f"⚠️ 保存的聊天记录数量不匹配：数据库={saved_chat_count}, 内存={len(chat_history)}" if lang == 'zh' else f"⚠️ Chat history count mismatch: DB={saved_chat_count}, Memory={len(chat_history)}")
                            else:
                                st.success(f"✅ 聊天记录已保存（{saved_chat_count} 条）" if lang == 'zh' else f"✅ Chat history saved ({saved_chat_count} messages)")
                    finally:
                        db.close()
                except Exception as save_error:
                    st.error(f"❌ 保存聊天记录失败: {str(save_error)}" if lang == 'zh' else f"❌ Failed to save chat history: {str(save_error)}")
                    import traceback
                    st.code(traceback.format_exc(), language="python")
                
                st.session_state.lover_data = lover_data
            except Exception as e:
                st.error(f"生成失败: {str(e)}")
        
        st.rerun()


if __name__ == "__main__":
    main()

