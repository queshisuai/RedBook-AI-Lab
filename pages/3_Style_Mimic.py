"""
风格仿写页面

从参考笔记中提取风格，生成相同风格的新内容。
"""

import streamlit as st
from style.extractor import extract_style_from_text
from style.mimic import generate_with_style
from generator.templates import get_all_template_names
from core.i18n import init_language, get_text
from core.sidebar import render_sidebar
from db.models import SessionLocal
from db.style_mimic_utils import save_style_mimic, get_user_style_mimics
# 直接导入删除和清空函数，如果导入失败则在本地定义
try:
    from db.style_mimic_utils import delete_style_mimic, clear_user_style_mimics
except ImportError:
    # 备用实现
    from db.models import SessionLocal, StyleMimic
    
    def delete_style_mimic(mimic_id: int, user_id: int) -> bool:
        db = SessionLocal()
        try:
            mimic = db.query(StyleMimic).filter(
                StyleMimic.id == mimic_id,
                StyleMimic.user_id == user_id
            ).first()
            if mimic:
                db.delete(mimic)
                db.commit()
                return True
            return False
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
    
    def clear_user_style_mimics(user_id: int) -> int:
        db = SessionLocal()
        try:
            count = db.query(StyleMimic).filter(
                StyleMimic.user_id == user_id
            ).delete()
            db.commit()
            return count
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
from auth import get_current_user
import yaml
from pathlib import Path
import os


def load_config():
    """加载配置"""
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except:
        return {}


def get_all_examples():
    """动态获取所有示例文件"""
    examples = {}
    examples_dir = Path("assets/examples")
    if examples_dir.exists():
        for file_path in examples_dir.glob("*.txt"):
            # 从文件名提取显示名称（去掉".txt"和"示例笔记"）
            file_name = file_path.stem  # 不包含扩展名
            display_name = file_name.replace("示例笔记", "").strip()
            if display_name:
                examples[display_name] = file_path.name
    return examples


