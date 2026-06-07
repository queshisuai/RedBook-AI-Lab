"""
登录/注册页面 - 参考示例图片重新设计
"""
import streamlit as st
from auth import login, register
from core.i18n import init_language
import base64
from pathlib import Path

# 初始化语言
init_language()
lang = st.session_state.get('language', 'zh')

# 加载图标
def load_icon_base64():
    """加载图标并转换为base64"""
    if 'icon_base64' not in st.session_state:
        icon_path = Path("assets/icon.png")
        if icon_path.exists():
            try:
                with open(icon_path, "rb") as f:
                    icon_data = f.read()
                    icon_base64 = base64.b64encode(icon_data).decode()
                    st.session_state.icon_base64 = icon_base64
            except Exception:
                st.session_state.icon_base64 = ''
        else:
            st.session_state.icon_base64 = ''
    return st.session_state.get('icon_base64', '')

icon_base64 = load_icon_base64()

# 页面配置
st.set_page_config(
    page_title="登录 - RedBook AI Lab",
    page_icon="🔐",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 如果已登录，跳转到首页
if "user" in st.session_state:
    st.switch_page("main.py")

# 自定义样式 - 参考示例图片设计
st.markdown("""
<style>
    /* 隐藏所有默认元素 */
    [data-testid="stSidebarNav"],
    nav[data-testid="stSidebarNav"],
    div[data-testid="stSidebarNav"],
    section[data-testid="stSidebarNav"],
    .stSidebarNav,
    nav.stSidebarNav,
    ul[data-testid="stSidebarNav"],
    section[data-testid="stSidebar"],
    div[data-testid="stSidebar"] {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
    }
    
    /* 页面背景 - 纯白色背景 */
    .stApp {
        background: #FFFFFF;
        min-height: 100vh;
    }
    
    /* 主内容区域 */
    .main .block-container {
        max-width: 480px;
        padding: 0;
        margin: auto;
    }
    
    .main {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
        padding: 2rem 1rem;
    }
    
    /* 白色登录卡片（参考示例2） */
    .login-card {
        background: #ffffff;
        border-radius: 24px;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        padding: 3rem 2.5rem;
        width: 100%;
        max-width: 450px;
        margin: auto;
        animation: slideUp 0.5s ease-out;
    }
    
    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Logo区域 - 完全隐藏 */
    .login-logo {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    .logo-icon {
        display: none !important;
        width: 0;
        height: 0;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    /* 标题样式 */
    .login-title {
        font-size: 28px;
        font-weight: 700;
        color: #1a1a1a;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .login-subtitle {
        font-size: 14px;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* 输入框样式（参考示例2） */
    .stTextInput > div > div > input {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        color: #1a1a1a;
        padding: 0.875rem 1rem 0.875rem 2.5rem;
        font-size: 15px;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        outline: none;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #999;
    }
    
    /* 输入框容器 - 添加图标 */
    .stTextInput > div {
        position: relative;
    }
    
    /* 标签样式 */
    label {
        color: #1a1a1a !important;
        font-weight: 500;
        font-size: 14px;
        margin-bottom: 0.5rem;
        display: block;
    }
    
    /* 密码输入框特殊处理 */
    .stTextInput[data-baseweb="input"] {
        position: relative;
    }
    
    /* 按钮样式（参考示例2） */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.875rem 2rem;
        font-weight: 600;
        font-size: 16px;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        margin-top: 1rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* 次要按钮（创建账户） */
    .stButton > button[kind="secondary"] {
        background: #ffffff;
        color: #1a1a1a;
        border: 1px solid #e0e0e0;
        box-shadow: none;
    }
    
    .stButton > button[kind="secondary"]:hover {
        background: #f5f5f5;
        border-color: #d0d0d0;
    }
    
    /* Radio按钮样式 - 防止重复显示 */
    .stRadio > div {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 0.5rem;
        border: 1px solid #e0e0e0;
    }
    
    .stRadio label {
        color: #1a1a1a !important;
        font-weight: 500;
    }
    
    /* 确保radio按钮不重复 */
    .stRadio {
        display: block !important;
    }
    
    .stRadio > div > div {
        display: flex !important;
        gap: 0.5rem;
    }
    
    /* 隐藏可能的重复元素 */
    .stRadio > div > div > div:not(:first-child) {
        display: none !important;
    }
    
    /* 分割线 */
    hr {
        border-color: #e0e0e0;
        margin: 1.5rem 0;
    }
    
    /* 成功/错误消息 */
    .stSuccess, .stError {
        background: #f8f9fa;
        border-radius: 12px;
        border: 1px solid #e0e0e0;
        padding: 1rem;
        margin-top: 1rem;
    }
    
    /* 隐藏Streamlit默认标题 */
    h1, h2, h3 {
        margin-top: 0;
    }
    
    /* 隐藏副标题和radio按钮（圈出的部分） */
    .login-subtitle,
    p.login-subtitle,
    div[data-testid="stRadio"] {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* 表单间距 */
    .element-container {
        margin-bottom: 1.25rem;
    }
    
    /* 链接样式 */
    a {
        color: #667eea;
        text-decoration: none;
    }
    
    a:hover {
        text-decoration: underline;
    }
</style>
""", unsafe_allow_html=True)



# Logo和标题区域
icon_path = Path("assets/icon.png")
icon_exists = icon_path.exists()

if lang == 'zh':
    # 显示图标（如果存在）
    if icon_exists:
        try:
            icon_base64 = load_icon_base64()
            if icon_base64:
                st.markdown(f"""
                <div style="text-align: center; margin-bottom: 1.5rem;">
                    <img src="data:image/png;base64,{icon_base64}" alt="Logo" style="width: 250px; height: 250px; object-fit: contain; display: block; margin: 0 auto;" />
                </div>
                """, unsafe_allow_html=True)
        except Exception:
            pass
    
    # 隐藏副标题和radio按钮
    st.markdown("""
    <style>
    /* 隐藏副标题 */
    .login-subtitle {
        display: none !important;
    }
    /* 隐藏radio按钮，使用隐藏的selectbox替代 */
    div[data-testid="stRadio"] {
        display: none !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # 登录/注册选择（支持session_state切换）- 使用隐藏的radio
    default_choice = st.session_state.get("login_choice", "登录")
    choice = st.radio("", ["登录", "注册"], horizontal=True, label_visibility="collapsed", 
                     index=0 if default_choice == "登录" else 1, key="hidden_choice")
    
    # 根据当前模式动态显示标题
    if choice == "登录":
        st.markdown('<h1 class="login-title">登录账户</h1>', unsafe_allow_html=True)
    else:
        st.markdown('<h1 class="login-title">注册账户</h1>', unsafe_allow_html=True)
    
    # 不显示分割线，因为radio已隐藏
    
    if choice == "登录":
        # 用户名输入（使用邮箱图标样式）
        username = st.text_input("用户名 *", key="login_username", placeholder="请输入用户名")
        password = st.text_input("密码 *", type="password", key="login_password", placeholder="请输入密码")
        
        # 记住我和忘记密码（暂时简化）
        col1, col2 = st.columns([1, 1])
        with col1:
            remember_me = st.checkbox("记住我", key="remember_me")
        
        # 登录按钮
        if st.button("登录 →", type="primary", use_container_width=True):
            if not username or not password:
                st.error("请输入用户名和密码")
            elif login(username, password):
                st.success("登录成功！正在跳转...")
                import time
                time.sleep(0.5)
                st.switch_page("main.py")
            else:
                st.error("用户名或密码错误")
        
        # 创建账户提示
        st.markdown("---")
        st.markdown('<p style="text-align: center; color: #666; font-size: 14px; margin-bottom: 0.5rem;">还没有账户?</p>', unsafe_allow_html=True)
        if st.button("创建账户", type="secondary", use_container_width=True):
            st.session_state.login_choice = "注册"
            st.rerun()
    else:
        # 注册表单
        username = st.text_input("用户名 *", key="register_username", placeholder="请输入用户名", help="用户名不能超过50个字符")
        password = st.text_input("密码 *", type="password", key="register_password", placeholder="请输入密码", help="密码长度6-32位，必须包含大小写字母和数字")
        password_confirm = st.text_input("确认密码 *", type="password", key="register_password_confirm", placeholder="请再次输入密码")
        
        # 注册按钮
        if st.button("注册 →", type="primary", use_container_width=True):
            if not username or not password:
                st.error("用户名和密码不能为空")
            elif password != password_confirm:
                st.error("两次输入的密码不一致")
            else:
                if register(username, password):
                    st.success("注册成功！请切换到登录页面")
                    st.session_state.login_choice = "登录"
                    st.rerun()
                else:
                    st.error("注册失败，用户名可能已存在")
        
        # 返回登录
        st.markdown("---")
        st.markdown('<p style="text-align: center; color: #666; font-size: 14px; margin-bottom: 0.5rem;">已有账户?</p>', unsafe_allow_html=True)
        if st.button("返回登录", type="secondary", use_container_width=True):
            st.session_state.login_choice = "登录"
            st.rerun()
else:
    # 显示图标（如果存在）
    if icon_exists:
        try:
            icon_base64 = load_icon_base64()
            if icon_base64:
                st.markdown(f"""
                <div style="text-align: center; margin-bottom: 1.5rem;">
                    <img src="data:image/png;base64,{icon_base64}" alt="Logo" style="width: 64px; height: 64px; object-fit: contain; display: block; margin: 0 auto;" />
                </div>
                """, unsafe_allow_html=True)
        except Exception:
            pass
    
    # 隐藏副标题和radio按钮
    st.markdown("""
    <style>
    /* 隐藏副标题 */
    .login-subtitle {
        display: none !important;
    }
    /* 隐藏radio按钮 */
    div[data-testid="stRadio"] {
        display: none !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # 登录/注册选择（支持session_state切换）- 使用隐藏的radio
    default_choice = st.session_state.get("login_choice", "Login")
    choice = st.radio("", ["Login", "Register"], horizontal=True, label_visibility="collapsed",
                     index=0 if default_choice == "Login" else 1, key="hidden_choice")
    
    # 根据当前模式动态显示标题
    if choice == "Login":
        st.markdown('<h1 class="login-title">Login Account</h1>', unsafe_allow_html=True)
    else:
        st.markdown('<h1 class="login-title">Register Account</h1>', unsafe_allow_html=True)
    
    # 不显示分割线，因为radio已隐藏
    
    if choice == "Login":
        username = st.text_input("Username *", key="login_username", placeholder="Please enter username")
        password = st.text_input("Password *", type="password", key="login_password", placeholder="Please enter password")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            remember_me = st.checkbox("Remember me", key="remember_me")
        
        if st.button("Login →", type="primary", use_container_width=True):
            if not username or not password:
                st.error("Please enter username and password")
            elif login(username, password):
                st.success("Login successful! Redirecting...")
                import time
                time.sleep(0.5)
                st.switch_page("main.py")
            else:
                st.error("Invalid username or password")
        
        st.markdown("---")
        st.markdown('<p style="text-align: center; color: #666; font-size: 14px; margin-bottom: 0.5rem;">Don\'t have an account yet?</p>', unsafe_allow_html=True)
        if st.button("Create Account", type="secondary", use_container_width=True):
            st.session_state.login_choice = "Register"
            st.rerun()
    else:
        username = st.text_input("Username *", key="register_username", placeholder="Please enter username", help="Username cannot exceed 50 characters")
        password = st.text_input("Password *", type="password", key="register_password", placeholder="Please enter password", help="Password length 6-32 characters, must contain uppercase, lowercase letters and numbers")
        password_confirm = st.text_input("Confirm Password *", type="password", key="register_password_confirm", placeholder="Please enter password again")
        
        if st.button("Register →", type="primary", use_container_width=True):
            if not username or not password:
                st.error("Username and password cannot be empty")
            elif password != password_confirm:
                st.error("Passwords do not match")
            else:
                if register(username, password):
                    st.success("Registration successful! Please switch to login page")
                    st.session_state.login_choice = "Login"
                    st.rerun()
                else:
                    st.error("Registration failed, username may already exist")
        
        st.markdown("---")
        st.markdown('<p style="text-align: center; color: #666; font-size: 14px; margin-bottom: 0.5rem;">Already have an account?</p>', unsafe_allow_html=True)
        if st.button("Back to Login", type="secondary", use_container_width=True):
            st.session_state.login_choice = "Login"
            st.rerun()

# 关闭登录卡片
st.markdown('</div>', unsafe_allow_html=True)
