"""
RedBook-AI-Lab 主启动入口
基于 Ollama 本地大模型的小红书内容智能生成与风格仿写平台

使用方法：
    streamlit run main.py
"""

# 设置标准输出编码为 UTF-8，解决控制台中文乱码问题
import sys
import os
import io

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 设置标准输出和错误输出的编码
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    except:
        pass

if sys.stderr.encoding != 'utf-8':
    try:
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

import streamlit as st
import yaml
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
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"### 💬 {get_text('feature_chat_title')}")
    st.markdown(f"""
    - **双模式切换**：通用对话 / 小红书顾问
    - 自然语言交互，获取创作建议
    - **历史记录**：查看、搜索、删除历史对话
    """)

with col2:
    st.markdown(f"### ✍️ {get_text('feature_generate_title')}")
    st.markdown(f"""
    - 50+ 种爆文模板可选
    - 一键生成完整笔记（标题、正文、标签等）
    - **历史记录**：查看、搜索、管理生成内容
    """)

with col3:
    st.markdown(f"### 🎨 {get_text('feature_style_title')}")
    st.markdown(f"""
    - 从现有笔记提取风格特征
    - 生成相同风格的原创内容
    - **历史记录**：查看、搜索、管理仿写记录
    """)

st.markdown("")
col4, col5 = st.columns(2)

with col4:
    st.markdown(f"### 📊 {get_text('feature_evaluator_title')}")
    st.markdown(f"""
    - 10 维度自动评估内容质量
    - A/B 测试对比功能
    - **历史记录**：查看、搜索、管理评分记录
    """)

with col5:
    st.markdown(f"### 💕 {get_text('feature_lover_title')}")
    st.markdown(f"""
    - 8 大数值系统（好感度、心动值等）
    - 关键词触发机制
    - **历史记录**：查看、搜索、管理聊天记录
    """)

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
        
        - **智能对话**：
          - 双模式：通用对话（生活、情感、段子等）或小红书顾问（专业内容建议）
          - 支持查看历史对话、搜索、删除单条或清空所有记录
        
        - **内容生成**：
          - 选择或自定义主题，从 50+ 模板中选择
          - 生成完整笔记（标题、正文、话题标签、最佳发布时间、封面提示词）
          - 支持查看历史记录、搜索、查看完整内容、删除记录
        
        - **风格仿写**：
          - 输入参考笔记（上传文件或直接粘贴）
          - 自动提取风格特征，生成相同风格的新内容
          - 支持查看历史记录、搜索、查看完整内容、删除记录
        
        - **智能评分**：
          - 10 维度评估：标题吸引力、开头吸睛度、情绪价值等
          - 支持 A/B 测试，对比两个版本
          - 支持查看历史记录、搜索、查看完整评分、删除记录
        
        - **专属陪聊AI**：
          - 8 大数值系统：好感度、心动值、醋坛子、护短值、黏人值、信任度、撒娇能量、暗恋值
          - 关键词触发机制，根据对话内容智能调整数值
          - 每日奖励、亲亲充电等互动功能
          - 支持查看历史记录、搜索、删除记录
        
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
        
        - **Intelligent Chat**:
          - Dual modes: General chat (life, emotions, jokes, etc.) or Xiaohongshu consultant (professional content advice)
          - Support viewing chat history, searching, deleting individual or clearing all records
        
        - **Content Generation**:
          - Select or customize topics, choose from 50+ templates
          - Generate complete notes (title, body, topic tags, best publishing time, cover prompts)
          - Support viewing history, searching, viewing full content, deleting records
        
        - **Style Mimicry**:
          - Input reference notes (upload file or paste directly)
          - Automatically extract style features, generate new content with the same style
          - Support viewing history, searching, viewing full content, deleting records
        
        - **Smart Scoring**:
          - 10-dimensional evaluation: title appeal, opening attraction, emotional value, etc.
          - Support A/B testing, compare two versions
          - Support viewing history, searching, viewing full scores, deleting records
        
        - **Exclusive Companion AI**:
          - 8-value system: favorability, heart rate, jealousy, protection, clinginess, trust, coquetry energy, secret crush
          - Keyword trigger mechanism, intelligently adjust values based on conversation content
          - Daily rewards, kiss charging and other interactive features
          - Support viewing history, searching, deleting records
        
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
