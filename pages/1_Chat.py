# pages/1_Chat.py  ← 巅峰回归双模式终极版（PostgreSQL）
import streamlit as st
from core.llm import stream_chat
from db.models import SessionLocal, ChatMessage
from auth import get_current_user
from core.i18n import init_language
from core.sidebar import render_sidebar
import yaml


def load_config():
    """加载配置"""
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except:
        return {}


# 初始化语言
init_language()
lang = st.session_state.get('language', 'zh')

# 检查用户登录
user = get_current_user()
if not user:
    st.switch_page("pages/0_Login.py")

# 标题
if lang == 'zh':
    st.title("💬 AI智能聊天室")
else:
    st.title("💬 AI Chat Room")

# 历史记录查看器
with st.expander("📜 查看历史对话" if lang == 'zh' else "📜 View Chat History", expanded=False):
    db = SessionLocal()
    try:
        # 清空所有历史记录按钮
        if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary"):
            try:
                count = db.query(ChatMessage).filter(ChatMessage.user_id == user["id"]).delete()
                db.commit()
                if lang == 'zh':
                    st.success(f"已清空 {count} 条记录")
                else:
                    st.success(f"Cleared {count} records")
                st.rerun()
            except Exception as e:
                if lang == 'zh':
                    st.error(f"清空失败: {str(e)}")
                else:
                    st.error(f"Clear failed: {str(e)}")
        
        # 获取所有历史对话（按日期分组，不限制数量，显示全部）
        all_messages = db.query(ChatMessage).filter(
            ChatMessage.user_id == user["id"]
        ).order_by(ChatMessage.created_at.desc()).all()
        
        if all_messages:
            # 模式筛选
            mode_filter_key = "chat_mode_filter"
            if lang == 'zh':
                mode_options = ["全部", "通用对话", "小红书顾问"]
            else:
                mode_options = ["All", "General", "RedBook Expert"]
            
            selected_mode = st.selectbox(
                "筛选模式" if lang == 'zh' else "Filter Mode",
                options=mode_options,
                key=mode_filter_key
            )
            
            # 根据选择的模式过滤
            if selected_mode == "全部" or selected_mode == "All":
                mode_filtered_messages = all_messages
            elif selected_mode == "通用对话" or selected_mode == "General":
                mode_filtered_messages = [msg for msg in all_messages if msg.mode == "general"]
            elif selected_mode == "小红书顾问" or selected_mode == "RedBook Expert":
                mode_filtered_messages = [msg for msg in all_messages if msg.mode == "redbook"]
            else:
                mode_filtered_messages = all_messages
            
            # 搜索框
            search_key = "chat_search"
            search_term = st.text_input(
                "🔍 " + ("搜索历史对话" if lang == 'zh' else "Search Chat History"),
                key=search_key,
                placeholder=("输入关键词搜索..." if lang == 'zh' else "Enter keywords to search...")
            )
            
            # 过滤消息
            filtered_messages = mode_filtered_messages
            if search_term:
                search_lower = search_term.lower()
                filtered_messages = [
                    msg for msg in mode_filtered_messages
                    if search_lower in (msg.content or "").lower() or
                       search_lower in (msg.mode or "").lower()
                ]
            
            if filtered_messages:
                # 按日期分组（先按日期分类，再查看该日期下的完整历史）
                from collections import defaultdict
                from datetime import datetime
                messages_by_date = defaultdict(list)
                for msg in filtered_messages:
                    date_key = msg.created_at.date() if msg.created_at else datetime.now().date()
                    messages_by_date[date_key].append(msg)
                
                st.caption(f"{len(filtered_messages)} / {len(all_messages)} " + ("条消息" if lang == 'zh' else "messages"))
                
                    # 先选择日期（使用日历组件）
                all_dates = sorted(messages_by_date.keys())
                min_date, max_date = all_dates[0], all_dates[-1]
                if lang == 'zh':
                    date_label = "选择日期查看历史"
                    view_btn_label = "📅 查看该日期对话"
                    no_date_msg = "请选择日期并点击上方按钮查看该日期的历史对话"
                    empty_msg = "该日期暂无历史记录"
                    day_title_tpl = "### {date_str} 的全部对话"
                else:
                    date_label = "Select Date"
                    view_btn_label = "📅 View Chats on Selected Date"
                    no_date_msg = "Please select a date and click the button above to view history"
                    empty_msg = "No chat history on this date"
                    day_title_tpl = "### All chats on {date_str}"
                
                selected_date = st.date_input(
                    date_label,
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date,
                    key="chat_history_date_input"
                )
                
                # 用户确认后再显示该日期内容
                confirm_key = "chat_history_confirmed_date"
                if st.button(view_btn_label, key="chat_history_view_btn"):
                    st.session_state[confirm_key] = selected_date
                
                confirmed_date = st.session_state.get(confirm_key)
                if not confirmed_date:
                    st.info(no_date_msg)
                else:
                    date_messages = messages_by_date.get(confirmed_date, [])
                    date_str = confirmed_date.strftime("%Y-%m-%d")
                    
                    if not date_messages:
                        st.info(empty_msg)
                    else:
                        st.markdown(day_title_tpl.format(date_str=date_str))
                        
                        # 显示该日期下的所有消息（使用二级折叠）
                        for msg in date_messages:
                            mode_display = "通用对话" if msg.mode == "general" else "小红书顾问"
                            if lang == 'en':
                                mode_display = "General" if msg.mode == "general" else "RedBook Expert"
                            
                            role_display = "你" if msg.role == "user" else "AI"
                            if lang == 'en':
                                role_display = "You" if msg.role == "user" else "AI"
                            
                            time_str = msg.created_at.strftime("%H:%M:%S") if msg.created_at else ""
                            header = f"{time_str} | {mode_display} | {role_display}"
                            
                            with st.expander(header, expanded=False):
                                col1, col2 = st.columns([4, 1])
                                with col1:
                                    st.markdown(msg.content or "")
                                with col2:
                                    st.caption(time_str)
                                    # 删除按钮
                                    if st.button("🗑️", key=f"btn_del_msg_{msg.id}", use_container_width=True, help="删除" if lang == 'zh' else "Delete"):
                                        try:
                                            db_del = SessionLocal()
                                            try:
                                                msg_to_del = db_del.query(ChatMessage).filter(
                                                    ChatMessage.id == msg.id,
                                                    ChatMessage.user_id == user["id"]
                                                ).first()
                                                if msg_to_del:
                                                    db_del.delete(msg_to_del)
                                                    db_del.commit()
                                                    if lang == 'zh':
                                                        st.success("删除成功")
                                                    else:
                                                        st.success("Deleted")
                                                    st.rerun()
                                                else:
                                                    if lang == 'zh':
                                                        st.error("删除失败")
                                                    else:
                                                        st.error("Delete failed")
                                            finally:
                                                db_del.close()
                                        except Exception as e:
                                            if lang == 'zh':
                                                st.error(f"删除失败: {str(e)}")
                                            else:
                                                st.error(f"Delete failed: {str(e)}")
            else:
                if search_term:
                    if lang == 'zh':
                        st.info(f"未找到包含 '{search_term}' 的对话")
                    else:
                        st.info(f"No conversations found containing '{search_term}'")
                else:
                    if lang == 'zh':
                        st.info("暂无历史记录")
                    else:
                        st.info("No chat history yet")
        else:
            if lang == 'zh':
                st.info("暂无历史记录")
            else:
                st.info("No chat history yet")
    finally:
        db.close()

