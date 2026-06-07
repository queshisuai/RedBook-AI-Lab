"""
国际化（i18n）模块

管理应用的中英文切换功能。
"""

# 语言文本字典
TEXTS = {
    'zh': {
        # 导航
        'nav_chat': '智能对话',
        'nav_generate': '内容生成',
        'nav_style': '风格仿写',
        'nav_evaluator': '智能评分',
        # 主页面
        'app_title': 'RedBook-AI-Lab',
        'app_subtitle': '基于 Ollama 本地大模型的小红书内容智能生成与风格仿写平台',
        'nav_title': '功能导航',
        'about_title': '关于',
        'about_desc': '基于 Ollama 本地大模型的小红书内容智能生成与风格仿写平台',
        'compliance': '完全合规 | 本地运行 | 隐私安全',
        # 功能说明
        'feature_chat_title': '智能对话',
        'feature_chat_desc': '与本地大模型进行自然语言交互，获取内容创作建议和灵感。',
        'feature_generate_title': '内容生成',
        'feature_generate_desc': '基于 50+ 种爆文模板，一键生成高质量的小红书风格笔记。',
        'feature_style_title': '风格仿写',
        'feature_style_desc': '从现有笔记中提取风格特征，生成相同风格的原创内容。',
        'feature_evaluator_title': '智能评分',
        'feature_evaluator_desc': '10 维度自动评估生成内容的质量，提供改进建议。',
        'feature_lover_title': '专属陪聊AI',
        'feature_lover_desc': '8大数值系统，个性化AI伴侣，关键词触发机制。',
        # 快速开始
        'quick_start_title': '快速开始',
        'quick_start_step1': '确保 Ollama 服务正在运行（默认端口 11434）',
        'quick_start_step2': '确保已拉取模型（如 deepseek-r1:7b 或 llama3.1:8b）',
        'quick_start_step3': '在左侧导航栏选择功能模块开始使用',
        # 语言切换
        'switch_language': '切换语言',
        'language': '语言',
    },
    'en': {
        # Navigation
        'nav_chat': 'Chat',
        'nav_generate': 'Generate',
        'nav_style': 'Style Mimic',
        'nav_evaluator': 'Evaluator',
        # Main page
        'app_title': 'RedBook-AI-Lab',
        'app_subtitle': 'Xiaohongshu Content Generation Platform Based on Ollama Local LLM',
        'nav_title': 'Navigation',
        'about_title': 'About',
        'about_desc': 'Xiaohongshu Content Generation Platform Based on Ollama Local LLM',
        'compliance': 'Fully Compliant | Local Run | Privacy Secure',
        # Features
        'feature_chat_title': 'Intelligent Chat',
        'feature_chat_desc': 'Natural language interaction with local LLM for content creation advice.',
        'feature_generate_title': 'Content Generation',
        'feature_generate_desc': 'Generate high-quality Xiaohongshu-style notes using 50+ viral templates.',
        'feature_style_title': 'Style Mimicry',
        'feature_style_desc': 'Extract style features from existing notes and generate original content with the same style.',
        'feature_evaluator_title': 'Smart Scoring',
        'feature_evaluator_desc': '10-dimensional automatic quality assessment with improvement suggestions.',
        'feature_lover_title': 'Exclusive Companion AI',
        'feature_lover_desc': '8-value system, personalized AI companion with keyword triggers.',
        # Quick start
        'quick_start_title': 'Quick Start',
        'quick_start_step1': 'Ensure Ollama service is running (default port 11434)',
        'quick_start_step2': 'Ensure models are pulled (e.g., deepseek-r1:7b or llama3.1:8b)',
        'quick_start_step3': 'Select a feature module from the left navigation bar',
        # Language switch
        'switch_language': 'Switch Language',
        'language': 'Language',
    }
}


def get_text(key: str, lang: str = None) -> str:
    """
    获取翻译文本
    
    Args:
        key: 文本键名
        lang: 语言代码（'zh' 或 'en'），如果为 None 则从 session_state 获取
        
    Returns:
        翻译后的文本
    """
    import streamlit as st
    
    if lang is None:
        lang = st.session_state.get('language', 'zh')
    
    return TEXTS.get(lang, {}).get(key, key)


def init_language():
    """初始化语言设置"""
    import streamlit as st
    if 'language' not in st.session_state:
        st.session_state.language = 'zh'


def switch_language():
    """切换语言"""
    import streamlit as st
    current = st.session_state.get('language', 'zh')
    st.session_state.language = 'en' if current == 'zh' else 'zh'
    st.rerun()