def save_example(name, content):
    """保存示例文件"""
    examples_dir = Path("assets/examples")
    examples_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名：{name}示例笔记.txt
    file_name = f"{name}示例笔记.txt"
    file_path = examples_dir / file_name
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True, file_path
    except Exception as e:
        return False, str(e)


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
    
    # 添加自定义 JavaScript 来替换文件上传器的英文文本（中文界面）
    # 注意：不修改样式，只替换文本内容，保持与英文界面一致的样式
    if lang == 'zh':
        st.markdown("""
        <script>
        (function() {
            var replacements = {
                'Drag and drop file here': '拖放文件到此处或点击浏览',
                'Browse files': '浏览文件',
                'Limit 200MB per file': '单个文件最大 200MB',
                'TXT, MD': 'TXT、MD',
                'TXT': 'TXT',
                'MD': 'MD'
            };
            
            function replaceTextInNode(node) {
                if (node.nodeType === Node.TEXT_NODE) {
                    var text = node.textContent;
                    var newText = text;
                    for (var eng in replacements) {
                        if (text.includes(eng) && !text.includes(replacements[eng])) {
                            newText = newText.replace(new RegExp(eng.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'), replacements[eng]);
                        }
                    }
                    if (newText !== text) {
                        node.textContent = newText;
                    }
                }
            }
            
            function replaceEnglishText() {
                var uploader = document.querySelector('[data-testid="stFileUploader"]');
                if (uploader) {
                    // 方法1: 遍历所有文本节点并替换
                    var walker = document.createTreeWalker(
                        uploader,
                        NodeFilter.SHOW_TEXT,
                        null,
                        false
                    );
                    var node;
                    while (node = walker.nextNode()) {
                        replaceTextInNode(node);
                    }
                    
                    // 方法2: 替换所有元素内的文本（包括按钮）
                    var allElements = uploader.querySelectorAll('*');
                    allElements.forEach(function(el) {
                        // 跳过已经处理过的文本节点
                        if (el.nodeType === Node.TEXT_NODE) {
                            replaceTextInNode(el);
                        } else {
                            // 处理元素的文本内容
                            var children = el.childNodes;
                            for (var i = 0; i < children.length; i++) {
                                if (children[i].nodeType === Node.TEXT_NODE) {
                                    replaceTextInNode(children[i]);
                                }
                            }
                            
                            // 也检查元素的 textContent 和 innerText
                            if (el.textContent) {
                                var text = el.textContent;
                                var newText = text;
                                for (var eng in replacements) {
                                    if (text.includes(eng) && !text.includes(replacements[eng])) {
                                        newText = newText.replace(new RegExp(eng.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'), replacements[eng]);
                                    }
                                }
                                if (newText !== text) {
                                    el.textContent = newText;
                                }
                            }
                        }
                    });
                }
            }
            
            // 立即执行
            replaceEnglishText();
            
            // 延迟执行多次，确保在 Streamlit 完全渲染后也能生效
            setTimeout(replaceEnglishText, 100);
            setTimeout(replaceEnglishText, 300);
            setTimeout(replaceEnglishText, 500);
            setTimeout(replaceEnglishText, 1000);
            setTimeout(replaceEnglishText, 2000);
            
            // 监听 DOM 变化
            var observer = new MutationObserver(function(mutations) {
                var shouldReplace = false;
                mutations.forEach(function(mutation) {
                    if (mutation.type === 'childList' || mutation.type === 'characterData') {
                        shouldReplace = true;
                    }
                });
                if (shouldReplace) {
                    setTimeout(replaceEnglishText, 50);
                }
            });
            
            if (document.body) {
                observer.observe(document.body, {
                    childList: true,
                    subtree: true,
                    characterData: true
                });
            }
            
            // 监听 Streamlit 的 iframe 消息（如果文件上传器在 iframe 中）
            if (window.parent && window.parent !== window) {
                window.parent.addEventListener('message', function(event) {
                    setTimeout(replaceEnglishText, 100);
                });
            }
        })();
        </script>
        """, unsafe_allow_html=True)
    
    # 标题和描述
    if lang == 'zh':
        st.title("🎨 风格仿写神器")
        st.markdown("**上传任意博主的一篇笔记 → AI秒变她本人**")
    else:
        st.title("🎨 Style Mimicry Tool")
        st.markdown("**Upload any blogger's note → AI becomes her instantly**")
    
    # 历史记录查看器
    with st.expander("📜 查看历史记录" if lang == 'zh' else "📜 View History", expanded=False):
        try:
            user = get_current_user()
            if user:
                # 清空所有历史记录按钮
                if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary"):
                    try:
                        count = clear_user_style_mimics(user["id"])
                        if lang == 'zh':
                            st.success(f"已清空 {count} 条记录")
                        else:
                            st.success(f"Cleared {count} records")
                        st.rerun()
                    except Exception as e:
                        if lang == 'zh':
                            st.error(f"清空失败: {str(e)}")
                        else:
                            st.error(f"Clear failed: {str(e)}")
                
                mimics = get_user_style_mimics(user["id"], limit=200)
                
                if mimics:
                    # 搜索框
                    search_key = "mimic_search"
                    search_term = st.text_input(
                        "🔍 " + ("搜索历史记录" if lang == 'zh' else "Search History"),
                        key=search_key,
                        placeholder=("输入关键词搜索..." if lang == 'zh' else "Enter keywords to search...")
                    )
                    
                    # 过滤记录
                    filtered_mimics = mimics
                    if search_term:
                        search_lower = search_term.lower()
                        filtered_mimics = [
                            mimic for mimic in mimics
                            if (search_lower in (mimic.product or "").lower() or
                                search_lower in (mimic.template or "").lower() or
                                search_lower in (mimic.generated_content or "").lower() or
                                search_lower in (mimic.reference_note or "").lower())
                        ]
                    
                    if filtered_mimics:
                        # 按日期分组
                        from collections import defaultdict
                        from datetime import datetime
                        mimics_by_date = defaultdict(list)
                        for mimic in filtered_mimics:
                            date_key = mimic.created_at.date() if mimic.created_at else datetime.now().date()
                            mimics_by_date[date_key].append(mimic)
                        
                        st.caption(f"{len(filtered_mimics)} / {len(mimics)} " + ("条记录" if lang == 'zh' else "records"))
            
                        # 先选择日期（使用日历组件），再查看该日期下的记录
                        all_dates = sorted(mimics_by_date.keys())
                        min_date, max_date = all_dates[0], all_dates[-1]
                        
                        if lang == 'zh':
                            date_label = "选择日期查看历史"
                            view_btn_label = "📅 查看该日期记录"
                            no_date_msg = "请选择日期并点击上方按钮查看该日期的历史记录"
                            empty_msg = "该日期暂无历史记录"
                        else:
                            date_label = "Select Date"
                            view_btn_label = "📅 View Records on Selected Date"
                            no_date_msg = "Please select a date and click the button above to view history"
                            empty_msg = "No records on this date"
                        
                        selected_date = st.date_input(
                            date_label,
                            value=max_date,
                            min_value=min_date,
                            max_value=max_date,
                            key="mimic_history_date_input"
                        )
                        
                        confirm_key = "mimic_history_confirmed_date"
                        if st.button(view_btn_label, key="mimic_history_view_btn"):
                            st.session_state[confirm_key] = selected_date
                        
                        confirmed_date = st.session_state.get(confirm_key)
                        if not confirmed_date:
                            st.info(no_date_msg)
                        else:
                            date_mimics = mimics_by_date.get(confirmed_date, [])
                            date_str = confirmed_date.strftime("%Y-%m-%d")
                            
                            if not date_mimics:
                                st.info(empty_msg)
                            else:
                                st.markdown(f"### {date_str}")
                                
                                for mimic in date_mimics[:20]:  # 仅显示选中日期（每天最多20条）
                                    title = mimic.product or "未命名风格仿写"
                                    time_str = mimic.created_at.strftime("%H:%M:%S") if mimic.created_at else ""
                                    content_preview = (mimic.generated_content or "")[:100].replace("\n", " ")
                                    
                                    with st.container():
                                        col1, col2 = st.columns([3, 1])
                                        with col1:
                                            st.markdown(f"**{title}**")
                                            if mimic.template:
                                                st.caption(f"模板: {mimic.template}")
                                            st.markdown(f"{content_preview}{'...' if len(mimic.generated_content or '') > 100 else ''}")
                                        with col2:
                                            st.caption(time_str)
                                            # 查看详情按钮和删除按钮
                                            view_key = f"view_mimic_{mimic.id}"
                                            col_view, col_del = st.columns(2)
                                            with col_view:
                                                if st.button("查看" if lang == 'zh' else "View", key=f"btn_view_mimic_{mimic.id}", use_container_width=True):
                                                    st.session_state[view_key] = mimic
                                                    st.rerun()
                                            with col_del:
                                                if st.button("🗑️", key=f"btn_del_mimic_{mimic.id}", use_container_width=True, help="删除" if lang == 'zh' else "Delete"):
                                                    try:
                                                        if delete_style_mimic(mimic.id, user["id"]):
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
                                                    except Exception as e:
                                                        if lang == 'zh':
                                                            st.error(f"删除失败: {str(e)}")
                                                        else:
                                                            st.error(f"Delete failed: {str(e)}")
                                        
                                        # 显示详情（只在点击查看后显示）
                                        if view_key in st.session_state and st.session_state[view_key] is not None:
                                            st.markdown("---")
                                            st.markdown("### " + ("完整内容" if lang == 'zh' else "Full Content"))
                                            st.markdown("#### " + ("参考笔记" if lang == 'zh' else "Reference Note"))
                                            st.markdown(mimic.reference_note)
                                            st.markdown("#### " + ("生成内容" if lang == 'zh' else "Generated Content"))
                                            st.markdown(mimic.generated_content)
                                            if st.button("关闭" if lang == 'zh' else "Close", key=f"close_mimic_{mimic.id}"):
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
        selectbox_key = "mimic_model_selectbox"
        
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
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if lang == 'zh':
            uploaded_file = st.file_uploader(
                "上传博主笔记（txt / md / 直接粘贴都行）", 
                type=["txt", "md"],
                help="支持上传 TXT 或 MD 格式的文件，单个文件最大 200MB"
            )
            raw_text = st.text_area("或者直接在这里粘贴她的笔记正文", height=300)
        else:
            uploaded_file = st.file_uploader(
                "Upload blogger's note (txt / md / paste directly)", 
                type=["txt", "md"],
                help="Supports TXT or MD format files, max 200MB per file"
            )
            raw_text = st.text_area("Or paste her note content directly here", height=300)
    
    with col2:
        # 动态加载所有示例文件
        examples = get_all_examples()
        
        if lang == 'zh':
            st.markdown("**经典博主示例（点一下直接加载）**")
            choice = st.radio("快速加载示例", ["自定义"] + list(examples.keys()), key="example_choice")
        else:
            st.markdown("**Classic Blogger Examples (click to load)**")
            choice = st.radio("Quick Load Example", ["Custom"] + list(examples.keys()), key="example_choice")
    
    text_to_analyze = ""
    
    # 如果选择自定义，清空之前加载的示例文本
    if choice == "自定义" or choice == "Custom":
        if 'pasted_text' in st.session_state:
            del st.session_state.pasted_text
    
    if choice != "自定义" and choice != "Custom":
        if lang == 'zh':
            if st.button("加载示例笔记", key="load_example_btn"):
                try:
                    with open(f"assets/examples/{examples[choice]}", encoding="utf-8") as f:
                        text_to_analyze = f.read()
                    st.session_state.pasted_text = text_to_analyze
                    st.success("示例笔记加载成功！")
                    st.rerun()
                except FileNotFoundError:
                    st.warning(f"示例文件不存在: assets/examples/{examples[choice]}")
                except Exception as e:
                    st.error(f"加载失败: {str(e)}")
        else:
            if st.button("Load Example Note", key="load_example_btn"):
                try:
                    with open(f"assets/examples/{examples[choice]}", encoding="utf-8") as f:
                        text_to_analyze = f.read()
                    st.session_state.pasted_text = text_to_analyze
                    st.success("Example note loaded successfully!")
                    st.rerun()
                except FileNotFoundError:
                    st.warning(f"Example file not found: assets/examples/{examples[choice]}")
                except Exception as e:
                    st.error(f"Load failed: {str(e)}")
    
    # 处理上传文件：读取内容并保存到 session_state（避免重复读取）
    if uploaded_file:
        # 如果文件内容还没有读取过，或者文件对象已改变，则重新读取
        file_key = f"uploaded_file_content_{uploaded_file.name}_{uploaded_file.size}"
        if file_key not in st.session_state:
            try:
                st.session_state[file_key] = str(uploaded_file.read(), "utf-8")
            except:
                st.session_state[file_key] = uploaded_file.read().decode("utf-8", errors="ignore")
        text_to_analyze = st.session_state[file_key]
    elif raw_text:
        text_to_analyze = raw_text
    elif 'pasted_text' in st.session_state:
        text_to_analyze = st.session_state.pasted_text
    else:
        text_to_analyze = ""
    
    # 保存为示例功能（仅在粘贴文本或上传文件时显示）
    if text_to_analyze and text_to_analyze.strip():
        st.markdown("---")
        if lang == 'zh':
            st.markdown("### 💾 保存为示例")
            save_name = st.text_input("输入示例名称（如：博主名）", placeholder="例：小美、时尚博主A", key="save_example_name")
            if st.button("💾 保存为示例，下次快速使用", key="save_example_btn"):
                if not save_name or not save_name.strip():
                    st.warning("请输入示例名称！")
                else:
                    if not text_to_analyze or not text_to_analyze.strip():
                        st.warning("没有可保存的内容！")
                    else:
                        success, result = save_example(save_name.strip(), text_to_analyze)
                        if success:
                            st.success(f"✅ 已保存为示例：{save_name.strip()}示例笔记.txt\n下次可以在示例列表中选择使用！")
                            st.rerun()
                        else:
                            st.error(f"保存失败：{result}")
        else:
            st.markdown("### 💾 Save as Example")
            save_name = st.text_input("Enter example name (e.g., blogger name)", placeholder="e.g., Beauty Blogger A", key="save_example_name")
            if st.button("💾 Save as Example for Quick Use", key="save_example_btn"):
                if not save_name or not save_name.strip():
                    st.warning("Please enter example name!")
                else:
                    if not text_to_analyze or not text_to_analyze.strip():
                        st.warning("No content to save!")
                    else:
                        success, result = save_example(save_name.strip(), text_to_analyze)
                        if success:
                            st.success(f"✅ Saved as example: {save_name.strip()}示例笔记.txt\nYou can select it from the example list next time!")
                            st.rerun()
                        else:
                            st.error(f"Save failed: {result}")
    
    # 只有在有文本内容时才显示预览
    if text_to_analyze:
        if lang == 'zh':
            st.markdown("### 博主原文预览")
            st.text_area("原文", text_to_analyze, height=200, disabled=True, key="preview_text")
        else:
            st.markdown("### Blogger's Original Text Preview")
            st.text_area("Original", text_to_analyze, height=200, disabled=True, key="preview_text")
        
        if lang == 'zh':
            if st.button("一键提取她的写作风格", type="primary"):
                with st.spinner("正在深度分析她的语气、表情、分段习惯…"):
                    try:
                        style = extract_style_from_text(text_to_analyze, st.session_state.current_model)
                        st.session_state.current_style = style
                        st.session_state.text_to_analyze = text_to_analyze  # 保存参考笔记以便后续保存到数据库
                        st.success("风格提取完成！")
                        st.code(style)
                    except Exception as e:
                        st.error(f"提取失败: {str(e)}")
        else:
            if st.button("Extract Her Writing Style", type="primary"):
                with st.spinner("Deeply analyzing her tone, emojis, paragraph habits..."):
                    try:
                        style = extract_style_from_text(text_to_analyze, st.session_state.current_model)
                        st.session_state.current_style = style
                        st.session_state.text_to_analyze = text_to_analyze  # 保存参考笔记以便后续保存到数据库
                        st.success("Style extraction completed!")
                        st.code(style)
                    except Exception as e:
                        st.error(f"Extraction failed: {str(e)}")
    
    # 生成区
    if "current_style" in st.session_state:
        st.markdown("---")
        if lang == 'zh':
            st.markdown("### 用她的风格生成新笔记")
            product2 = st.text_input("想让她帮你种草什么？", placeholder="例：Dyson卷发棒、重庆火锅、奶茶色毛衣")
            template_options = ["随机选一个"] + get_all_template_names()
            template_name = st.selectbox("模板类型", template_options, key="temp2")
            
            col_gen1, col_gen2 = st.columns([1, 1])
            with col_gen1:
                if st.button("用她的风格立刻生成！", type="primary", use_container_width=True, key="generate_btn"):
                    if product2:
                        with st.spinner(f"正在用她的风格疯狂码字…"):
                            try:
                                result = generate_with_style(product2, template_name, st.session_state.current_style, st.session_state.current_model)
                                st.session_state.mimic_result = result
                                st.session_state.mimic_product = product2
                                st.session_state.mimic_template = template_name
                                
                                # 保存到数据库
                                try:
                                    user = get_current_user()
                                    if user and 'text_to_analyze' in st.session_state and st.session_state.text_to_analyze:
                                        save_style_mimic(
                                            user_id=user["id"],
                                            reference_note=st.session_state.text_to_analyze,
                                            style_features=st.session_state.current_style,
                                            generated_content=result,
                                            product=product2,
                                            template=template_name,
                                            model=st.session_state.current_model
                                        )
                                except Exception as e:
                                    # 保存失败不影响使用
                                    pass
                                
                                st.success("生成完成！完全是她本人写的！")
                                st.rerun()
                            except Exception as e:
                                st.error(f"生成失败: {str(e)}")
                    else:
                        st.warning("先填要种草的商品哦～")
            
            # 显示生成结果
            if 'mimic_result' in st.session_state and st.session_state.mimic_result:
                st.markdown("---")
                st.markdown("### 生成结果")
                st.markdown(st.session_state.mimic_result)
                
                # 操作按钮
                col_btn1, col_btn2 = st.columns([1, 1])
                with col_btn1:
                    if st.button("🔄 重新生成", use_container_width=True, key="regenerate_btn"):
                        # 使用相同的输入重新生成
                        if st.session_state.mimic_product:
                            with st.spinner(f"正在用她的风格重新生成…"):
                                try:
                                    result = generate_with_style(
                                        st.session_state.mimic_product, 
                                        st.session_state.mimic_template, 
                                        st.session_state.current_style, 
                                        st.session_state.current_model
                                    )
                                    st.session_state.mimic_result = result
                                    
                                    # 保存到数据库
                                    try:
                                        user = get_current_user()
                                        if user and 'text_to_analyze' in st.session_state and st.session_state.text_to_analyze:
                                            save_style_mimic(
                                                user_id=user["id"],
                                                reference_note=st.session_state.text_to_analyze,
                                                style_features=st.session_state.current_style,
                                                generated_content=result,
                                                product=st.session_state.mimic_product,
                                                template=st.session_state.mimic_template,
                                                model=st.session_state.current_model
                                            )
                                    except Exception as e:
                                        pass
                                    
                                    st.success("重新生成完成！")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"重新生成失败: {str(e)}")
                
                with col_btn2:
                    # 下载按钮
                    st.download_button(
                        label="📥 下载生成内容",
                        data=st.session_state.mimic_result,
                        file_name=f"风格仿写_{st.session_state.mimic_product}.txt",
                        mime="text/plain",
                        use_container_width=True,
                        key="download_btn"
                    )
        else:
            st.markdown("### Generate New Note with Her Style")
            product2 = st.text_input("What do you want her to recommend?", placeholder="e.g., Dyson hair curler, Chongqing hotpot, milk tea colored sweater")
            template_options = ["Random Selection"] + get_all_template_names()
            template_name = st.selectbox("Template Type", template_options, key="temp2")
            
            col_gen1, col_gen2 = st.columns([1, 1])
            with col_gen1:
                if st.button("Generate with Her Style Now!", type="primary", use_container_width=True, key="generate_btn"):
                    if product2:
                        with st.spinner(f"Writing with her style..."):
                            try:
                                result = generate_with_style(product2, template_name, st.session_state.current_style, st.session_state.current_model)
                                st.session_state.mimic_result = result
                                st.session_state.mimic_product = product2
                                st.session_state.mimic_template = template_name
                                
                                # 保存到数据库
                                try:
                                    user = get_current_user()
                                    if user and 'text_to_analyze' in st.session_state and st.session_state.text_to_analyze:
                                        save_style_mimic(
                                            user_id=user["id"],
                                            reference_note=st.session_state.text_to_analyze,
                                            style_features=st.session_state.current_style,
                                            generated_content=result,
                                            product=product2,
                                            template=template_name,
                                            model=st.session_state.current_model
                                        )
                                except Exception as e:
                                    pass
                                
                                st.success("Generation completed! It's exactly like she wrote it!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Generation failed: {str(e)}")
                    else:
                        st.warning("Please fill in the product to recommend first~")
            
            # 显示生成结果
            if 'mimic_result' in st.session_state and st.session_state.mimic_result:
                st.markdown("---")
                st.markdown("### Generated Result")
                st.markdown(st.session_state.mimic_result)
                
                # 操作按钮
                col_btn1, col_btn2 = st.columns([1, 1])
                with col_btn1:
                    if st.button("🔄 Regenerate", use_container_width=True, key="regenerate_btn"):
                        # 使用相同的输入重新生成
                        if st.session_state.mimic_product:
                            with st.spinner(f"Regenerating with her style..."):
                                try:
                                    result = generate_with_style(
                                        st.session_state.mimic_product, 
                                        st.session_state.mimic_template, 
                                        st.session_state.current_style, 
                                        st.session_state.current_model
                                    )
                                    st.session_state.mimic_result = result
                                    
                                    # 保存到数据库
                                    try:
                                        user = get_current_user()
                                        if user and 'text_to_analyze' in st.session_state and st.session_state.text_to_analyze:
                                            save_style_mimic(
                                                user_id=user["id"],
                                                reference_note=st.session_state.text_to_analyze,
                                                style_features=st.session_state.current_style,
                                                generated_content=result,
                                                product=st.session_state.mimic_product,
                                                template=st.session_state.mimic_template,
                                                model=st.session_state.current_model
                                            )
                                    except Exception as e:
                                        pass
                                    
                                    st.success("Regeneration completed!")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Regeneration failed: {str(e)}")
                
                with col_btn2:
                    # 下载按钮
                    st.download_button(
                        label="📥 Download Generated Content",
                        data=st.session_state.mimic_result,
                        file_name=f"Style_Mimicry_{st.session_state.mimic_product}.txt",
                        mime="text/plain",
                        use_container_width=True,
                        key="download_btn"
                    )


if __name__ == "__main__":
    main()