st.markdown("---")

# ==================== 最强双模式切换 ====================
if lang == 'zh':
    mode = st.radio(
        "选择今天的聊天模式",
        ["通用对话（随便唰唰唰）", "小红书爆文顾问（专业模式）"],
        horizontal=True,
        captions=["和AI随便聊人生、段子、情感、游戏、八卦……", "精准选题、拆爆文、涨粉避坑、趋势预测"]
    )
else:
    mode = st.radio(
        "Choose Chat Mode",
        ["General Chat (Casual)", "Xiaohongshu Expert (Professional)"],
        horizontal=True,
        captions=["Chat about life, jokes, emotions, games, gossip...", "Topic selection, viral analysis, growth tips, trends"]
    )

if "通用" in mode or "General" in mode:
    if lang == 'zh':
        SYSTEM_PROMPT = """你是一个超级会聊天的朋友，幽默、温暖、懂梗王、接地气。
可以聊生活、情感、段子、游戏、二次元、八卦、熬夜、社死、恋爱脑……总之用户想聊什么你就陪什么，千万别端着！必须大量用表情、波浪线～～～，偶尔自黑，绝对不能官方！"""
        st.success("当前模式：和AI随便唰唰唰～")
    else:
        SYSTEM_PROMPT = """You are a super chatty friend, humorous, warm, meme-savvy, down-to-earth.
You can chat about life, emotions, jokes, games, anime, gossip, staying up late, embarrassing moments, love... Whatever the user wants to talk about, you're there! Don't be formal! Use lots of emojis, tildes ~~~~, occasionally self-deprecating, never official!"""
        st.success("Current mode: Casual chat with AI~")
    mode_key = "general"
