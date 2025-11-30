"""
内容生成页面

基于模板生成小红书风格笔记。
"""

import streamlit as st
from generator.note_generator import generate_full_note
from generator.templates import get_categorized_templates, get_all_template_names
from core.sidebar import render_sidebar
from core.i18n import init_language, get_text
from db.models import SessionLocal, Note
from auth import get_current_user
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
    # 检查用户登录
    try:
        from auth import get_current_user
        user = get_current_user()
        if not user:
            st.switch_page("pages/0_Login.py")
    except ImportError:
        pass  # 如果认证未启用，继续执行
    
    # 初始化语言
    init_language()
    lang = st.session_state.get('language', 'zh')
    
    # 标题和描述
    if lang == 'zh':
        st.title("✍️ 一键生成爆款小红书笔记")
    else:
        st.title("✍️ Generate Viral Xiaohongshu Notes")
    
    # 历史记录查看器
    with st.expander("📜 查看历史记录" if lang == 'zh' else "📜 View History", expanded=False):
        try:
            user = get_current_user()
            if user:
                # 清空所有历史记录按钮
                if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary"):
                    try:
                        db = SessionLocal()
                        try:
                            count = db.query(Note).filter(Note.user_id == user["id"]).delete()
                            db.commit()
                            if lang == 'zh':
                                st.success(f"已清空 {count} 条记录")
                            else:
                                st.success(f"Cleared {count} records")
                            st.rerun()
                        finally:
                            db.close()
                    except Exception as e:
                        if lang == 'zh':
                            st.error(f"清空失败: {str(e)}")
                        else:
                            st.error(f"Clear failed: {str(e)}")
                
                db = SessionLocal()
                try:
                    notes = db.query(Note).filter(
                        Note.user_id == user["id"]
                    ).order_by(Note.created_at.desc()).limit(200).all()
                    
                    if notes:
                        # 搜索框
                        search_key = "note_search"
                        search_term = st.text_input(
                            "🔍 " + ("搜索历史记录" if lang == 'zh' else "Search History"),
                            key=search_key,
                            placeholder=("输入关键词搜索..." if lang == 'zh' else "Enter keywords to search...")
                        )
                        
                        # 过滤记录
                        filtered_notes = notes
                        if search_term:
                            search_lower = search_term.lower()
                            filtered_notes = [
                                note for note in notes
                                if (search_lower in (note.title or "").lower() or
                                    search_lower in (note.product or "").lower() or
                                    search_lower in (note.content or "").lower())
                            ]
                        
                        if filtered_notes:
                            # 按日期分组
                            from collections import defaultdict
                            from datetime import datetime
                            notes_by_date = defaultdict(list)
                            for note in filtered_notes:
                                date_key = note.created_at.date() if note.created_at else datetime.now().date()
                                notes_by_date[date_key].append(note)
                            
                            st.caption(f"{len(filtered_notes)} / {len(notes)} " + ("条记录" if lang == 'zh' else "records"))
                            
                            # 显示历史记录
                            for date_key in sorted(notes_by_date.keys(), reverse=True):
                                date_str = date_key.strftime("%Y-%m-%d")
                                if lang == 'zh':
                                    st.markdown(f"### {date_str}")
                                else:
                                    st.markdown(f"### {date_str}")
                                
                                date_notes = notes_by_date[date_key]
                                for note in date_notes[:20]:  # 每天最多显示20条
                                    title = note.title or (note.product or "未命名笔记")
                                    time_str = note.created_at.strftime("%H:%M:%S") if note.created_at else ""
                                    content_preview = (note.content or "")[:100].replace("\n", " ")
                                    
                                    with st.container():
                                        col1, col2 = st.columns([3, 1])
                                        with col1:
                                            st.markdown(f"**{title}**")
                                            if note.product:
                                                st.caption(f"商品/主题: {note.product}")
                                            st.markdown(f"{content_preview}{'...' if len(note.content or '') > 100 else ''}")
                                        with col2:
                                            st.caption(time_str)
                                            # 查看详情按钮和删除按钮
                                            view_key = f"view_note_{note.id}"
                                            col_view, col_del = st.columns(2)
                                            with col_view:
                                                if st.button("查看" if lang == 'zh' else "View", key=f"btn_view_note_{note.id}", use_container_width=True):
                                                    st.session_state[view_key] = note
                                                    st.rerun()
                                            with col_del:
                                                if st.button("🗑️", key=f"btn_del_note_{note.id}", use_container_width=True, help="删除" if lang == 'zh' else "Delete"):
                                                    try:
                                                        db_del = SessionLocal()
                                                        try:
                                                            note_to_del = db_del.query(Note).filter(
                                                                Note.id == note.id,
                                                                Note.user_id == user["id"]
                                                            ).first()
                                                            if note_to_del:
                                                                db_del.delete(note_to_del)
                                                                db_del.commit()
                                                                if lang == 'zh':
                                                                    st.success("删除成功")
                                                                else:
                                                                    st.success("Deleted")
                                                                st.rerun()
                                                            else:
                                                                if lang == 'zh':
                                                                    st.error("删除失败")
                                                                else:
                                                                    st.error("Delete failed")
                                                        finally:
                                                            db_del.close()
                                                    except Exception as e:
                                                        if lang == 'zh':
                                                            st.error(f"删除失败: {str(e)}")
                                                        else:
                                                            st.error(f"Delete failed: {str(e)}")
                                        
                                        # 显示详情（只在点击查看后显示）
                                        if view_key in st.session_state and st.session_state[view_key] is not None:
                                            st.markdown("---")
                                            st.markdown("### " + ("完整内容" if lang == 'zh' else "Full Content"))
                                            st.markdown(note.content)
                                            if st.button("关闭" if lang == 'zh' else "Close", key=f"close_note_{note.id}"):
                                                st.session_state[view_key] = None
                                                st.rerun()
                                        
                                        st.markdown("---")
                        else:
                            if search_term:
                                if lang == 'zh':
                                    st.info(f"未找到包含 '{search_term}' 的记录")
                                else:
                                    st.info(f"No records found containing '{search_term}'")
                            else:
                                if lang == 'zh':
                                    st.info("暂无历史记录")
                                else:
                                    st.info("No history yet")
                    else:
                        if lang == 'zh':
                            st.info("暂无历史记录")
                        else:
                            st.info("No history yet")
                finally:
                    db.close()
        except Exception as e:
            pass
        try:
            user = get_current_user()
            if user:
                db = SessionLocal()
                try:
                    notes = db.query(Note).filter(
                        Note.user_id == user["id"]
                    ).order_by(Note.created_at.desc()).limit(100).all()
                    
                    if notes:
                        # 搜索框
                        search_key = "note_search"
                        search_term = st.text_input(
                            "🔍 " + ("搜索历史记录" if lang == 'zh' else "Search History"),
                            key=search_key,
                            placeholder=("输入关键词搜索..." if lang == 'zh' else "Enter keywords to search...")
                        )
                        
                        # 过滤记录
                        filtered_notes = notes
                        if search_term:
                            search_lower = search_term.lower()
                            filtered_notes = [
                                note for note in notes
                                if (search_lower in (note.title or "").lower() or
                                    search_lower in (note.product or "").lower() or
                                    search_lower in (note.content or "").lower())
                            ]
                        
                        if filtered_notes:
                            st.caption(f"{len(filtered_notes)} / {len(notes)} " + ("条记录" if lang == 'zh' else "records"))
                            
                            for note in filtered_notes:
                                with st.container():
                                    col1, col2 = st.columns([3, 1])
                                    with col1:
                                        title = note.title or (note.product or "未命名笔记")
                                        st.markdown(f"**{title}**")
                                        if note.product:
                                            st.caption(f"商品/主题: {note.product}")
                                        if note.content:
                                            preview = note.content[:150].replace("\n", " ")
                                            st.caption(preview + "..." if len(note.content) > 150 else preview)
                                    with col2:
                                        if note.created_at:
                                            st.caption(note.created_at.strftime("%Y-%m-%d\n%H:%M"))
                                        
                                        # 查看详情按钮
                                        if st.button("查看" if lang == 'zh' else "View", key=f"view_note_{note.id}"):
                                            st.session_state[f"view_note_{note.id}"] = note
                                            st.rerun()
                                    
                                    # 显示详情（只在点击查看后显示）
                                    view_key = f"view_note_{note.id}"
                                    if view_key in st.session_state and st.session_state[view_key] is not None:
                                        st.markdown("---")
                                        st.markdown("### " + ("完整内容" if lang == 'zh' else "Full Content"))
                                        st.markdown(note.content)
                                        if st.button("关闭" if lang == 'zh' else "Close", key=f"close_note_{note.id}"):
                                            st.session_state[view_key] = None
                                            st.rerun()
                                    
                                    st.markdown("---")
                        else:
                            if search_term:
                                if lang == 'zh':
                                    st.info(f"未找到包含 '{search_term}' 的记录")
                                else:
                                    st.info(f"No records found containing '{search_term}'")
                            else:
                                if lang == 'zh':
                                    st.info("暂无历史记录")
                                else:
                                    st.info("No history yet")
                    else:
                        if lang == 'zh':
                            st.info("暂无历史记录")
                        else:
                            st.info("No history yet")
                finally:
                    db.close()
        except Exception as e:
            pass
    
    config = load_config()
    default_model = config.get('default_model', 'llama3.1:8b')
    
    # 初始化模型选择（使用侧边栏的模型选择）
    if 'current_model' not in st.session_state:
        st.session_state.current_model = default_model
    
    # 侧边栏（使用共享组件）
    with st.sidebar:
        # 先渲染导航部分（不显示"关于"）
        render_sidebar(show_about=False)
        
        st.markdown("---")
        
        # 模型选择
        if lang == 'zh':
            st.header("⚙️ 模型设置")
            model_label = "选择模型"
        else:
            st.header("⚙️ Model Settings")
            model_label = "Select Model"
        
        # 模型选项列表（llama3.1:8b 放在第一位）
        model_options = ["llama3.1:8b", "deepseek-r1:7b", "qwen2.5:7b"]
        selectbox_key = "generate_model_selectbox"
        
        # 使用 key 来保存 selectbox 的选择状态
        # 初始化：如果 selectbox_key 已存在，优先使用它（保持用户选择）
        if selectbox_key in st.session_state:
            # 如果 selectbox 已经有值，使用它来同步 current_model
            if st.session_state[selectbox_key] in model_options:
                st.session_state.current_model = st.session_state[selectbox_key]
        else:
            # 如果 selectbox 还没有值，根据 current_model 设置
            if st.session_state.current_model in model_options:
                st.session_state[selectbox_key] = st.session_state.current_model
            else:
                st.session_state[selectbox_key] = model_options[0]  # 默认第一个
                st.session_state.current_model = model_options[0]
        
        # 获取当前选择的索引
        try:
            current_index = model_options.index(st.session_state[selectbox_key])
        except ValueError:
            # 如果 key 的值不在选项中，重置为默认值
            current_index = 0
            st.session_state[selectbox_key] = model_options[0]
            st.session_state.current_model = model_options[0]
        
        # 显示 selectbox，使用 key 保持状态
        selected_model = st.selectbox(
            model_label,
            options=model_options,
            index=current_index,
            key=selectbox_key
        )
        
        # 立即同步 selectbox 的选择到 current_model（如果改变了）
        if st.session_state.current_model != selected_model:
            st.session_state.current_model = selected_model
        
        if lang == 'zh':
            st.markdown(f"**当前模型**: `{st.session_state.current_model}`")
        else:
            st.markdown(f"**Current Model**: `{st.session_state.current_model}`")
        
        # 关于部分（放在最下面）
        st.markdown("---")
        st.markdown(f"### {get_text('about_title')}")
        st.markdown(f"""
        {get_text('about_desc')}
        
        **{get_text('compliance')}**
        """)
    
    # 主内容区
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if lang == 'zh':
            product = st.text_input(
                "输入商品/主题",
                placeholder="例：海澜之家羊毛大衣、芋泥波波奶茶、完美日记口红",
                key="product_input"
            )
        else:
            product = st.text_input(
                "Enter Product/Topic",
                placeholder="e.g., Hailan Home Wool Coat, Taro Bubble Milk Tea, Perfect Diary Lipstick",
                key="product_input"
            )
    
    with col2:
        if lang == 'zh':
            template_options = ["随机选一个"] + get_all_template_names()
            template_name = st.selectbox(
                "爆文模板类型",
                template_options,
                key="template_select"
            )
        else:
            template_options = ["Random Selection"] + get_all_template_names()
            template_name = st.selectbox(
                "Viral Template Type",
                template_options,
                key="template_select"
            )
    
    # 生成按钮和重新生成按钮
    col_btn1, col_btn2 = st.columns([3, 1])
    
    with col_btn1:
        if lang == 'zh':
            button_text = "🚀 立刻生成 1300–1700 字爆款笔记"
            error_text = "填商品呀宝贝～"
            spinner_text = "模型正在疯狂码字…15–50秒"
        else:
            button_text = "🚀 Generate 1300–1700 Word Viral Note Now"
            error_text = "Please enter a product first～"
            spinner_text = "Model is generating... 15–50 seconds"
        
        if st.button(button_text, type="primary", use_container_width=True, key="generate_note_button"):
            if not product.strip():
                st.error(error_text)
            else:
                with st.spinner(spinner_text):
                    try:
                        result = generate_full_note(
                            product=product,
                            template_name=template_name if template_name != "随机选一个" and template_name != "Random Selection" else "",
                            model=st.session_state.current_model
                        )
                        
                        # 保存结果到会话状态
                        st.session_state.last_generated = result
                        st.session_state.last_generated_product = product
                        st.session_state.last_generated_template = template_name
                        
                        # 保存到数据库
                        try:
                            user = get_current_user()
                            if user:
                                db = SessionLocal()
                                try:
                                    # 提取标题（从结果中解析）
                                    title = ""
                                    if "【标题】" in result:
                                        title = result.split("【标题】")[1].split("\n")[0].strip()
                                    elif "Title:" in result or "标题:" in result:
                                        for line in result.split("\n"):
                                            if "Title:" in line or "标题:" in line:
                                                title = line.split(":")[-1].strip()
                                                break
                                    
                                    note = Note(
                                        user_id=user["id"],
                                        title=title if title else f"{product} - 生成笔记",
                                        content=result,
                                        product=product
                                    )
                                    db.add(note)
                                    db.commit()
                                except Exception as db_error:
                                    db.rollback()
                                    # 数据库保存失败不影响使用，只记录错误
                                    print(f"保存笔记到数据库失败: {db_error}")
                                finally:
                                    db.close()
                        except Exception as e:
                            # 保存失败不影响使用
                            pass
                        
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"生成失败: {str(e)}" if lang == 'zh' else f"Generation failed: {str(e)}")
                        st.session_state.last_generated = None
    
    with col_btn2:
        # 如果有生成结果，显示重新生成按钮
        if 'last_generated' in st.session_state and st.session_state.last_generated:
            if lang == 'zh':
                reset_text = "🔄 重新生成"
            else:
                reset_text = "🔄 Regenerate"
            
            if st.button(reset_text, use_container_width=True, key="regenerate_button"):
                # 直接重新生成，使用相同的输入
                if product.strip():
                    with st.spinner(spinner_text):
                        try:
                            result = generate_full_note(
                                product=product,
                                template_name=template_name if template_name != "随机选一个" and template_name != "Random Selection" else "",
                                model=st.session_state.current_model
                            )
                            
                            # 保存结果到会话状态
                            st.session_state.last_generated = result
                            st.session_state.last_generated_product = product
                            st.session_state.last_generated_template = template_name
                            
                            # 保存到数据库
                            try:
                                user = get_current_user()
                                if user:
                                    db = SessionLocal()
                                    try:
                                        # 提取标题
                                        title = ""
                                        if "【标题】" in result:
                                            title = result.split("【标题】")[1].split("\n")[0].strip()
                                        elif "Title:" in result or "标题:" in result:
                                            for line in result.split("\n"):
                                                if "Title:" in line or "标题:" in line:
                                                    title = line.split(":")[-1].strip()
                                                    break
                                        
                                        note = Note(
                                            user_id=user["id"],
                                            title=title if title else f"{product} - 生成笔记",
                                            content=result,
                                            product=product
                                        )
                                        db.add(note)
                                        db.commit()
                                    except Exception as db_error:
                                        db.rollback()
                                        print(f"保存笔记到数据库失败: {db_error}")
                                    finally:
                                        db.close()
                            except Exception as e:
                                pass
                            
                            st.rerun()
                        except Exception as e:
                            st.error(f"生成失败: {str(e)}" if lang == 'zh' else f"Generation failed: {str(e)}")
                            st.session_state.last_generated = None
    
    # 显示生成结果
    if 'last_generated' in st.session_state and st.session_state.last_generated:
        result = st.session_state.last_generated
        
        # 结果顶部操作栏（使用容器高度一致）
        col_result1, col_result2, col_result3 = st.columns([2, 1, 1])
        with col_result1:
            # 使用容器包装，保持与按钮相同高度
            container = st.container()
            with container:
                if lang == 'zh':
                    st.markdown('<div style="height: 38px; display: flex; align-items: center; padding: 0;"><span style="color: #00cc00; font-weight: 500;">✓ 生成成功！</span></div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div style="height: 38px; display: flex; align-items: center; padding: 0;"><span style="color: #00cc00; font-weight: 500;">✓ Generation successful!</span></div>', unsafe_allow_html=True)
        
        with col_result2:
            if lang == 'zh':
                clear_text = "🗑️ 清空结果"
            else:
                clear_text = "🗑️ Clear Result"
            
            if st.button(clear_text, use_container_width=True, key="clear_result_button"):
                st.session_state.last_generated = None
                st.session_state.last_generated_product = None
                st.session_state.last_generated_template = None
                st.rerun()
        
        with col_result3:
            if lang == 'zh':
                new_topic_text = "✨ 新主题"
            else:
                new_topic_text = "✨ New Topic"
            
            if st.button(new_topic_text, use_container_width=True, key="new_topic_button"):
                # 清空所有内容，包括输入框、主题和模板类型
                st.session_state.last_generated = None
                st.session_state.last_generated_product = None
                st.session_state.last_generated_template = None
                # 清空输入框（通过清空 session_state 中的 key）
                if 'product_input' in st.session_state:
                    del st.session_state.product_input
                # 清空模板选择
                if 'template_select' in st.session_state:
                    del st.session_state.template_select
                st.rerun()
        
        st.markdown("---")
            
        # 检查是否是模型拒绝回答的情况
        refusal_keywords = [
            "不会回答", "不能回答", "无法回答", "拒绝", "不能提供", "无法提供",
            "不会提供", "不合适", "不适当", "违法", "不道德", "违规",
            "cannot", "unable to", "refuse", "decline", "inappropriate", "illegal"
        ]
        is_refusal = any(keyword in result for keyword in refusal_keywords)
        
        # 统一的标记提取函数
        def extract_content_from_line(line, markers):
            """
            从一行中提取内容，去掉各种标记
            markers: 标记列表，如 ["【最佳发布时间】", "**最佳发布时间**", "最佳发布时间："]
            """
            content = line.strip()
            
            # 先去掉markdown标题标记
            if content.startswith("###"):
                content = content[3:].strip()
            elif content.startswith("##"):
                content = content[2:].strip()
            elif content.startswith("#"):
                content = content[1:].strip()
            
            # 按优先级处理各种标记格式
            for marker in markers:
                if marker in content:
                    # 如果标记包含冒号，提取冒号后的内容
                    if "：" in marker or ":" in marker:
                        # 处理 **标记:** 格式
                        if "**" in marker:
                            if "：**" in marker:
                                parts = marker.split("：**")
                                if len(parts) == 2:
                                    if content.startswith(parts[0] + "：**"):
                                        content = content.replace(parts[0] + "：**", "", 1).replace("**", "", 1).strip()
                                        break
                            elif ":**" in marker:
                                parts = marker.split(":**")
                                if len(parts) == 2:
                                    if content.startswith(parts[0] + ":**"):
                                        content = content.replace(parts[0] + ":**", "", 1).replace("**", "", 1).strip()
                                        break
                        # 处理普通冒号格式
                        elif "：" in marker:
                            if content.startswith(marker):
                                content = content.replace(marker, "", 1).strip()
                                break
                        elif ":" in marker:
                            if content.startswith(marker):
                                content = content.replace(marker, "", 1).strip()
                                break
                    # 处理【】格式
                    elif "【" in marker and "】" in marker:
                        if marker in content:
                            content = content.split(marker, 1)[-1].strip()
                            break
                    # 处理**格式
                    elif "**" in marker:
                        content = content.replace(marker, "").strip()
                        break
                    # 其他格式，直接替换
                    else:
                        if content.startswith(marker):
                            content = content.replace(marker, "", 1).strip()
                            break
            
            # 最后清理所有剩余的**标记（但保留内容中的**）
            # 只去掉行首和行尾的**
            while content.startswith("**"):
                content = content[2:].strip()
            while content.endswith("**"):
                content = content[:-2].strip()
            
            return content
        
        # 解析输出（改进的解析逻辑）
        parts = {
            "标题": "",
            "正文": "",
            "话题": "",
            "封面图提示词": "",
            "发布时间": ""
        }
        
        if lang == 'en':
            parts = {
                "Title": "",
                "Body": "",
                "Topics": "",
                "Cover Image Prompt": "",
                "Best Posting Time": ""
            }
        
        # 如果是拒绝回答，直接将内容作为正文
        if is_refusal:
            parts["正文"] = result
        else:
            # 第一遍解析：精确匹配标记 + 关键词段落划分
            current = None
            lines = result.split("\n")
            
            # 定义关键词映射（用于段落划分）
            keyword_map = {
                "标题": "标题",
                "Title": "标题",
                "正文": "正文",
                "Body": "正文",
                "话题": "话题",
                "Topics": "话题",
                "话题标签": "话题",
                "封面图提示词": "封面图提示词",
                "封面图": "封面图提示词",
                "Cover Image": "封面图提示词",
                "最佳发布时间": "发布时间",
                "发布时间": "发布时间",
                "Best Posting Time": "发布时间",
                "Posting Time": "发布时间"
            }
            
            for i, line in enumerate(lines):
                original_line = line
                line_stripped = line.strip()
                
                if not line_stripped:
                    # 空行：如果当前有部分，保留空行
                    if current:
                        parts[current] += "\n"
                    continue
                
                if lang == 'zh':
                    # 检查各种可能的标题格式（包括markdown格式 ### 【标题】）
                    # 先去掉 markdown 标题标记（###, ##, #）
                    line_for_check = line_stripped
                    if line_stripped.startswith("###"):
                        line_for_check = line_stripped[3:].strip()
                    elif line_stripped.startswith("##"):
                        line_for_check = line_stripped[2:].strip()
                    elif line_stripped.startswith("#"):
                        line_for_check = line_stripped[1:].strip()
                    
                    # 标题检测和提取
                    title_markers = ["【标题】", "**标题:**", "**标题：**", "**标题**", "标题：", "标题:"]
                    is_title = any(marker in line_for_check or marker in line_stripped for marker in title_markers)
                    
                    # 正文检测和提取
                    body_markers = ["【正文】", "**正文:**", "**正文：**", "**正文**", "正文：", "正文:"]
                    is_body = any(marker in line_for_check or marker in line_stripped for marker in body_markers)
                    
                    # 话题检测和提取
                    topic_markers = ["【话题标签】", "【话题】", "**话题标签**", "**话题:**", "**话题：**", "**话题**", "话题：", "话题:"]
                    is_topic = any(marker in line_for_check or marker in line_stripped for marker in topic_markers)
                    
                    # 封面图提示词检测和提取
                    cover_markers = ["【封面图提示词】", "**封面图提示词:**", "**封面图提示词：**", "**封面图提示词**", "**封面图**", "封面图提示词：", "封面图提示词:"]
                    is_cover = (any(marker in line_for_check or marker in line_stripped for marker in cover_markers) or
                               ("封面图" in line_for_check and ("Midjourney" in line_stripped or "Flux" in line_stripped)))
                    
                    # 最佳发布时间检测和提取
                    time_markers = ["【最佳发布时间】", "【发布时间】", "**最佳发布时间:**", "**最佳发布时间：**", 
                                   "**最佳发布时间**", "**发布时间:**", "**发布时间：**", "**发布时间**",
                                   "最佳发布时间：", "最佳发布时间:", "发布时间：", "发布时间:"]
                    is_time = any(marker in line_for_check or marker in line_stripped for marker in time_markers)
                    
                    if is_title:
                        current = "标题"
                        content = extract_content_from_line(line_stripped, title_markers)
                        if content:
                            parts[current] += content + "\n"
                    elif is_body:
                        current = "正文"
                        content = extract_content_from_line(line_stripped, body_markers)
                        if content:
                            parts[current] += content + "\n"
                    elif is_topic:
                        current = "话题"
                        content = extract_content_from_line(line_stripped, topic_markers)
                        if content:
                            parts[current] += content + "\n"
                    elif is_cover:
                        current = "封面图提示词"
                        content = extract_content_from_line(line_stripped, cover_markers)
                        if content:
                            parts[current] += content + "\n"
                    elif is_time:
                        current = "发布时间"
                        content = extract_content_from_line(line_stripped, time_markers)
                        if content:
                            parts[current] += content + "\n"
                    elif current and line_stripped:
                        # 继续添加到当前部分
                        # 先检查是否遇到新的部分关键词（用于段落划分）
                        line_lower = line_stripped.lower()
                        found_new_section = False
                        for keyword, section_name in keyword_map.items():
                            if keyword.lower() in line_lower and section_name != current:
                                # 检查是否是明确的标记行（包含【】或**等格式标记）
                                if (line_stripped.startswith("【") or "**" in line_stripped or 
                                    line_stripped.startswith("###") or line_stripped.startswith("##") or line_stripped.startswith("#")):
                                    # 是新部分，停止当前部分
                                    current = None
                                    found_new_section = True
                                    break
                        
                        if not found_new_section:
                            # 如果遇到新的标记，检查是否是新的部分
                            if (line_stripped.startswith("【") or "**" in line_stripped or
                                line_stripped.startswith("###") or line_stripped.startswith("##") or line_stripped.startswith("#")):
                                # 检查是否是新的部分标记
                                if any(marker in line_stripped for marker in ["标题", "正文", "话题", "封面", "时间", "发布"]):
                                    # 是新部分，停止当前部分，让下一轮处理
                                    current = None
                                else:
                                    # 不是新部分标记，继续添加到当前部分
                                    parts[current] += line_stripped + "\n"
                            else:
                                parts[current] += line_stripped + "\n"
                    elif not current and line_stripped:
                        # 如果没有当前部分，检查是否包含关键词（用于段落划分）
                        line_lower = line_stripped.lower()
                        for keyword, section_name in keyword_map.items():
                            if keyword.lower() in line_lower:
                                # 检查是否是明确的标记行
                                if (line_stripped.startswith("【") or "**" in line_stripped or
                                    line_stripped.startswith("###") or line_stripped.startswith("##") or line_stripped.startswith("#") or
                                    line_stripped.startswith(keyword) or f"{keyword}：" in line_stripped or f"{keyword}:" in line_stripped):
                                    # 设置当前部分
                                    current = section_name
                                    # 提取内容（去掉标记）
                                    content = line_stripped
                                    # 去掉各种标记
                                    for marker in ["【", "】", "**", "###", "##", "#", "：", ":"]:
                                        content = content.replace(marker, "")
                                    content = content.replace(keyword, "", 1).strip()
                                    if content:
                                        parts[current] += content + "\n"
                                    break
                        
                        # 如果还是没有当前部分，可能是正文的开头
                        if not current:
                            if not parts.get("正文"):
                                parts["正文"] = line_stripped + "\n"
                                current = "正文"
                            else:
                                parts["正文"] += line_stripped + "\n"
                else:
                    # 英文模式下的解析
                    if "Title" in line_stripped or "标题" in line_stripped:
                        current = "Title" if "Title" in parts else "标题"
                    elif "Body" in line_stripped or "正文" in line_stripped:
                        current = "Body" if "Body" in parts else "正文"
                    elif "Topics" in line_stripped or "话题" in line_stripped:
                        current = "Topics" if "Topics" in parts else "话题"
                    elif current and line_stripped:
                        parts[current] += line_stripped + "\n"
        
        # 清理各部分内容
        for key in parts:
            if parts[key]:
                parts[key] = parts[key].strip()
        
        # 第二遍解析：如果某些部分为空，尝试更宽松的解析
        # 检查所有部分，不只是正文和话题
        missing_parts = []
        if not parts.get("正文"):
            missing_parts.append("正文")
        if not parts.get("话题"):
            missing_parts.append("话题")
        if not parts.get("封面图提示词"):
            missing_parts.append("封面图提示词")
        if not parts.get("发布时间"):
            missing_parts.append("发布时间")
        
        if missing_parts:
            current = None
            for i, line in enumerate(lines):
                line_stripped = line.strip()
                if not line_stripped:
                    # 空行：如果当前有部分，保留空行
                    if current and current in parts:
                        parts[current] += "\n"
                    continue
                
                # 查找包含关键词的行（更精确的匹配，包括markdown格式）
                # 先去掉 markdown 标题标记（###, ##, #）
                line_for_check = line_stripped
                if line_stripped.startswith("###"):
                    line_for_check = line_stripped[3:].strip()
                elif line_stripped.startswith("##"):
                    line_for_check = line_stripped[2:].strip()
                elif line_stripped.startswith("#"):
                    line_for_check = line_stripped[1:].strip()
                
                if line_for_check.startswith("【") or "**" in line_stripped:
                    # 检查是否是标题标记（包括markdown格式）
                    if (("标题" in line_for_check or "Title" in line_stripped) and not parts.get("标题") and 
                        ("**标题" in line_stripped or "【标题】" in line_for_check or line_for_check.startswith("标题"))):
                        current = "标题"
                        content = (line_for_check.replace("【标题】", "").replace("标题：", "").replace("标题:", "")
                                  .replace("**标题**", "").replace("**标题:**", "").replace("**标题：**", "")
                                  .replace("**标题", "").replace("**", "").strip())
                        if content:
                            parts[current] = content + "\n"
                    # 检查是否是正文标记（包括markdown格式）
                    elif (("正文" in line_for_check or "Body" in line_stripped) and "正文" in missing_parts and
                          ("**正文" in line_stripped or "【正文】" in line_for_check or line_for_check.startswith("正文"))):
                        current = "正文"
                        content = (line_for_check.replace("【正文】", "").replace("正文：", "").replace("正文:", "")
                                  .replace("**正文**", "").replace("**正文:**", "").replace("**正文：**", "")
                                  .replace("**正文", "").replace("**", "").strip())
                        if content:
                            parts[current] = content + "\n"
                    # 检查是否是话题标记（包括markdown格式）
                    elif (("话题" in line_for_check or "Topics" in line_stripped) and "话题" in missing_parts and
                          ("**话题" in line_stripped or "【话题】" in line_for_check or line_for_check.startswith("话题"))):
                        current = "话题"
                        content = (line_for_check.replace("【话题】", "").replace("【话题标签】", "")
                                  .replace("话题：", "").replace("话题:", "").replace("话题标签", "")
                                  .replace("**话题**", "").replace("**话题:**", "").replace("**话题：**", "")
                                  .replace("**话题标签**", "").replace("**", "").strip())
                        if content:
                            parts[current] = content + "\n"
                    # 检查是否是封面图提示词标记（包括markdown格式）
                    elif (("封面" in line_for_check or "提示词" in line_for_check or "Midjourney" in line_stripped or "Flux" in line_stripped) and 
                          "封面图提示词" in missing_parts and
                          ("**封面" in line_stripped or "【封面图" in line_for_check or "封面图" in line_for_check)):
                        current = "封面图提示词"
                        content = (line_for_check.replace("【封面图提示词】", "").replace("封面图提示词：", "").replace("封面图提示词:", "")
                                  .replace("**封面图提示词**", "").replace("**封面图提示词:**", "").replace("**封面图提示词：**", "")
                                  .replace("**封面图**", "").replace("**", "").strip())
                        if content:
                            parts[current] = content + "\n"
                    # 检查是否是发布时间标记（包括markdown格式）
                    elif (("时间" in line_for_check or "发布" in line_for_check) and "发布时间" in missing_parts and
                          ("**时间" in line_stripped or "**发布" in line_stripped or "【时间" in line_for_check or "【发布" in line_for_check)):
                        current = "发布时间"
                        content = (line_for_check.replace("【最佳发布时间】", "").replace("【发布时间】", "")
                                  .replace("最佳发布时间：", "").replace("最佳发布时间:", "")
                                  .replace("发布时间：", "").replace("发布时间:", "")
                                  .replace("**最佳发布时间**", "").replace("**发布时间**", "")
                                  .replace("**最佳发布时间:**", "").replace("**发布时间:**", "")
                                  .replace("**", "").strip())
                        if content:
                            parts[current] = content + "\n"
                    else:
                        # 如果遇到标记但不确定是什么，保持当前部分
                        if current and current in parts:
                            parts[current] += line_stripped + "\n"
                elif current and current in parts:
                    # 添加到当前部分
                    if not parts[current] or parts[current].strip() == "":
                        parts[current] = line_stripped
                    else:
                        parts[current] += "\n" + line_stripped
        
        # 最终清理
        for key in parts:
            if parts[key]:
                parts[key] = parts[key].strip()
        
        # 如果仍然解析失败，尝试智能分割
        if not (parts.get("正文") or parts.get("标题") or parts.get("Title") or parts.get("Body")):
            # 尝试按段落分割
            paragraphs = [p.strip() for p in result.split("\n\n") if p.strip()]
            if paragraphs:
                # 第一个段落可能是标题
                if len(paragraphs[0]) < 100:
                    parts["标题"] = paragraphs[0]
                # 其余段落作为正文
                if len(paragraphs) > 1:
                    parts["正文"] = "\n\n".join(paragraphs[1:])
        
        # 美观展示解析后的内容（使用滚动容器，自适应高度）
        if lang == 'zh':
            # 显示标题部分（如果有独立的标题部分）
            title_content = parts.get("标题", "").strip()
            if title_content:
                # 检查是否包含多个标题（通过换行、编号、或列表符号判断）
                title_lines = [line.strip() for line in title_content.split("\n") if line.strip()]
                has_multiple_titles = (
                    len(title_lines) > 1 or  # 多行
                    any(char in title_content for char in ["1.", "2.", "3.", "①", "②", "③", "一、", "二、", "三、", "（1）", "（2）", "（3）"]) or  # 有编号
                    (title_content.count("。") > 1 and len(title_content) > 50) or  # 多个句号且较长
                    (title_content.count("！") > 1 and len(title_content) > 50) or  # 多个感叹号且较长
                    (title_content.count("?") > 1 and len(title_content) > 50)  # 多个问号且较长
                )
                
                if has_multiple_titles:
                    st.markdown("### 📌 推荐标题（任选其一）")
                else:
                    st.markdown("### 📌 标题")
                
                # 标题用滚动容器显示
                title_html = title_content.replace("\n", "<br>")
                st.markdown(
                    f'<div style="max-height: 200px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                    f'<pre style="white-space: pre-wrap; word-wrap: break-word; margin: 0; font-family: inherit;">{title_html}</pre>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            
            st.markdown("### 📝 正文")
            body_content = parts.get("正文", "").strip()
            if body_content:
                # 正文用滚动容器显示，自适应高度
                body_html = body_content.replace("\n", "<br>")
                st.markdown(
                    f'<div style="max-height: 500px; overflow-y: auto; padding: 15px; background-color: #ffffff; border-radius: 5px; border: 1px solid #e0e0e0;">'
                    f'<div style="white-space: pre-wrap; word-wrap: break-word; line-height: 1.6;">{body_html}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                # 添加一个可复制的代码块版本
                with st.expander("📋 复制正文内容"):
                    st.code(body_content, language="markdown")
            else:
                st.info("正文内容为空")
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("#### 🏷️ 话题标签")
                topic_content = parts.get("话题", "").strip()
                if topic_content:
                    topic_html = topic_content.replace("\n", "<br>")
                    st.markdown(
                        f'<div style="max-height: 200px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                        f'<div style="white-space: pre-wrap; word-wrap: break-word;">{topic_html}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("暂无话题标签")
            with col_b:
                st.markdown("#### ⏰ 最佳发布时间")
                time_content = parts.get("发布时间", "").strip()
                if time_content:
                    st.markdown(
                        f'<div style="max-height: 200px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                        f'<div style="font-weight: bold;">{time_content}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("暂无发布时间")
            
            st.markdown("#### 🎨 封面图Midjourney/Flux提示词")
            cover_content = parts.get("封面图提示词", "").strip()
            if cover_content:
                cover_html = cover_content.replace("\n", "<br>")
                st.markdown(
                    f'<div style="max-height: 300px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                    f'<pre style="white-space: pre-wrap; word-wrap: break-word; margin: 0; font-family: monospace;">{cover_html}</pre>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info("暂无封面图提示词")
        else:
            # 英文模式
            if parts.get("Title"):
                st.markdown("### 📌 Recommended Titles (Choose One)")
                title_content = parts["Title"].strip().replace("\n", "<br>")
                st.markdown(
                    f'<div style="max-height: 200px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                    f'<pre style="white-space: pre-wrap; word-wrap: break-word; margin: 0; font-family: inherit;">{title_content}</pre>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            
            st.markdown("### 📝 Body")
            body_content = parts.get("Body", "").strip()
            if body_content:
                body_html = body_content.replace("\n", "<br>")
                st.markdown(
                    f'<div style="max-height: 500px; overflow-y: auto; padding: 15px; background-color: #ffffff; border-radius: 5px; border: 1px solid #e0e0e0;">'
                    f'<div style="white-space: pre-wrap; word-wrap: break-word; line-height: 1.6;">{body_html}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                with st.expander("📋 Copy Body Content"):
                    st.code(body_content, language="markdown")
            else:
                st.info("Body content is empty")
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("#### 🏷️ Topic Tags")
                topic_content = parts.get("Topics", "").strip()
                if topic_content:
                    topic_html = topic_content.replace("\n", "<br>")
                    st.markdown(
                        f'<div style="max-height: 200px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                        f'<div style="white-space: pre-wrap; word-wrap: break-word;">{topic_html}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("No topics")
            with col_b:
                st.markdown("#### ⏰ Best Posting Time")
                time_content = parts.get("Best Posting Time", "").strip()
                if time_content:
                    st.markdown(
                        f'<div style="max-height: 200px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                        f'<div style="font-weight: bold;">{time_content}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("No posting time")
            
            st.markdown("#### 🎨 Cover Image Midjourney/Flux Prompt")
            cover_content = parts.get("Cover Image Prompt", "").strip()
            if cover_content:
                cover_html = cover_content.replace("\n", "<br>")
                st.markdown(
                    f'<div style="max-height: 300px; overflow-y: auto; padding: 10px; background-color: #f0f2f6; border-radius: 5px; border: 1px solid #e0e0e0;">'
                    f'<pre style="white-space: pre-wrap; word-wrap: break-word; margin: 0; font-family: monospace;">{cover_html}</pre>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info("No cover image prompt")
    
        # 原始内容展开器（用于调试）
        with st.expander("🔍 查看原始输出" if lang == 'zh' else "🔍 View Raw Output"):
            st.code(result, language="text")
        
        # 下载按钮
        if lang == 'zh':
            download_label = "📥 下载完整笔记"
            file_name = f"小红书笔记_{st.session_state.last_generated_product}.txt"
        else:
            download_label = "📥 Download Full Note"
            file_name = f"Xiaohongshu_Note_{st.session_state.last_generated_product}.txt"
        
        full_content = result
        st.download_button(
            label=download_label,
            data=full_content,
            file_name=file_name,
            mime="text/plain",
            key="download_note_button"
        )
    else:
        if lang == 'zh':
            st.info("👈 在左侧输入商品/主题并选择模板，然后点击生成按钮")
        else:
            st.info("👈 Enter product/topic on the left, select a template, then click generate")


if __name__ == "__main__":
    main()
