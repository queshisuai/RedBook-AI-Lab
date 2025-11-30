"""
智能评分页面

对生成的内容进行 10 维度自动评分。
"""

import streamlit as st
from evaluator.scorer import ContentScorer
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
    st.title("📊 智能评分")
    st.markdown("10 维度自动评估生成内容的质量，提供改进建议。")
    
    # 初始化
    if 'scorer' not in st.session_state:
        try:
            st.session_state.scorer = ContentScorer()
        except Exception as e:
            st.error(f"初始化失败: {e}")
            st.stop()
    
    # 主内容区
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 输入内容")
        
        # 标题输入
        title = st.text_input(
            "笔记标题（可选）",
            placeholder="例如：春季护肤好物推荐！学生党必看",
            help="输入要评分的笔记标题"
        )
        
        # 内容输入
        content = st.text_area(
            "笔记内容",
            placeholder="粘贴要评分的笔记内容...",
            height=400,
            help="输入要评分的笔记内容"
        )
        
        # 评分按钮
        if st.button("🚀 开始评分", type="primary", use_container_width=True):
            if not content:
                st.warning("请输入笔记内容！")
            else:
                with st.spinner("正在评分，请稍候..."):
                    try:
                        result = st.session_state.scorer.score(
                            content=content,
                            title=title if title else ""
                        )
                        
                        st.session_state.score_result = result
                        st.success("评分完成！")
                        
                    except Exception as e:
                        st.error(f"评分失败: {str(e)}")
    
    with col2:
        st.header("📊 评分结果")
        
        if 'score_result' in st.session_state:
            result = st.session_state.score_result
            
            # 总分和平均分
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("总分", f"{result.get('total_score', 0)}/100")
            with col_b:
                st.metric("平均分", f"{result.get('average_score', 0)}/10")
            
            st.markdown("---")
            
            # 各维度得分
            st.subheader("各维度得分")
            
            scores = result.get('scores', {})
            dimensions = st.session_state.scorer.DIMENSIONS
            
            for dimension in dimensions:
                if dimension in scores:
                    score_info = scores[dimension]
                    score = score_info.get('score', 0)
                    reason = score_info.get('reason', '')
                    
                    # 进度条显示分数
                    st.markdown(f"**{dimension}**：{score}/10")
                    st.progress(score / 10)
                    
                    if reason:
                        st.caption(f"💡 {reason}")
                    
                    st.markdown("---")
            
            # 详细分析
            if result.get('detailed_analysis'):
                with st.expander("📋 详细分析"):
                    st.text_area(
                        "分析内容",
                        value=result['detailed_analysis'],
                        height=200,
                        label_visibility="collapsed"
                    )
            
            # 改进建议
            if result.get('suggestions'):
                st.subheader("💡 改进建议")
                for i, suggestion in enumerate(result['suggestions'], 1):
                    st.markdown(f"{i}. {suggestion}")
            
            # 下载报告
            if st.button("📥 下载评分报告", use_container_width=True):
                report = st.session_state.scorer.get_score_summary(result)
                st.download_button(
                    label="下载",
                    data=report,
                    file_name="评分报告.txt",
                    mime="text/plain"
                )
        else:
            st.info("👈 在左侧输入内容并点击评分按钮")
    
    # 评分维度说明
    with st.expander("📖 评分维度说明"):
        st.markdown("""
        ### 10 个评分维度
        
        1. **标题吸引力**（0-10分）
           - 评估标题是否吸引眼球
           - 是否使用疑问/感叹句式
           - 是否包含关键词和emoji
        
        2. **内容原创性**（0-10分）
           - 评估内容的原创程度
           - 是否有新意和独特观点
           - 是否避免抄袭和模板化
        
        3. **情感表达**（0-10分）
           - 评估情感表达是否到位
           - 是否引起读者共鸣
           - 情感是否真实自然
        
        4. **结构完整性**（0-10分）
           - 评估结构是否完整
           - 逻辑是否清晰
           - 是否有明确的开头、正文、结尾
        
        5. **关键词密度**（0-10分）
           - 评估关键词使用是否合理
           - 是否包含热门关键词
           - 关键词分布是否自然
        
        6. **互动引导**（0-10分）
           - 评估是否有效引导用户互动
           - 是否鼓励点赞、收藏、评论
           - 互动引导是否自然不刻意
        
        7. **视觉描述**（0-10分）
           - 评估视觉描述是否生动
           - 是否能让读者产生画面感
           - 描述是否具体详细
        
        8. **话题热度**（0-10分）
           - 评估话题是否具有热度
           - 是否符合当前趋势
           - 是否具有讨论价值
        
        9. **语言流畅度**（0-10分）
           - 评估语言是否流畅自然
           - 是否有语法错误
           - 表达是否清晰易懂
        
        10. **整体质量**（0-10分）
            - 综合评估整体质量
            - 是否达到小红书优质内容标准
            - 是否具有传播价值
        
        ### 评分标准
        
        - **9-10分**：优秀，接近完美
        - **7-8分**：良好，有改进空间
        - **5-6分**：中等，需要较大改进
        - **0-4分**：较差，需要大幅改进
        """)


if __name__ == "__main__":
    main()