else:
    if lang == 'zh':
        SYSTEM_PROMPT = """你是小红书最顶级的爆文顾问+数据分析师+心理洞察大师，粉丝500万+，带过上百个10w+笔记。
你擅长：
• 精准选题和爆文标题
• 拆解任何爆款笔记的底层逻辑
• 教新人0-1涨粉、避开99%的坑
• 预测品类趋势、话题热度
• 风格诊断与优化建议
语气：专业犀利又毒舌又温暖，直接干货，绝不废话，但偶尔会说"宝贝""姐妹""冲就完事了\""""
        st.success("当前模式：专业小红书顾问，已就位")
    else:
        SYSTEM_PROMPT = """You are Xiaohongshu's top viral content consultant + data analyst + psychological insight master, with 5M+ followers, having guided hundreds of 100K+ notes.
You excel at:
• Precise topic selection and viral titles
• Deconstructing the underlying logic of any viral note
• Teaching newcomers 0-1 growth, avoiding 99% of pitfalls
• Predicting category trends and topic heat
• Style diagnosis and optimization suggestions
Tone: Professional, sharp, sarcastic yet warm, direct干货, no nonsense, but occasionally say "baby" "sister" "just go for it\""""
        st.success("Current mode: Professional Xiaohongshu consultant, ready")
    mode_key = "redbook"

# ==================== 模型选择 ====================
config = load_config()
default_model = config.get('default_model', 'llama3.1:8b')

# 侧边栏（使用共享组件）
with st.sidebar:
    render_sidebar(show_about=False)
    
    st.markdown("---")
    
    # 模型选择
    if lang == 'zh':
        st.header("⚙️ 模型设置")
        model_label = "选择模型"
    else:
        st.header("⚙️ Model Settings")
        model_label = "Select Model"
    
    # 模型选项列表
    model_options = ["llama3.1:8b", "deepseek-r1:7b", "qwen2.5:7b"]
    selectbox_key = "chat_model_selectbox"
    
    # 初始化模型选择
    if 'current_model' not in st.session_state:
        st.session_state.current_model = default_model
    
    if selectbox_key in st.session_state:
        if st.session_state[selectbox_key] in model_options:
            st.session_state.current_model = st.session_state[selectbox_key]
    else:
        if st.session_state.current_model in model_options:
            st.session_state[selectbox_key] = st.session_state.current_model
        else:
            st.session_state[selectbox_key] = model_options[0]
            st.session_state.current_model = model_options[0]
    
    try:
        current_index = model_options.index(st.session_state[selectbox_key])
    except ValueError:
        current_index = 0
        st.session_state[selectbox_key] = model_options[0]
        st.session_state.current_model = model_options[0]
    
    selected_model = st.selectbox(
        model_label,
        options=model_options,
        index=current_index,
        key=selectbox_key
    )
    
    if st.session_state.current_model != selected_model:
        st.session_state.current_model = selected_model
    
    if lang == 'zh':
        st.markdown(f"**当前模型**: `{st.session_state.current_model}`")
    else:
        st.markdown(f"**Current Model**: `{st.session_state.current_model}`")

# ==================== 加载该用户该模式全部历史 ====================
db = SessionLocal()
try:
    history = db.query(ChatMessage).filter(
        ChatMessage.user_id == user["id"],
        ChatMessage.mode == mode_key
    ).order_by(ChatMessage.created_at).all()
    
    messages = [{"role": m.role, "content": m.content} for m in history]
    if not any(m["role"] == "system" for m in messages):
        messages.insert(0, {"role": "system", "content": SYSTEM_PROMPT})
finally:
    db.close()

# ==================== 显示历史消息 ====================
# 添加固定高度的滚动容器样式
st.markdown("""
<style>
/* 为聊天消息容器添加滚动 */
div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stChatMessage"]) {
    max-height: 600px;
    overflow-y: auto;
    padding: 10px;
    border: 1px solid #e0e0e0;
    border-radius: 10px;
    background-color: #fafafa;
    margin-bottom: 20px;
}

/* 自定义滚动条样式 */
div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stChatMessage"])::-webkit-scrollbar {
    width: 8px;
}
div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stChatMessage"])::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 10px;
}
div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stChatMessage"])::-webkit-scrollbar-thumb {
    background: #888;
    border-radius: 10px;
}
div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stChatMessage"])::-webkit-scrollbar-thumb:hover {
    background: #555;
}

/* 使用更通用的选择器 */
.main .block-container {
    max-height: 600px;
    overflow-y: auto;
}

/* 为聊天历史区域添加滚动容器 */
.chat-history-scroll {
    max-height: 600px;
    overflow-y: auto;
    padding: 10px;
    border: 1px solid #e0e0e0;
    border-radius: 10px;
    background-color: #fafafa;
    margin-bottom: 20px;
    scroll-behavior: smooth;
    cursor: pointer;
    user-select: none;
}

</style>
<script>
// 自动滚动到底部
function scrollToBottom() {
    const chatContainer = document.querySelector('.chat-history-scroll');
    if (chatContainer) {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
}
// 页面加载后滚动到底部
window.addEventListener('load', scrollToBottom);
// DOM更新后也滚动到底部
setTimeout(scrollToBottom, 100);
setTimeout(scrollToBottom, 500);
</script>
""", unsafe_allow_html=True)

