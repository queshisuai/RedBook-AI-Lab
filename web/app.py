"""
Streamlit 主应用入口

提供多页面导航和全局配置。
"""

import streamlit as st
import yaml
from pathlib import Path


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


def main():
    """主函数：配置 Streamlit 应用"""
    config = load_config()
    
    # 页面配置
    st.set_page_config(
        page_title=config.get('app', {}).get('title', 'RedBook-AI-Lab'),
        page_icon=config.get('app', {}).get('icon', '📝'),
        layout='wide',
        initial_sidebar_state=config.get('app', {}).get('sidebar_state', 'expanded')
    )
    
    # 自定义 CSS
    st.markdown("""
    <style>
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
    .stButton>button {
        background-color: #FF2442;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 0.5rem 2rem;
    }
    .stButton>button:hover {
        background-color: #FF5070;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # 侧边栏
    with st.sidebar:
        st.title("📝 RedBook-AI-Lab")
        st.markdown("---")
        st.markdown("### 功能导航")
        st.markdown("""
        - 💬 [智能对话](./1_Chat)
        - ✍️ [内容生成](./2_Generate)
        - 🎨 [风格仿写](./3_Style_Mimic)
        - 📊 [智能评分](./4_Evaluator)
        """)
        st.markdown("---")
        st.markdown("### 关于")
        st.markdown("""
        基于 Ollama 本地大模型的小红书内容智能生成与风格仿写平台
        
        **完全合规 | 本地运行 | 隐私安全**
        """)
    
    # 主页面内容
    st.markdown('<h1 class="main-header">RedBook-AI-Lab</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">基于 Ollama 本地大模型的小红书内容智能生成与风格仿写平台</p>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 功能简介
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("### 💬 智能对话")
        st.markdown("与本地大模型进行自然语言交互，获取内容创作建议和灵感。")
    
    with col2:
        st.markdown("### ✍️ 内容生成")
        st.markdown("基于 50+ 种爆文模板，一键生成高质量的小红书风格笔记。")
    
    with col3:
        st.markdown("### 🎨 风格仿写")
        st.markdown("从现有笔记中提取风格特征，生成相同风格的原创内容。")
    
    with col4:
        st.markdown("### 📊 智能评分")
        st.markdown("10 维度自动评估生成内容的质量，提供改进建议。")
    
    st.markdown("---")
    
    # 快速开始
    st.markdown("### 🚀 快速开始")
    st.markdown("""
    1. 确保 Ollama 服务正在运行（默认端口 11434）
    2. 确保已拉取模型（如 qwen2.5:14b 或 llama3.1:8b）
    3. 在左侧导航栏选择功能模块开始使用
    """)
    
    # 使用说明
    with st.expander("📖 详细使用说明"):
        st.markdown("""
        ### 安装步骤
        
        1. **安装 Ollama**
           - Windows: 访问 https://ollama.ai/download 下载安装
           - macOS: `brew install ollama`
           - Linux: `curl -fsSL https://ollama.ai/install.sh | sh`
        
        2. **拉取模型**
           ```bash
           ollama pull qwen2.5:14b
           # 或
           ollama pull llama3.1:8b
           ```
        
        3. **安装依赖**
           ```bash
           pip install -r requirements.txt
           ```
        
        4. **运行项目**
           ```bash
           streamlit run main.py
           ```
        
        ### 功能说明
        
        - **智能对话**：与模型进行多轮对话，获取创作建议
        - **内容生成**：选择模板和主题，生成完整笔记
        - **风格仿写**：输入参考笔记，生成相同风格的新内容
        - **智能评分**：评估内容质量，获得改进建议
        
        ### 注意事项
        
        - 所有处理均在本地完成，不会上传任何数据
        - 建议使用 14B 或以上参数的模型以获得更好效果
        - 至少需要 16GB RAM，推荐 32GB+
        """)
    
    # 页脚
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #999;'>"
        "毕业设计项目 | 完全合规 | 本地运行 | 隐私安全"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
