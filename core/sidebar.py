"""
共享侧边栏组件

所有页面共用的侧边栏导航，确保语言状态一致。
"""

import streamlit as st
import os
import base64
from pathlib import Path
from core.i18n import init_language, get_text, switch_language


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


def render_sidebar(show_about: bool = True):
    """
    渲染侧边栏导航
    
    Args:
        show_about: 是否显示"关于"部分，默认为 True
    """
    # 隐藏 Streamlit 默认的页面导航
    st.markdown("""
    <style>
    /* 只隐藏 Streamlit 默认的页面导航，不影响其他内容 */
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
        width: 0 !important;
    }
    
    /* 确保侧边栏内容可见 */
    section[data-testid="stSidebar"] {
        padding-top: 1rem !important;
    }
    
    /* 确保侧边栏内容区域可见 */
    section[data-testid="stSidebar"] > div[class*="css-"],
    section[data-testid="stSidebar"] > div:not([data-testid="stSidebarNav"]) {
        display: block !important;
        visibility: visible !important;
    }
    
    </style>
    <script>
    function scrollToTop() {
        // 滚动整个页面到顶部
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
        // 也滚动主内容区域到顶部
        const mainContent = document.querySelector('.main .block-container');
        if (mainContent) {
            mainContent.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        }
        // 滚动所有可滚动容器到顶部
        document.querySelectorAll('.chat-history-scroll').forEach(container => {
            container.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }
    </script>
    """, unsafe_allow_html=True)
    
    # 初始化语言
    init_language()
    lang = st.session_state.get('language', 'zh')
    
    # 加载图标
    icon_base64 = load_icon_base64()
    icon_path = Path("assets/icon.png")
    icon_exists = icon_path.exists()
    
    # 应用标题（放在最上面）- 使用图标
    if icon_exists:
        try:
            # 使用HTML直接显示图标，更可靠
            icon_base64 = load_icon_base64()
            if icon_base64:
                st.markdown(f"""
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 1rem;">
                    <img src="data:image/png;base64,{icon_base64}" alt="Logo" style="width: 32px; height: 32px; object-fit: contain; display: block;" />
                    <h1 style="margin: 0; font-size: 1.5rem;">{get_text('app_title')}</h1>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.title("📝 " + get_text('app_title'))
        except Exception as e:
            st.title("📝 " + get_text('app_title'))
    else:
        st.title("📝 " + get_text('app_title'))
    
    st.markdown("---")
    
    # 语言切换器（简洁版，只占一行）
    col1, col2 = st.columns([3, 1])
    with col1:
        lang_display = '中文' if lang == 'zh' else 'English'
        lang_icon = '🇨🇳' if lang == 'zh' else '🇺🇸'
        st.markdown(f"<small>{lang_icon} {lang_display}</small>", unsafe_allow_html=True)
    with col2:
        if st.button("🌐", key="lang_switch_sidebar", help=get_text('switch_language'), use_container_width=True):
            switch_language()
    
    st.markdown("---")
    
    # 功能导航
    st.markdown(f"### {get_text('nav_title')}")
    
    # 可点击的页面导航链接
    pages_config = {
        'zh': [
            ('main', '🏠 主页', 'main.py'),
            ('1_Chat', '💬 智能对话', 'pages/1_Chat.py'),
            ('2_Generate', '✍️ 内容生成', 'pages/2_Generate.py'),
            ('3_Style_Mimic', '🎨 风格仿写', 'pages/3_Style_Mimic.py'),
            ('4_Evaluator', '📊 智能评分', 'pages/4_Evaluator.py'),
            ('7_Lover', '💕 专属陪聊', 'pages/7_Lover.py'),
        ],
        'en': [
            ('main', '🏠 Home', 'main.py'),
            ('1_Chat', '💬 Chat', 'pages/1_Chat.py'),
            ('2_Generate', '✍️ Generate', 'pages/2_Generate.py'),
            ('3_Style_Mimic', '🎨 Style Mimic', 'pages/3_Style_Mimic.py'),
            ('4_Evaluator', '📊 Evaluator', 'pages/4_Evaluator.py'),
            ('7_Lover', '💕 Companion', 'pages/7_Lover.py'),
        ]
    }
    
    pages = pages_config.get(lang, pages_config['zh'])
    
    # 获取当前页面文件名（使用更可靠的方法）
    try:
        import __main__
        caller_file = getattr(__main__, '__file__', '')
        if not caller_file:
            # 尝试从 sys.modules 获取
            import sys
            if '__main__' in sys.modules:
                caller_file = getattr(sys.modules['__main__'], '__file__', '')
        
        if 'main.py' in caller_file or caller_file.endswith('main.py'):
            current_page = 'main.py'
        else:
            current_page = os.path.basename(caller_file) if caller_file else 'main.py'
    except Exception:
        current_page = 'main.py'
    
    for page_id, page_name, page_path in pages:
        # 检查是否是当前页面
        page_file = os.path.basename(page_path)
        is_current = (current_page == page_file or 
                     (page_file == 'main.py' and current_page == 'main.py'))
        
        # 使用更柔和的 secondary 样式（统一使用，不区分当前页面）
        if st.button(page_name, key=f"nav_{page_id}_{lang}", use_container_width=True, type="secondary"):
            st.switch_page(page_path)
    
    # 关于部分（放在导航栏最下面，可选）
    if show_about:
        st.markdown("---")
        # 使用图标替换📝
        if icon_exists:
            try:
                icon_base64 = load_icon_base64()
                if icon_base64:
                    st.markdown(f"""
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 0.5rem;">
                        <img src="data:image/png;base64,{icon_base64}" alt="Logo" style="width: 20px; height: 20px; object-fit: contain; display: block;" />
                        <h3 style="margin: 0;">{get_text('about_title')}</h3>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"### {get_text('about_title')}")
            except Exception:
                st.markdown(f"### {get_text('about_title')}")
        else:
            st.markdown(f"### {get_text('about_title')}")
        st.markdown(f"""
        {get_text('about_desc')}
        
        **{get_text('compliance')}**
        """)