# 限制显示的聊天记录数量（只显示最近20条，避免页面过长）
MAX_DISPLAY_MESSAGES = 20
display_messages = messages[1:]  # 跳过 system 消息
if len(display_messages) > MAX_DISPLAY_MESSAGES:
    # 只显示最近的N条消息
    display_messages = display_messages[-MAX_DISPLAY_MESSAGES:]
    # 显示提示信息
    if lang == 'zh':
        st.info(f"💡 仅显示最近 {MAX_DISPLAY_MESSAGES} 条消息（共 {len(messages)-1} 条），完整历史可在上方「查看历史对话」中查看")
    else:
        st.info(f"💡 Showing only the latest {MAX_DISPLAY_MESSAGES} messages (total {len(messages)-1}), view full history in 'View Chat History' above")

# 创建滚动容器（只在有历史消息时显示）
hide_display = st.session_state.get("chat_display_hidden", False)
if len(display_messages) > 0 and not hide_display:
    # 添加清空当前显示按钮
    col1, col2 = st.columns([3, 1])
    with col1:
        pass  # 占位
    with col2:
        if st.button("🗑️ " + ("清空当前显示" if lang == 'zh' else "Clear Display"), type="secondary", use_container_width=True, key="clear_display_chat"):
            # 设置隐藏标记（不删除数据库）
            st.session_state["chat_display_hidden"] = True
            st.rerun()
    
    chat_container = st.container()
    with chat_container:
        # 使用自定义CSS类，添加唯一ID以便JavaScript操作
        container_id = "chat-history-container"
        st.markdown(f'<div id="{container_id}" class="chat-history-scroll">', unsafe_allow_html=True)
        for msg in display_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 添加自动滚动到底部和双击回到顶部功能
        st.markdown("""
        <script>
        (function() {
            const container = document.getElementById('chat-history-container');
            if (container) {
                // 立即滚动到底部
                container.scrollTop = container.scrollHeight;
                // 延迟滚动（确保内容加载完成）
                setTimeout(() => {
                    container.scrollTop = container.scrollHeight;
                }, 100);
                setTimeout(() => {
                    container.scrollTop = container.scrollHeight;
                }, 500);
                
            }
        })();
        </script>
        """, unsafe_allow_html=True)
elif hide_display:
    st.info("当前聊天展示已清空，点击下方按钮即可恢复。" if lang == 'zh' else "Chat display cleared. Click below to restore.")
    if st.button("恢复显示" if lang == 'zh' else "Restore Display", key="restore_display_chat", use_container_width=True):
        st.session_state["chat_display_hidden"] = False
        st.rerun()
    
# ==================== 用户输入 + 流式输出 ====================
if lang == 'zh':
    placeholder_text = "快来跟我说点什么吧～"
else:
    placeholder_text = "Say something to me~"

if prompt := st.chat_input(placeholder_text):
    # 有新输入时自动恢复显示区域
    if st.session_state.get("chat_display_hidden"):
        st.session_state["chat_display_hidden"] = False
    messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # 保存用户消息
    db = SessionLocal()
    try:
        db.add(ChatMessage(
            user_id=user["id"], 
            mode=mode_key, 
            role="user", 
            content=prompt, 
            model=st.session_state.current_model
        ))
        db.commit()
    finally:
        db.close()

    with st.chat_message("assistant"):
        try:
            # 流式输出
            response_placeholder = st.empty()
            full_response = ""
            
            for chunk in stream_chat(messages, model=st.session_state.current_model):
                full_response += chunk
                response_placeholder.markdown(full_response + "▌")
                # 流式输出时自动滚动到底部
                st.markdown("""
                <script>
                (function() {
                    const container = document.querySelector('.chat-history-scroll');
                    if (container) {
                        container.scrollTop = container.scrollHeight;
                    }
                })();
                </script>
                """, unsafe_allow_html=True)
            
            response_placeholder.markdown(full_response)
            # 输出完成后再次滚动到底部
            st.markdown("""
            <script>
            (function() {
                const container = document.querySelector('.chat-history-scroll');
                if (container) {
                    container.scrollTop = container.scrollHeight;
                }
            })();
            </script>
            """, unsafe_allow_html=True)
        except Exception as e:
            error_msg = f"生成失败: {str(e)}" if lang == 'zh' else f"Generation failed: {str(e)}"
            st.error(error_msg)
            full_response = error_msg

    # 保存助手回复
    db = SessionLocal()
    try:
        db.add(ChatMessage(
            user_id=user["id"], 
            mode=mode_key, 
            role="assistant", 
            content=full_response, 
            model=st.session_state.current_model
        ))
        db.commit()
    finally:
        db.close()

    st.rerun()
