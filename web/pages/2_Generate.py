"""
内容生成页面

基于模板生成小红书风格笔记。
"""

import streamlit as st
from generator.note_generator import NoteGenerator
from generator.templates import get_template_manager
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
    st.title("✍️ 内容生成")
    st.markdown("基于 50+ 种爆文模板，一键生成高质量的小红书风格笔记。")
    
    # 初始化
    if 'generator' not in st.session_state:
        try:
            st.session_state.generator = NoteGenerator()
            st.session_state.template_manager = get_template_manager()
        except Exception as e:
            st.error(f"初始化失败: {e}")
            st.stop()
    
    # 侧边栏：模板选择
    with st.sidebar:
        st.header("📋 模板选择")
        
        # 分类筛选
        categories = st.session_state.template_manager.categories
        selected_category = st.selectbox(
            "选择分类",
            ["全部"] + categories
        )
        
        # 获取模板列表
        if selected_category == "全部":
            templates = st.session_state.template_manager.get_all_templates()
        else:
            templates = st.session_state.template_manager.get_templates_by_category(selected_category)
        
        # 模板选择
        template_options = {f"{t['name']} ({t['category']})": t['id'] for t in templates}
        selected_template_name = st.selectbox(
            "选择模板",
            options=list(template_options.keys())
        )
        selected_template_id = template_options[selected_template_name]
        
        # 显示模板详情
        template_info = st.session_state.template_manager.get_template(selected_template_id)
        if template_info:
            st.markdown("### 模板详情")
            st.markdown(f"**名称**：{template_info.get('name', '未知')}")
            st.markdown(f"**分类**：{template_info.get('category', '通用')}")
            
            if template_info.get('structure'):
                st.markdown("**结构**：")
                for i, part in enumerate(template_info['structure'], 1):
                    st.markdown(f"{i}. {part}")
    
    # 主内容区
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📝 生成设置")
        
        # 主题输入
        topic = st.text_input(
            "笔记主题",
            placeholder="例如：春季护肤好物推荐",
            help="输入要生成的笔记主题"
        )
        
        # 额外要求
        additional_requirements = st.text_area(
            "额外要求（可选）",
            placeholder="例如：字数控制在800字左右，重点突出性价比",
            height=100
        )
        
        # 自定义模板
        use_custom_template = st.checkbox("使用自定义模板")
        custom_template = ""
        if use_custom_template:
            custom_template = st.text_area(
                "自定义模板描述",
                placeholder="描述你想要的笔记结构和风格...",
                height=150
            )
        
        # 生成按钮
        if st.button("🚀 生成笔记", type="primary", use_container_width=True):
            if not topic:
                st.warning("请输入笔记主题！")
            else:
                with st.spinner("正在生成，请稍候..."):
                    try:
                        result = st.session_state.generator.generate(
                            topic=topic,
                            template_id=selected_template_id if not use_custom_template else None,
                            custom_template=custom_template if use_custom_template else None,
                            additional_requirements=additional_requirements if additional_requirements else None
                        )
                        
                        # 保存结果到会话状态
                        st.session_state.last_generated = result
                        
                        st.success("生成完成！")
                        
                    except Exception as e:
                        st.error(f"生成失败: {str(e)}")
    
    with col2:
        st.header("📊 生成结果")
        
        if 'last_generated' in st.session_state:
            result = st.session_state.last_generated
            
            # 显示标题
            if result.get('title'):
                st.subheader(f"📌 {result['title']}")
            
            # 显示内容
            if result.get('content'):
                st.markdown("### 内容预览")
                st.text_area(
                    "生成内容",
                    value=result['content'],
                    height=400,
                    label_visibility="collapsed"
                )
                
                # 下载按钮
                st.download_button(
                    label="📥 下载内容",
                    data=result['content'],
                    file_name=f"{result.get('title', '笔记')}.txt",
                    mime="text/plain"
                )
            
            # 显示元数据
            with st.expander("📋 生成信息"):
                if result.get('template_used'):
                    st.markdown(f"**模板**：{result['template_used'].get('name', '未知')}")
                    st.markdown(f"**分类**：{result['template_used'].get('category', '通用')}")
                
                if result.get('metadata'):
                    meta = result['metadata']
                    st.markdown(f"**主题**：{meta.get('topic', '未知')}")
                    st.markdown(f"**模型**：{meta.get('model', '未知')}")
                    st.markdown(f"**温度**：{meta.get('temperature', 0.7)}")
        else:
            st.info("👈 在左侧设置参数并点击生成按钮")
    
    # 使用示例
    with st.expander("💡 使用示例"):
        st.markdown("""
        ### 示例 1：美妆测评
        - **主题**：春季护肤好物推荐
        - **模板**：产品测评型
        - **额外要求**：重点突出性价比，适合学生党
        
        ### 示例 2：穿搭分享
        - **主题**：春季OOTD分享
        - **模板**：OOTD分享型
        - **额外要求**：价格控制在500元以内
        
        ### 示例 3：美食探店
        - **主题**：周末探店：网红咖啡店
        - **模板**：探店打卡型
        - **额外要求**：包含环境、口味、价格三方面评价
        """)


if __name__ == "__main__":
    main()

