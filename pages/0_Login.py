"""
登录/注册页面
"""
import streamlit as st
from auth import login, register
from core.i18n import init_language

# 初始化语言
init_language()
lang = st.session_state.get('language', 'zh')

# 页面配置
st.set_page_config(
    page_title="登录 - RedBook AI Lab",
    page_icon="🔐",
    layout="centered",
    initial_sidebar_state="collapsed"  # 初始状态为折叠
)

# 如果已登录，跳转到首页
if "user" in st.session_state:
    st.switch_page("main.py")

# 自定义样式 - 隐藏 Streamlit 默认的页面导航
st.markdown("""
<style>
    /* 彻底隐藏 Streamlit 默认的页面导航 */
    [data-testid="stSidebarNav"],
    nav[data-testid="stSidebarNav"],
    div[data-testid="stSidebarNav"],
    section[data-testid="stSidebarNav"],
    .stSidebarNav,
    nav.stSidebarNav,
    ul[data-testid="stSidebarNav"] {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        overflow: hidden !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* 隐藏侧边栏（登录页面不需要侧边栏） */
    section[data-testid="stSidebar"],
    div[data-testid="stSidebar"],
    .css-1d391kg {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
    }
    
    /* 调整主内容区域宽度 */
    .main .block-container {
        max-width: 600px;
        padding: 2rem;
    }
    
    /* 主内容区域居中 */
    .main {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
    }
    
    .login-container {
        max-width: 400px;
        padding: 2rem;
        background: white;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    h1 {
        text-align: center;
        color: #FF2442;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# 标题
if lang == 'zh':
    st.title("🔐 欢迎来到 RedBook AI Lab")
    st.markdown("---")
    
    # 登录/注册选择
    choice = st.radio("请选择", ["登录", "注册"], horizontal=True)
    
    st.markdown("---")
    
    if choice == "登录":
        st.subheader("登录")
        username = st.text_input("用户名", key="login_username")
        password = st.text_input("密码", type="password", key="login_password")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("登录", type="primary", use_container_width=True):
                if login(username, password):
                    st.success("登录成功！正在跳转...")
                    import time
                    time.sleep(0.5)  # 短暂延迟让用户看到成功消息
                    st.switch_page("main.py")
        
        with col2:
            if st.button("返回首页", use_container_width=True):
                st.switch_page("main.py")
    else:
        st.subheader("注册")
        username = st.text_input("用户名", key="register_username", help="用户名不能超过50个字符")
        password = st.text_input("密码", type="password", key="register_password", help="密码长度6-32位，必须包含大小写字母和数字")
        password_confirm = st.text_input("确认密码", type="password", key="register_password_confirm")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("注册", type="primary", use_container_width=True):
                if not username or not password:
                    st.error("用户名和密码不能为空")
                elif password != password_confirm:
                    st.error("两次输入的密码不一致")
                else:
                    if register(username, password):
                        st.success("注册成功！请切换到登录页面")
        
        with col2:
            if st.button("返回首页", use_container_width=True):
                st.switch_page("main.py")
else:
    st.title("🔐 Welcome to RedBook AI Lab")
    st.markdown("---")
    
    # Login/Register choice
    choice = st.radio("Please choose", ["Login", "Register"], horizontal=True)
    
    st.markdown("---")
    
    if choice == "Login":
        st.subheader("Login")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Login", type="primary", use_container_width=True):
                if login(username, password):
                    st.success("Login successful! Redirecting...")
                    import time
                    time.sleep(0.5)  # 短暂延迟让用户看到成功消息
                    st.switch_page("main.py")
        
        with col2:
            if st.button("Back to Home", use_container_width=True):
                st.switch_page("main.py")
    else:
        st.subheader("Register")
        username = st.text_input("Username", key="register_username", help="Username cannot exceed 50 characters")
        password = st.text_input("Password", type="password", key="register_password", help="Password length 6-32 characters, must contain uppercase, lowercase letters and numbers")
        password_confirm = st.text_input("Confirm Password", type="password", key="register_password_confirm")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Register", type="primary", use_container_width=True):
                if not username or not password:
                    st.error("Username and password cannot be empty")
                elif password != password_confirm:
                    st.error("Passwords do not match")
                else:
                    if register(username, password):
                        st.success("Registration successful! Please switch to login page")
        
        with col2:
            if st.button("Back to Home", use_container_width=True):
                st.switch_page("main.py")

