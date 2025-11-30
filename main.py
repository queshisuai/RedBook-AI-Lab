"""
RedBook-AI-Lab 主启动入口
基于 Ollama 本地大模型的小红书内容智能生成与风格仿写平台

使用方法：
    streamlit run main.py
"""

import streamlit as st
import yaml
import sys
import os
from pathlib import Path
from core.i18n import init_language, get_text, switch_language

# 添加项目根目录到 Python 路径，确保可以导入模块
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入认证模块
try:
    from auth import get_current_user, login, register, logout
    AUTH_ENABLED = True
except ImportError as e:
    AUTH_ENABLED = False
    import traceback
    error_detail = str(e)
    st.warning(f"认证模块导入失败: {error_detail}\n\n请确保：\n1. 已安装所有依赖: pip install -r requirements.txt\n2. 已配置数据库连接（.env 文件或 secrets.toml）\n3. PostgreSQL 数据库已启动")
except Exception as e:
    AUTH_ENABLED = False
    error_detail = str(e)
    st.warning(f"认证模块初始化失败: {error_detail}\n\n请检查数据库配置和连接")

# 初始化语言
init_language()


def load_config():
    """加载配置文件"""
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return {
            'app': {
                'title': 'RedBook-AI-Lab',
                'icon': '📝'
            }
        }


# 页面配置（必须在最前面）
config = load_config()
st.set_page_config(
    page_title=config.get('app', {}).get('title', 'RedBook-AI-Lab'),
    page_icon=config.get('app', {}).get('icon', '📝'),
    layout='wide',
    initial_sidebar_state=config.get('app', {}).get('sidebar_state', 'expanded')
)

# ==================== 登录拦截 ====================
if AUTH_ENABLED:
    if "user" not in st.session_state:
        # 未登录，跳转到登录页面
        st.switch_page("pages/0_Login.py")
    else:
        # 已登录，显示用户信息和退出按钮（在侧边栏中）
        pass  # 用户信息将在侧边栏中显示

# 自定义 CSS
st.markdown("""
<style>
/* 彻底隐藏 Streamlit 默认的页面导航（已在 sidebar.py 中处理） */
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

.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    color: #FF2442;
    text-align: center;
    margin-bottom: 2rem;
}
.sub-header {
    font-size: 1.2rem;
    color: #666;
    text-align: center;
    margin-bottom: 2rem;
}
/* 导航按钮使用默认的 secondary 样式，更柔和 */
.stButton>button[kind="secondary"] {
    background-color: #f0f2f6;
    color: #262730;
    border: 1px solid #d1d5db;
    border-radius: 5px;
}
.stButton>button[kind="secondary"]:hover {
    background-color: #e5e7eb;
    border-color: #9ca3af;
}
.nav-link {
    display: block;
    padding: 0.5rem 0;
    color: #1f77b4;
    text-decoration: none;
    cursor: pointer;
}
.nav-link:hover {
    color: #FF2442;
    text-decoration: underline;
}
</style>
""", unsafe_allow_html=True)

# 侧边栏（使用共享组件）
if AUTH_ENABLED and "user" in st.session_state:
    from core.sidebar import render_sidebar
    with st.sidebar:
        render_sidebar()
        st.markdown("---")
        # 显示用户信息和退出按钮
        st.success(f"用户：{st.session_state.user['username']}")
        if st.button("退出登录", use_container_width=True):
            logout()
elif not AUTH_ENABLED:
    # 如果认证未启用，正常显示侧边栏
    from core.sidebar import render_sidebar
    with st.sidebar:
        render_sidebar()

# 获取当前语言（用于主页面内容）
lang = st.session_state.get('language', 'zh')

# 主页面内容
st.markdown(f'<h1 class="main-header">{get_text("app_title")}</h1>', unsafe_allow_html=True)
st.markdown(f'<p class="sub-header">{get_text("app_subtitle")}</p>', unsafe_allow_html=True)

st.markdown("---")

# 功能简介
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"### 💬 {get_text('feature_chat_title')}")
    st.markdown(get_text('feature_chat_desc'))

with col2:
    st.markdown(f"### ✍️ {get_text('feature_generate_title')}")
    st.markdown(get_text('feature_generate_desc'))

with col3:
    st.markdown(f"### 🎨 {get_text('feature_style_title')}")
    st.markdown(get_text('feature_style_desc'))

with col4:
    st.markdown(f"### 📊 {get_text('feature_evaluator_title')}")
    st.markdown(get_text('feature_evaluator_desc'))

st.markdown("---")

# 快速开始
st.markdown(f"### 🚀 {get_text('quick_start_title')}")
st.markdown(f"""
1. {get_text('quick_start_step1')}
2. {get_text('quick_start_step2')}
3. {get_text('quick_start_step3')}
""")

# 使用说明
with st.expander("📖 详细使用说明" if lang == 'zh' else "📖 Detailed Instructions"):
    if lang == 'zh':
        st.markdown("""
        ### 安装步骤
        
        1. **安装 Ollama**
           - Windows: 访问 https://ollama.ai/download 下载安装
           - macOS: `brew install ollama`
           - Linux: `curl -fsSL https://ollama.ai/install.sh | sh`
        
        2. **拉取模型**
           ```bash
           ollama pull deepseek-r1:7b
           # 或
           ollama pull llama3.1:8b
           ```
        
        3. **安装依赖**
           ```bash
           pip install -r requirements.txt
           ```
        
        4. **运行项目**
           ```bash
           py -m streamlit run main.py
           ```
        
        ### 功能说明
        
        - **智能对话**：与模型进行多轮对话，获取创作建议
        - **内容生成**：选择模板和主题，生成完整笔记
        - **风格仿写**：输入参考笔记，生成相同风格的新内容
        - **智能评分**：评估内容质量，获得改进建议
        
        ### 注意事项
        
        - 所有处理均在本地完成，不会上传任何数据
        - 推荐使用 deepseek-r1:7b 或 llama3.1:8b 模型
        - 至少需要 8GB RAM，推荐 16GB+
        """)
    else:
        st.markdown("""
        ### Installation Steps
        
        1. **Install Ollama**
           - Windows: Visit https://ollama.ai/download to download
           - macOS: `brew install ollama`
           - Linux: `curl -fsSL https://ollama.ai/install.sh | sh`
        
        2. **Pull Models**
           ```bash
           ollama pull deepseek-r1:7b
           # or
           ollama pull llama3.1:8b
           ```
        
        3. **Install Dependencies**
           ```bash
           pip install -r requirements.txt
           ```
        
        4. **Run Project**
           ```bash
           py -m streamlit run main.py
           ```
        
        ### Features
        
        - **Intelligent Chat**: Multi-turn dialogue with the model for creative advice
        - **Content Generation**: Select templates and topics to generate complete notes
        - **Style Mimicry**: Input reference notes to generate new content with the same style
        - **Smart Scoring**: Evaluate content quality and get improvement suggestions
        
        ### Notes
        
        - All processing is done locally, no data is uploaded
        - Recommended models: deepseek-r1:7b or llama3.1:8b
        - Minimum 8GB RAM, recommended 16GB+
        """)

# 页脚
st.markdown("---")
footer_text = " | 完全合规 | 本地运行 | 隐私安全" if lang == 'zh' else "Graduation Project | Fully Compliant | Local Run | Privacy Secure"
st.markdown(
    f"<div style='text-align: center; color: #999;'>{footer_text}</div>",
    unsafe_allow_html=True
)
