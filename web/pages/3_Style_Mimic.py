"""
风格仿写页面

从参考笔记中提取风格，生成相同风格的新内容。
"""

import streamlit as st
from style.mimic import StyleMimic
from style.extractor import StyleExtractor
import yaml


def load_config():
    """加载配置"""
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except:
        return {}


def main():
    """主函数"""
    st.title("🎨 风格仿写")
    st.markdown("从现有笔记中提取风格特征，生成相同风格的原创内容。")
    
    # 初始化
    if 'style_mimic' not in st.session_state:
        try:
            st.session_state.style_mimic = StyleMimic()
            st.session_state.style_extractor = StyleExtractor()
        except Exception as e:
            st.error(f"初始化失败: {e}")
            st.stop()
    
    # 标签页
    tab1, tab2 = st.tabs(["📝 风格提取与仿写", "📊 风格分析"])
    
    with tab1:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.header("📄 参考笔记")
            
            # 参考内容输入
            reference_content = st.text_area(
                "输入参考笔记内容",
                placeholder="粘贴一篇小红书笔记作为风格参考...",
                height=300,
                help="输入要提取风格的参考笔记"
            )
            
            # 提取风格按钮
            if st.button("🔍 提取风格特征", use_container_width=True):
                if not reference_content:
                    st.warning("请输入参考笔记内容！")
                else:
                    with st.spinner("正在分析风格特征..."):
                        try:
                            style_features = st.session_state.style_extractor.extract(reference_content)
                            st.session_state.extracted_style = style_features
                            st.success("风格提取完成！")
                        except Exception as e:
                            st.error(f"提取失败: {str(e)}")
            
            # 显示风格特征
            if 'extracted_style' in st.session_state:
                st.markdown("### 提取的风格特征")
                style_desc = st.session_state.style_extractor.format_style_description(
                    st.session_state.extracted_style
                )
                st.text_area(
                    "风格描述",
                    value=style_desc,
                    height=200,
                    label_visibility="collapsed"
                )
        
        with col2:
            st.header("✨ 生成新内容")
            
            # 新主题输入
            new_topic = st.text_input(
                "新主题",
                placeholder="例如：夏季穿搭分享",
                help="输入要生成的新笔记主题"
            )
            
            # 生成按钮
            if st.button("🚀 生成仿写内容", type="primary", use_container_width=True):
                if not new_topic:
                    st.warning("请输入新主题！")
                elif 'extracted_style' not in st.session_state:
                    st.warning("请先提取参考笔记的风格特征！")
                else:
                    with st.spinner("正在生成仿写内容..."):
                        try:
                            result = st.session_state.style_mimic.mimic(
                                reference_content=reference_content,
                                new_topic=new_topic,
                                extract_style=False,
                                style_features=st.session_state.extracted_style
                            )
                            
                            st.session_state.mimic_result = result
                            st.success("生成完成！")
                            
                        except Exception as e:
                            st.error(f"生成失败: {str(e)}")
            
            # 显示生成结果
            if 'mimic_result' in st.session_state:
                result = st.session_state.mimic_result
                
                if result.get('title'):
                    st.subheader(f"📌 {result['title']}")
                
                if result.get('content'):
                    st.markdown("### 生成内容")
                    st.text_area(
                        "内容",
                        value=result['content'],
                        height=400,
                        label_visibility="collapsed"
                    )
                    
                    # 下载按钮
                    st.download_button(
                        label="📥 下载内容",
                        data=result['content'],
                        file_name=f"{result.get('title', '仿写笔记')}.txt",
                        mime="text/plain"
                    )
            else:
                st.info("👈 在左侧输入参考笔记并提取风格")
    
    with tab2:
        st.header("📊 风格特征分析")
        
        if 'extracted_style' in st.session_state:
            style_features = st.session_state.extracted_style
            
            # 统计信息
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("表情符号", style_features.get('emoji_count', 0))
                st.metric("表情密度", f"{style_features.get('emoji_density', 0):.1f}/100字")
            
            with col2:
                st.metric("段落数", style_features.get('paragraph_count', 0))
                st.metric("平均段落长度", f"{style_features.get('avg_paragraph_length', 0):.0f}字")
            
            with col3:
                st.metric("句子数", style_features.get('sentence_count', 0))
                st.metric("平均句子长度", f"{style_features.get('avg_sentence_length', 0):.0f}字")
            
            with col4:
                st.metric("感叹号", style_features.get('exclamation_usage', 0))
                st.metric("问号", style_features.get('question_usage', 0))
            
            st.markdown("---")
            
            # 风格特征详情
            st.subheader("风格特征详情")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 语言特征")
                st.markdown(f"**语言风格**：{style_features.get('language_style', '未知')}")
                st.markdown(f"**语气特点**：{style_features.get('tone', '未知')}")
                st.markdown(f"**句式特点**：{style_features.get('sentence_structure', '未知')}")
            
            with col2:
                st.markdown("### 内容特征")
                st.markdown(f"**分段风格**：{style_features.get('paragraph_style', '未知')}")
                st.markdown(f"**表情使用**：{style_features.get('emoji_usage', '未知')}")
                st.markdown(f"**互动引导**：{style_features.get('interaction_style', '未知')}")
            
            # 常用表情
            if style_features.get('unique_emojis'):
                st.markdown("### 常用表情符号")
                emoji_text = ' '.join(style_features['unique_emojis'][:20])
                st.markdown(f"**{emoji_text}**")
            
            # 整体描述
            if style_features.get('overall_description'):
                st.markdown("### 整体风格描述")
                st.text_area(
                    "描述",
                    value=style_features['overall_description'],
                    height=200,
                    label_visibility="collapsed"
                )
        else:
            st.info("👈 请先在「风格提取与仿写」标签页中提取风格特征")
    
    # 使用说明
    with st.expander("💡 使用说明"):
        st.markdown("""
        ### 使用步骤
        
        1. **输入参考笔记**：在左侧文本框中粘贴一篇小红书笔记作为风格参考
        
        2. **提取风格特征**：点击「提取风格特征」按钮，系统会自动分析笔记的风格特点
        
        3. **输入新主题**：在右侧输入要生成的新笔记主题
        
        4. **生成仿写内容**：点击「生成仿写内容」按钮，系统会基于提取的风格生成新内容
        
        ### 风格特征说明
        
        - **语言风格**：正式/轻松/活泼/幽默等
        - **语气特点**：亲切/专业/权威等
        - **表情使用**：表情符号的使用频率和类型
        - **分段风格**：段落长度和分段方式
        - **句式特点**：句子的结构和特点
        - **互动引导**：如何引导用户互动
        
        ### 注意事项
        
        - 参考笔记越长，风格特征提取越准确
        - 建议使用风格明显的笔记作为参考
        - 生成的内容会尽量模仿参考笔记的风格，但主题和内容完全不同
        """)


if __name__ == "__main__":
    main()

