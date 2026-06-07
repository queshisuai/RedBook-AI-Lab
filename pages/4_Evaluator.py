"""
AI爆款评分器 + 现场AB测试页面（完全自由版）

支持自由选择模板和风格，生成两个版本的笔记，进行自动评分和人工投票对比。
"""

import streamlit as st
from evaluator.scorer import auto_score_note
from generator.note_generator import generate_full_note
from style.extractor import extract_style_from_text
from style.mimic import generate_with_style
from generator.templates import get_all_template_names
from pathlib import Path
from core.i18n import init_language, get_text
from core.sidebar import render_sidebar
from db.evaluation_utils import save_evaluation, get_user_evaluations
# 直接导入删除和清空函数，如果导入失败则在本地定义
try:
    from db.evaluation_utils import delete_evaluation, clear_user_evaluations
except ImportError:
    # 备用实现
    from db.models import SessionLocal, Evaluation
    
    def delete_evaluation(eval_id: int, user_id: int) -> bool:
        db = SessionLocal()
        try:
            evaluation = db.query(Evaluation).filter(
                Evaluation.id == eval_id,
                Evaluation.user_id == user_id
            ).first()
            if evaluation:
                db.delete(evaluation)
                db.commit()
                return True
            return False
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
    
    def clear_user_evaluations(user_id: int) -> int:
        db = SessionLocal()
        try:
            count = db.query(Evaluation).filter(
                Evaluation.user_id == user_id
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
import pandas as pd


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


def render_score_card(score_data: dict, lang: str = 'zh'):
    """
    渲染美观的评分卡片
    
    Args:
        score_data: 评分数据字典
        lang: 语言代码 ('zh' 或 'en')
    """
    # 维度名称映射（中英文）
    dimension_names = {
        'zh': {
            '1_标题吸引力': '标题吸引力',
            '2_开头吸睛度': '开头吸睛度',
            '3_情绪价值': '情绪价值',
            '4_种草力度': '种草力度',
            '5_细节真实感': '细节真实感',
            '6_表情与语气温度': '表情与语气温度',
            '7_段落节奏': '段落节奏',
            '8_互动引导': '互动引导',
            '9_话题契合度': '话题契合度',
            '10_封面提示词质量': '封面提示词质量'
        },
        'en': {
            '1_标题吸引力': 'Title Appeal',
            '2_开头吸睛度': 'Opening Hook',
            '3_情绪价值': 'Emotional Value',
            '4_种草力度': 'Recommendation Power',
            '5_细节真实感': 'Detail Authenticity',
            '6_表情与语气温度': 'Tone & Expression',
            '7_段落节奏': 'Paragraph Rhythm',
            '8_互动引导': 'Interaction Guide',
            '9_话题契合度': 'Topic Relevance',
            '10_封面提示词质量': 'Cover Prompt Quality'
        }
    }
    
    # 获取总分和点评
    total_score = score_data.get("总分", 0)
    comment = score_data.get("点评", "")
    
    # 显示总分（大卡片）
    if isinstance(total_score, (int, float)):
        # 根据分数设置颜色
        if total_score >= 80:
            color = "#4CAF50"  # 绿色
            emoji = "🌟"
        elif total_score >= 60:
            color = "#FF9800"  # 橙色
            emoji = "✨"
        else:
            color = "#F44336"  # 红色
            emoji = "💡"
        
        if lang == 'zh':
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {color}15 0%, {color}05 100%); 
                        border: 2px solid {color}; 
                        border-radius: 12px; 
                        padding: 20px; 
                        margin: 15px 0;
                        text-align: center;">
                <h2 style="margin: 0; color: {color}; font-size: 32px;">
                    {emoji} {total_score} 分
                </h2>
                <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">总分 / 100</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {color}15 0%, {color}05 100%); 
                        border: 2px solid {color}; 
                        border-radius: 12px; 
                        padding: 20px; 
                        margin: 15px 0;
                        text-align: center;">
                <h2 style="margin: 0; color: {color}; font-size: 32px;">
                    {emoji} {total_score} Points
                </h2>
                <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">Total Score / 100</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        if lang == 'zh':
            st.info(f"总分: {total_score}")
        else:
            st.info(f"Total Score: {total_score}")
    
    # 显示各维度评分（网格布局）
    dimensions = dimension_names.get(lang, dimension_names['zh'])
    
    # 创建两列布局显示维度
    col_dim1, col_dim2 = st.columns(2)
    
    dim_items = []
    for key, display_name in dimensions.items():
        score = score_data.get(key, 0)
        if isinstance(score, (int, float)):
            dim_items.append((display_name, score, key))
    
    # 将维度分成两列（确保每列5个，对齐）
    mid = len(dim_items) // 2
    left_items = dim_items[:mid]
    right_items = dim_items[mid:]
    
    # 确保两列数量一致，如果奇数个，右边多一个
    if len(left_items) < len(right_items):
        # 如果右边多，从右边移一个到左边
        if right_items:
            left_items.append(right_items.pop(0))
    
    with col_dim1:
        for display_name, score, key in left_items:
            # 根据分数设置颜色
            if score >= 8:
                bar_color = "#4CAF50"
            elif score >= 6:
                bar_color = "#FF9800"
            else:
                bar_color = "#F44336"
            
            percentage = (score / 10) * 100
            
            st.markdown(f"""
            <div style="background: #f8f9fa; 
                        border-radius: 8px; 
                        padding: 12px; 
                        margin: 8px 0;
                        min-height: 60px;
                        border-left: 4px solid {bar_color};">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <span style="font-weight: 600; color: #333; font-size: 14px;">{display_name}</span>
                    <span style="font-weight: bold; color: {bar_color}; font-size: 16px;">{score}/10</span>
                </div>
                <div style="background: #e0e0e0; border-radius: 4px; height: 8px; overflow: hidden;">
                    <div style="background: {bar_color}; height: 100%; width: {percentage}%; transition: width 0.3s;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with col_dim2:
        for display_name, score, key in right_items:
            # 根据分数设置颜色
            if score >= 8:
                bar_color = "#4CAF50"
            elif score >= 6:
                bar_color = "#FF9800"
            else:
                bar_color = "#F44336"
            
            percentage = (score / 10) * 100
            
            st.markdown(f"""
            <div style="background: #f8f9fa; 
                        border-radius: 8px; 
                        padding: 12px; 
                        margin: 8px 0;
                        min-height: 60px;
                        border-left: 4px solid {bar_color};">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <span style="font-weight: 600; color: #333; font-size: 14px;">{display_name}</span>
                    <span style="font-weight: bold; color: {bar_color}; font-size: 16px;">{score}/10</span>
                </div>
                <div style="background: #e0e0e0; border-radius: 4px; height: 8px; overflow: hidden;">
                    <div style="background: {bar_color}; height: 100%; width: {percentage}%; transition: width 0.3s;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # 显示点评
    if comment:
        st.markdown("---")
        if lang == 'zh':
            st.markdown("### 💬 专家点评")
        else:
            st.markdown("### 💬 Expert Review")
        
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%); 
                    border-left: 4px solid #667eea; 
                    border-radius: 8px; 
                    padding: 16px; 
                    margin: 10px 0;">
            <p style="margin: 0; color: #333; font-size: 15px; line-height: 1.6;">{comment}</p>
        </div>
        """, unsafe_allow_html=True)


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
        
# 加载配置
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
    selectbox_key = "evaluator_model_selectbox"
    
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

# 标题
if lang == 'zh':
    st.title("📊 AI爆款评分器 + 现场AB测试")
    st.markdown("自由选择模板和风格，生成两个版本的笔记，AI自动评分 + 人工投票，找出最佳版本！")
else:
    st.title("📊 AI Content Scorer + A/B Testing (Fully Customizable)")
    st.markdown("Freely choose templates and styles, generate two versions, AI auto-scoring + manual voting to find the best version!")

# 历史记录查看器
with st.expander("📜 查看历史记录" if lang == 'zh' else "📜 View History", expanded=False):
    try:
        user = get_current_user()
        if user:
            # 清空所有历史记录按钮
            if st.button("🗑️ " + ("清空所有历史记录" if lang == 'zh' else "Clear All History"), type="secondary"):
                try:
                    count = clear_user_evaluations(user["id"])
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
            
            evaluations = get_user_evaluations(user["id"], limit=200)
            
            if evaluations:
                # 搜索框
                search_key = "eval_search"
                search_term = st.text_input(
                    "🔍 " + ("搜索历史记录" if lang == 'zh' else "Search History"),
                    key=search_key,
                    placeholder=("输入关键词搜索..." if lang == 'zh' else "Enter keywords to search...")
                )
                
                # 过滤记录
                filtered_evaluations = evaluations
                if search_term:
                    search_lower = search_term.lower()
                    filtered_evaluations = [
                        eval_item for eval_item in evaluations
                        if (search_lower in (eval_item.product or "").lower() or
                            search_lower in (eval_item.template_a or "").lower() or
                            search_lower in (eval_item.template_b or "").lower() or
                            search_lower in (eval_item.note_a or "").lower() or
                            search_lower in (eval_item.note_b or "").lower())
                    ]
                
                if filtered_evaluations:
                    # 按日期分组
                    from collections import defaultdict
                    from datetime import datetime
                    evals_by_date = defaultdict(list)
                    for eval_item in filtered_evaluations:
                        date_key = eval_item.created_at.date() if eval_item.created_at else datetime.now().date()
                        evals_by_date[date_key].append(eval_item)
                    
                    st.caption(f"{len(filtered_evaluations)} / {len(evaluations)} " + ("条记录" if lang == 'zh' else "records"))
                    
                    # 先选择日期（使用日历组件），再查看该日期下的记录
                    all_dates = sorted(evals_by_date.keys())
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
                        key="eval_history_date_input"
                    )
                    
                    confirm_key = "eval_history_confirmed_date"
                    if st.button(view_btn_label, key="eval_history_view_btn"):
                        st.session_state[confirm_key] = selected_date
                    
                    confirmed_date = st.session_state.get(confirm_key)
                    if not confirmed_date:
                        st.info(no_date_msg)
                    else:
                        date_evals = evals_by_date.get(confirmed_date, [])
                        date_str = confirmed_date.strftime("%Y-%m-%d")
                        
                        if not date_evals:
                            st.info(empty_msg)
                        else:
                            st.markdown(f"### {date_str}")
                        
                        for eval_item in date_evals[:20]:  # 仅显示选中日期（每天最多20条）
                            # 生成更好的标题
                            if eval_item.product:
                                title = eval_item.product
                            elif eval_item.template_a and eval_item.template_b:
                                title = f"{eval_item.template_a} vs {eval_item.template_b}"
                            elif eval_item.template_a:
                                title = f"{eval_item.template_a} (A版)"
                            elif eval_item.template_b:
                                title = f"{eval_item.template_b} (B版)"
                            else:
                                title = "智能评分记录"
                            
                            time_str = eval_item.created_at.strftime("%H:%M:%S") if eval_item.created_at else ""
                            
                            # 生成预览内容（只显示评分，不显示模板信息）
                            preview_parts = []
                            
                            # 提取评分（支持中文键名"总分"和英文键名"total_score"）
                            def extract_score(score_data):
                                """从评分数据中提取总分"""
                                if not score_data or not isinstance(score_data, dict):
                                    return None
                                # 尝试多种可能的键名
                                return (score_data.get("总分") or 
                                       score_data.get("total_score") or 
                                       score_data.get("总分值") or
                                       score_data.get("总分数") or
                                       0)
                            
                            score_a_total = extract_score(eval_item.score_a)
                            score_b_total = extract_score(eval_item.score_b)
                            
                            if score_a_total is not None and score_b_total is not None:
                                preview_parts.append(f"评分A: {score_a_total}/100 | 评分B: {score_b_total}/100")
                            elif score_a_total is not None:
                                preview_parts.append(f"评分A: {score_a_total}/100")
                            elif score_b_total is not None:
                                preview_parts.append(f"评分B: {score_b_total}/100")
                            
                            preview_text = " | ".join(preview_parts)
                            
                            with st.container():
                                col1, col2 = st.columns([3, 1])
                                with col1:
                                    st.markdown(f"**{title}**")
                                    if preview_text:
                                        st.caption(preview_text)
                                with col2:
                                    st.caption(time_str)
                                    # 查看详情按钮
                                    view_key = f"view_eval_{eval_item.id}"
                                    col_view, col_del = st.columns(2)
                                    with col_view:
                                        if st.button("查看" if lang == 'zh' else "View", key=f"btn_view_eval_{eval_item.id}", use_container_width=True):
                                            st.session_state[view_key] = eval_item
                                            st.rerun()
                                    with col_del:
                                        if st.button("🗑️", key=f"btn_del_eval_{eval_item.id}", use_container_width=True, help="删除" if lang == 'zh' else "Delete"):
                                            try:
                                                if delete_evaluation(eval_item.id, user["id"]):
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
                                
                                # 显示A版和B版笔记
                                col_a, col_b = st.columns(2)
                                with col_a:
                                    if eval_item.note_a:
                                        st.markdown("#### " + ("A版笔记" if lang == 'zh' else "Version A Note"))
                                        st.markdown(eval_item.note_a)
                                with col_b:
                                    if eval_item.note_b:
                                        st.markdown("#### " + ("B版笔记" if lang == 'zh' else "Version B Note"))
                                        st.markdown(eval_item.note_b)
                                
                                # 显示评分详情
                                if eval_item.score_a or eval_item.score_b:
                                    st.markdown("---")
                                    st.markdown("### " + ("评分详情" if lang == 'zh' else "Score Details"))
                                    score_col_a, score_col_b = st.columns(2)
                                    with score_col_a:
                                        if eval_item.score_a:
                                            st.markdown("#### " + ("A版评分" if lang == 'zh' else "Version A Score"))
                                            if isinstance(eval_item.score_a, dict):
                                                st.json(eval_item.score_a)
                                            else:
                                                st.text(str(eval_item.score_a))
                                    with score_col_b:
                                        if eval_item.score_b:
                                            st.markdown("#### " + ("B版评分" if lang == 'zh' else "Version B Score"))
                                            if isinstance(eval_item.score_b, dict):
                                                st.json(eval_item.score_b)
                                            else:
                                                st.text(str(eval_item.score_b))
                                
                                if st.button("关闭" if lang == 'zh' else "Close", key=f"close_eval_{eval_item.id}"):
                                    st.session_state[view_key] = None
                                    st.rerun()
                                
                                st.markdown("---")
                else:
                    # 如果有搜索词但没找到结果
                    if search_term:
                        if lang == 'zh':
                            st.info(f"未找到包含 '{search_term}' 的记录")
                        else:
                            st.info(f"No records found containing '{search_term}'")
                    # 如果没有搜索词但 filtered_evaluations 为空，这不应该发生
                    # 因为如果没有搜索词，filtered_evaluations 应该等于 evaluations
                    # 所以这里不需要显示"暂无历史记录"
                    else:
                        # 如果 evaluations 为空，才显示"暂无历史记录"
                        if lang == 'zh':
                            st.info("暂无历史记录")
                        else:
                            st.info("No history yet")
    except Exception as e:
        pass

# 商品统一输入（不设置默认值）
if lang == 'zh':
    product = st.text_input("本次AB测试的商品/主题", placeholder="请输入要测试的商品或主题", key="ab_product")
else:
    product = st.text_input("Product/Topic for A/B Testing", placeholder="Enter the product or topic to test", key="ab_product")

# 自由配置 A 版和 B 版（左右布局）
col_config_a, col_config_b = st.columns(2)

# A 版配置（左列）
with col_config_a:
    if lang == 'zh':
        st.markdown("### 自由配置 A 版")
    else:
        st.markdown("### Configure Version A")
    
    col_a1, col_a2 = st.columns(2)

    with col_a1:
        if lang == 'zh':
            template_a = st.selectbox("A版模板", ["随机爆款"] + get_all_template_names(), key="ta")
        else:
            template_a = st.selectbox("Version A Template", ["Random Viral"] + get_all_template_names(), key="ta")
    
    with col_a2:
        if lang == 'zh':
            style_option_a = st.radio(
                "A版博主风格",
                ["不使用", "使用模板", "自定义粘贴"],
                key="style_option_a"
            )
            style_text_a = ""
            if style_option_a == "使用模板":
                # 动态获取所有示例文件
                examples = get_all_examples()
                if not examples:
                    st.warning("暂无可用模板，请在风格仿写页面保存示例")
                    style_template_a = None
                    template_map = {}
                else:
                    # 生成显示名称列表（保持原有格式，如果有的话）
                    template_options = list(examples.keys())
                    style_template_a = st.selectbox(
                        "选择博主风格模板",
                        template_options,
                        key="style_template_a"
                    )
                    # 动态生成模板映射
                    template_map = examples
                if style_template_a and template_map:
                    if st.button("加载风格模板" if lang == 'zh' else "Load Style Template", key="load_style_a"):
                        example_file = template_map.get(style_template_a)
                        if example_file:
                            example_path = Path(f"assets/examples/{example_file}")
                            if example_path.exists():
                                with open(example_path, encoding="utf-8") as f:
                                    example = f.read()
                                with st.spinner("正在提取风格…" if lang == 'zh' else "Extracting style…"):
                                    st.session_state.style_a_extracted = extract_style_from_text(example, st.session_state.current_model)
                                st.success("风格已加载！" if lang == 'zh' else "Style loaded!")
                                st.rerun()
                            else:
                                st.error(f"文件不存在: {example_path}" if lang == 'zh' else f"File not found: {example_path}")
                        else:
                            st.error("未找到对应的模板文件" if lang == 'zh' else "Template file not found")
                if 'style_a_extracted' in st.session_state:
                    style_text_a = st.session_state.style_a_extracted
                    if style_text_a:
                        st.text_area("已加载的风格特征", value=style_text_a, height=150, key="display_style_a", disabled=True)
            elif style_option_a == "自定义粘贴":
                style_text_a = st.text_area("粘贴A版博主风格特征", height=150, key="st_a")
        else:
            style_option_a = st.radio(
                "Version A Blogger Style",
                ["Don't Use", "Use Template", "Custom Paste"],
                key="style_option_a"
            )
            style_text_a = ""
            if style_option_a == "Use Template":
                # 动态获取所有示例文件
                examples = get_all_examples()
                if not examples:
                    st.warning("No templates available, please save examples in Style Mimicry page")
                    style_template_a = None
                    template_map = {}
                else:
                    # 生成显示名称列表
                    template_options = list(examples.keys())
                    style_template_a = st.selectbox(
                        "Select Blogger Style Template",
                        template_options,
                        key="style_template_a"
                    )
                    # 动态生成模板映射
                    template_map = examples
                if style_template_a and template_map:
                    if st.button("Load Style Template", key="load_style_a"):
                        example_file = template_map.get(style_template_a)
                        if example_file:
                            example_path = Path(f"assets/examples/{example_file}")
                            if example_path.exists():
                                with open(example_path, encoding="utf-8") as f:
                                    example = f.read()
                                with st.spinner("Extracting style…"):
                                    st.session_state.style_a_extracted = extract_style_from_text(example, st.session_state.current_model)
                                st.success("Style loaded!")
                                st.rerun()
                            else:
                                st.error(f"File not found: {example_path}")
                        else:
                            st.error("Template file not found")
                if 'style_a_extracted' in st.session_state:
                    style_text_a = st.session_state.style_a_extracted
                    if style_text_a:
                        st.text_area("Loaded Style Features", value=style_text_a, height=150, key="display_style_a", disabled=True)
            elif style_option_a == "Custom Paste":
                style_text_a = st.text_area("Paste Version A Blogger Style Features", height=150, key="st_a")

# B 版配置（右列）
with col_config_b:
    if lang == 'zh':
        st.markdown("### 自由配置 B 版")
    else:
        st.markdown("### Configure Version B")
    
    col_b1, col_b2 = st.columns(2)

    with col_b1:
        if lang == 'zh':
            template_b = st.selectbox("B版模板", ["随机爆款"] + get_all_template_names(), index=5 if len(get_all_template_names()) >= 5 else 0, key="tb")
        else:
            template_b = st.selectbox("Version B Template", ["Random Viral"] + get_all_template_names(), index=5 if len(get_all_template_names()) >= 5 else 0, key="tb")

    with col_b2:
        if lang == 'zh':
            style_option_b = st.radio(
                "B版博主风格",
                ["不使用", "使用模板", "自定义粘贴"],
                index=1,  # 默认选择"使用模板"
                key="style_option_b"
            )
            style_text_b = ""
            if style_option_b == "使用模板":
                # 动态获取所有示例文件
                examples = get_all_examples()
                if not examples:
                    st.warning("暂无可用模板，请在风格仿写页面保存示例")
                    style_template_b = None
                    template_map = {}
                else:
                    # 生成显示名称列表
                    template_options = list(examples.keys())
                    style_template_b = st.selectbox(
                        "选择博主风格模板",
                        template_options,
                        key="style_template_b"
                    )
                    # 动态生成模板映射
                    template_map = examples
                if style_template_b and template_map:
                    if st.button("加载风格模板", key="load_style_b"):
                        example_file = template_map.get(style_template_b)
                        if example_file:
                            example_path = Path(f"assets/examples/{example_file}")
                            if example_path.exists():
                                with open(example_path, encoding="utf-8") as f:
                                    example = f.read()
                                with st.spinner("正在提取风格…" if lang == 'zh' else "Extracting style…"):
                                    st.session_state.style_b_extracted = extract_style_from_text(example, st.session_state.current_model)
                                st.success("风格已加载！" if lang == 'zh' else "Style loaded!")
                                st.rerun()
                            else:
                                st.error(f"文件不存在: {example_path}" if lang == 'zh' else f"File not found: {example_path}")
                        else:
                            st.error("未找到对应的模板文件" if lang == 'zh' else "Template file not found")
                if 'style_b_extracted' in st.session_state:
                    style_text_b = st.session_state.style_b_extracted
                    if style_text_b:
                        st.text_area("已加载的风格特征", value=style_text_b, height=150, key="display_style_b", disabled=True)
            elif style_option_b == "自定义粘贴":
                style_text_b = st.text_area("粘贴B版博主风格特征", height=150, key="st_b")
        else:
            style_option_b = st.radio(
                "Version B Blogger Style",
                ["Don't Use", "Use Template", "Custom Paste"],
                index=1,  # 默认选择"Use Template"
                key="style_option_b"
            )
            style_text_b = ""
            if style_option_b == "Use Template":
                # 动态获取所有示例文件
                examples = get_all_examples()
                if not examples:
                    st.warning("No templates available, please save examples in Style Mimicry page")
                    style_template_b = None
                    template_map = {}
                else:
                    # 生成显示名称列表
                    template_options = list(examples.keys())
                    style_template_b = st.selectbox(
                        "Select Blogger Style Template",
                        template_options,
                        key="style_template_b"
                    )
                    # 动态生成模板映射
                    template_map = examples
                if style_template_b and template_map:
                    if st.button("Load Style Template", key="load_style_b"):
                        example_file = template_map.get(style_template_b)
                        if example_file:
                            example_path = Path(f"assets/examples/{example_file}")
                            if example_path.exists():
                                with open(example_path, encoding="utf-8") as f:
                                    example = f.read()
                                with st.spinner("Extracting style…"):
                                    st.session_state.style_b_extracted = extract_style_from_text(example, st.session_state.current_model)
                                st.success("Style loaded!")
                                st.rerun()
                            else:
                                st.error(f"File not found: {example_path}")
                        else:
                            st.error("Template file not found")
                if 'style_b_extracted' in st.session_state:
                    style_text_b = st.session_state.style_b_extracted
                    if style_text_b:
                        st.text_area("Loaded Style Features", value=style_text_b, height=150, key="display_style_b", disabled=True)
            elif style_option_b == "Custom Paste":
                style_text_b = st.text_area("Paste Version B Blogger Style Features", height=150, key="st_b")
                    
# 辅助函数：生成笔记（A版或B版）
def generate_note_version(product, template, style_option_key, style_extracted_key, style_text_key, version_name, lang):
    """生成指定版本的笔记"""
    template_name = template if template != "随机爆款" and template != "Random Viral" else ""
    # 从 session_state 获取风格选项
    style_option_val = st.session_state.get(style_option_key, "不使用" if lang == 'zh' else "Don't Use")
    # 检查是否使用风格
    use_style = (style_option_val == "使用模板" or style_option_val == "Use Template" or 
                 style_option_val == "自定义粘贴" or style_option_val == "Custom Paste")
    
    # 获取风格文本
    style_text_val = ""
    if use_style:
        if style_option_val == "使用模板" or style_option_val == "Use Template":
            style_text_val = st.session_state.get(style_extracted_key, "")
        elif style_option_val == "自定义粘贴" or style_option_val == "Custom Paste":
            style_text_val = st.session_state.get(style_text_key, "")
    
    if use_style and style_text_val and style_text_val.strip():
        return generate_with_style(
            product, 
            template_name, 
            style_text_val, 
            st.session_state.current_model
        )
    else:
        return generate_full_note(
            product, 
            template_name, 
            st.session_state.current_model
        )

# 生成按钮
col_gen1, col_gen2, col_gen3 = st.columns([1, 1, 1])

with col_gen1:
    if lang == 'zh':
        btn_text = "生成 A 版笔记"
        spinner_text = "A版生成中…"
    else:
        btn_text = "Generate Version A Note"
        spinner_text = "Generating Version A…"
    
    if st.button(btn_text, type="primary", use_container_width=True, key="generate_a"):
        if not product.strip():
            st.error("请输入商品名称！" if lang == 'zh' else "Please enter product name!")
        else:
            with st.spinner(spinner_text):
                try:
                    st.session_state.note_a = generate_note_version(
                        product, template_a, "style_option_a", "style_a_extracted", "st_a", "A", lang
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"生成失败: {str(e)}" if lang == 'zh' else f"Generation failed: {str(e)}")

with col_gen2:
    if lang == 'zh':
        btn_text = "生成 B 版笔记"
        spinner_text = "B版生成中…"
    else:
        btn_text = "Generate Version B Note"
        spinner_text = "Generating Version B…"
    
    if st.button(btn_text, type="primary", use_container_width=True, key="generate_b"):
        if not product.strip():
            st.error("请输入商品名称！" if lang == 'zh' else "Please enter product name!")
        else:
            with st.spinner(spinner_text):
                try:
                    st.session_state.note_b = generate_note_version(
                        product, template_b, "style_option_b", "style_b_extracted", "st_b", "B", lang
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"生成失败: {str(e)}" if lang == 'zh' else f"Generation failed: {str(e)}")
    
with col_gen3:
    if lang == 'zh':
        btn_text = "🚀 同时生成 A+B 版"
        spinner_text = "正在同时生成A版和B版…"
    else:
        btn_text = "🚀 Generate Both A+B"
        spinner_text = "Generating both versions…"
    
    if st.button(btn_text, type="primary", use_container_width=True, key="generate_both"):
        if not product.strip():
            st.error("请输入商品名称！" if lang == 'zh' else "Please enter product name!")
        else:
            with st.spinner(spinner_text):
                try:
                    # 同时生成A版和B版
                    st.session_state.note_a = generate_note_version(
                        product, template_a, "style_option_a", "style_a_extracted", "st_a", "A", lang
                    )
                    st.session_state.note_b = generate_note_version(
                        product, template_b, "style_option_b", "style_b_extracted", "st_b", "B", lang
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"生成失败: {str(e)}" if lang == 'zh' else f"Generation failed: {str(e)}")

# ====================== 展示 + 自动评分 ======================
if "note_a" in st.session_state or "note_b" in st.session_state:
    st.markdown("---")
    
    # ====================== 第一部分：笔记内容左右并排 ======================
    col_note1, col_note2 = st.columns(2)
    
    if "note_a" in st.session_state and st.session_state.note_a:
        with col_note1:
            if lang == 'zh':
                st.markdown("### 📝 A 版笔记")
            else:
                st.markdown("### 📝 Version A Note")
            
            st.markdown(st.session_state.note_a)
            
            # 重新生成A版按钮
            if lang == 'zh':
                if st.button("🔄 重新生成 A 版", use_container_width=True, key="regenerate_a"):
                    if not product.strip():
                        st.error("请输入商品名称！")
                    else:
                        # 清除A版的笔记和评分
                        if "note_a" in st.session_state:
                            del st.session_state.note_a
                        if "score_a" in st.session_state:
                            del st.session_state.score_a
                        if "note_a_hash" in st.session_state:
                            del st.session_state.note_a_hash
                        # 直接重新生成
                        with st.spinner("A版重新生成中…"):
                            try:
                                template_a_val = st.session_state.get("ta", "随机爆款")
                                st.session_state.note_a = generate_note_version(
                                    product, template_a_val, "style_option_a", "style_a_extracted", "st_a", "A", lang
                                )
                                st.rerun()
                            except Exception as e:
                                st.error(f"重新生成失败: {str(e)}")
            else:
                if st.button("🔄 Regenerate Version A", use_container_width=True, key="regenerate_a"):
                    if not product.strip():
                        st.error("Please enter product name!")
                    else:
                        # 清除A版的笔记和评分
                        if "note_a" in st.session_state:
                            del st.session_state.note_a
                        if "score_a" in st.session_state:
                            del st.session_state.score_a
                        if "note_a_hash" in st.session_state:
                            del st.session_state.note_a_hash
                        # 直接重新生成
                        with st.spinner("Regenerating Version A…"):
                            try:
                                template_a_val = st.session_state.get("ta", "Random Viral")
                                st.session_state.note_a = generate_note_version(
                                    product, template_a_val, "style_option_a", "style_a_extracted", "st_a", "A", lang
                                )
                                st.rerun()
                            except Exception as e:
                                st.error(f"Regeneration failed: {str(e)}")
    
    if "note_b" in st.session_state and st.session_state.note_b:
        with col_note2:
            if lang == 'zh':
                st.markdown("### 📝 B 版笔记")
            else:
                st.markdown("### 📝 Version B Note")
            
            st.markdown(st.session_state.note_b)
            
            # 重新生成B版按钮
            if lang == 'zh':
                if st.button("🔄 重新生成 B 版", use_container_width=True, key="regenerate_b"):
                    if not product.strip():
                        st.error("请输入商品名称！")
                    else:
                        # 清除B版的笔记和评分
                        if "note_b" in st.session_state:
                            del st.session_state.note_b
                        if "score_b" in st.session_state:
                            del st.session_state.score_b
                        if "note_b_hash" in st.session_state:
                            del st.session_state.note_b_hash
                        # 直接重新生成
                        with st.spinner("B版重新生成中…"):
                            try:
                                template_b_val = st.session_state.get("tb", "随机爆款")
                                st.session_state.note_b = generate_note_version(
                                    product, template_b_val, "style_option_b", "style_b_extracted", "st_b", "B", lang
                                )
                                st.rerun()
                            except Exception as e:
                                st.error(f"重新生成失败: {str(e)}")
            else:
                if st.button("🔄 Regenerate Version B", use_container_width=True, key="regenerate_b"):
                    if not product.strip():
                        st.error("Please enter product name!")
                    else:
                        # 清除B版的笔记和评分
                        if "note_b" in st.session_state:
                            del st.session_state.note_b
                        if "score_b" in st.session_state:
                            del st.session_state.score_b
                        if "note_b_hash" in st.session_state:
                            del st.session_state.note_b_hash
                        # 直接重新生成
                        with st.spinner("Regenerating Version B…"):
                            try:
                                template_b_val = st.session_state.get("tb", "Random Viral")
                                st.session_state.note_b = generate_note_version(
                                    product, template_b_val, "style_option_b", "style_b_extracted", "st_b", "B", lang
                                )
                                st.rerun()
                            except Exception as e:
                                st.error(f"Regeneration failed: {str(e)}")
    
    # ====================== 第二部分：评分详情左右并排对齐 ======================
                    st.markdown("---")
            
    # 计算评分（如果还没有计算）
    if "note_a" in st.session_state and st.session_state.note_a:
        if "score_a" not in st.session_state or st.session_state.get("note_a_hash") != hash(st.session_state.note_a):
            if lang == 'zh':
                with st.spinner("正在评分A版…"):
                    score_a = auto_score_note(st.session_state.note_a, st.session_state.current_model)
            else:
                with st.spinner("Scoring Version A…"):
                    score_a = auto_score_note(st.session_state.note_a, st.session_state.current_model)
            st.session_state.score_a = score_a
            st.session_state.note_a_hash = hash(st.session_state.note_a)
        else:
            score_a = st.session_state.score_a
    else:
        score_a = None
    
    if "note_b" in st.session_state and st.session_state.note_b:
        if "score_b" not in st.session_state or st.session_state.get("note_b_hash") != hash(st.session_state.note_b):
            if lang == 'zh':
                with st.spinner("正在评分B版…"):
                    score_b = auto_score_note(st.session_state.note_b, st.session_state.current_model)
            else:
                with st.spinner("Scoring Version B…"):
                    score_b = auto_score_note(st.session_state.note_b, st.session_state.current_model)
            st.session_state.score_b = score_b
            st.session_state.note_b_hash = hash(st.session_state.note_b)
        else:
            score_b = st.session_state.score_b
    else:
        score_b = None
    
    # 左右并排显示评分详情
    col_score1, col_score2 = st.columns(2)
    
    if score_a is not None:
        with col_score1:
            if lang == 'zh':
                st.markdown("### 📊 A版评分详情")
            else:
                st.markdown("### 📊 Version A Score Details")
            
            # 渲染评分卡片
            render_score_card(score_a, lang)
    
    if score_b is not None:
        with col_score2:
            if lang == 'zh':
                st.markdown("### 📊 B版评分详情")
            else:
                st.markdown("### 📊 Version B Score Details")
            
            # 渲染评分卡片
            render_score_card(score_b, lang)
    
    # 保存评分结果到数据库（当A版和B版都有评分时）
    if score_a is not None and score_b is not None:
        try:
            user = get_current_user()
            if user:
                # 获取A版和B版的配置信息
                template_a_val = st.session_state.get("ta", "随机爆款")
                template_b_val = st.session_state.get("tb", "随机爆款")
                style_option_a_val = st.session_state.get("style_option_a", "不使用")
                style_option_b_val = st.session_state.get("style_option_b", "不使用")
                style_features_a_val = st.session_state.get("style_a_extracted", "")
                style_features_b_val = st.session_state.get("style_b_extracted", "")
                
                # 只在首次保存时执行（避免重复保存）
                save_key = f"evaluation_saved_{hash(st.session_state.get('note_a', ''))}_{hash(st.session_state.get('note_b', ''))}"
                if save_key not in st.session_state:
                    # 确保product字段正确获取（从输入框获取，如果为空则使用None）
                    product_value = product.strip() if product and product.strip() else None
                    save_evaluation(
                        user_id=user["id"],
                        product=product_value,
                        note_a=st.session_state.get("note_a"),
                        note_b=st.session_state.get("note_b"),
                        score_a=score_a,
                        score_b=score_b,
                        template_a=template_a_val if template_a_val != "随机爆款" and template_a_val != "Random Viral" else None,
                        template_b=template_b_val if template_b_val != "随机爆款" and template_b_val != "Random Viral" else None,
                        style_option_a=style_option_a_val,
                        style_option_b=style_option_b_val,
                        style_features_a=style_features_a_val if style_features_a_val else None,
                        style_features_b=style_features_b_val if style_features_b_val else None,
                        model=st.session_state.current_model
                    )
                    st.session_state[save_key] = True
        except Exception as e:
            # 保存失败不影响使用
            pass

# ====================== 现场投票（左右显示，始终可见）======================
st.markdown("---")

if lang == 'zh':
    st.subheader("🎯 现场观众投票区")
else:
    st.subheader("🎯 Live Audience Voting Area")

# 初始化投票计数（确保不为负数）
if 'vote_a' not in st.session_state:
    st.session_state.vote_a = 0
if 'vote_b' not in st.session_state:
    st.session_state.vote_b = 0

# 确保票数不为负数
st.session_state.vote_a = max(0, st.session_state.vote_a)
st.session_state.vote_b = max(0, st.session_state.vote_b)

# 投票按钮区域（使用容器包装，添加边框和间距）
vote_container = st.container()
with vote_container:
    c1, c2, c3 = st.columns([2, 2, 1])
    
    with c1:
        if lang == 'zh':
            vote_a_text = f"投 A 版一票（当前 {st.session_state.vote_a} 票）"
        else:
            vote_a_text = f"Vote for Version A ({st.session_state.vote_a})"
        
        vote_a_clicked = st.button(vote_a_text, use_container_width=True, key="vote_a_btn", type="primary")
        if vote_a_clicked:
            st.session_state.vote_a = st.session_state.vote_a + 1
            st.rerun()
    
    with c2:
        if lang == 'zh':
            vote_b_text = f"投 B 版一票（当前 {st.session_state.vote_b} 票）"
        else:
            vote_b_text = f"Vote for Version B ({st.session_state.vote_b})"
        
        vote_b_clicked = st.button(vote_b_text, use_container_width=True, key="vote_b_btn", type="primary")
        if vote_b_clicked:
            st.session_state.vote_b = st.session_state.vote_b + 1
            st.rerun()
    
    with c3:
        if lang == 'zh':
            clear_text = "🗑️ 清空投票"
        else:
            clear_text = "🗑️ Clear Votes"
        
        clear_clicked = st.button(clear_text, use_container_width=True, key="clear_votes_btn")
        if clear_clicked:
            st.session_state.vote_a = 0
            st.session_state.vote_b = 0
            st.rerun()

total_votes = st.session_state.vote_a + st.session_state.vote_b

# 投票结果展示区域
if total_votes > 0:
    st.markdown("---")
    
    # 票数统计（使用指标卡片）
    col_stat1, col_stat2, col_stat3 = st.columns([1, 1, 1])
    with col_stat1:
        if lang == 'zh':
            st.metric("A版票数", f"{st.session_state.vote_a} 票")
        else:
            st.metric("Version A Votes", f"{st.session_state.vote_a}")
    with col_stat2:
        if lang == 'zh':
            st.metric("B版票数", f"{st.session_state.vote_b} 票")
        else:
            st.metric("Version B Votes", f"{st.session_state.vote_b}")
    with col_stat3:
        if lang == 'zh':
            st.metric("总票数", f"{total_votes} 票")
        else:
            st.metric("Total Votes", f"{total_votes}")
    
    # 使用全新的并排卡片式投票结果图表
    st.markdown("### 📊 投票结果统计图" if lang == 'zh' else "### 📊 Voting Results Chart")
    
    # 计算百分比
    vote_a = max(0, st.session_state.vote_a)
    vote_b = max(0, st.session_state.vote_b)
    percent_a = (vote_a / total_votes * 100) if total_votes > 0 else 0
    percent_b = (vote_b / total_votes * 100) if total_votes > 0 else 0
    
    # 使用Streamlit的columns来并排显示，更可靠
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        # A版卡片
        st.markdown(f"""
        <div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 12px; box-shadow: 0 4px 8px rgba(0,0,0,0.15); color: white; text-align: center;">
            <h3 style="margin: 0 0 15px 0; color: white; font-size: 24px;">{'A版' if lang == 'zh' else 'Version A'}</h3>
            <div style="font-size: 48px; font-weight: bold; margin: 10px 0;">{vote_a}</div>
            <div style="font-size: 18px; margin-bottom: 15px;">{'票' if lang == 'zh' else 'votes'}</div>
            <div style="background: rgba(255,255,255,0.3); border-radius: 8px; height: 30px; margin: 10px 0; overflow: hidden;">
                <div style="background: rgba(255,255,255,0.9); height: 100%; width: {percent_a}%; display: flex; align-items: center; justify-content: center; border-radius: 8px;">
                    <span style="color: #667eea; font-weight: bold; font-size: 16px;">{percent_a:.1f}%</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col_chart2:
        # B版卡片
        st.markdown(f"""
        <div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 12px; box-shadow: 0 4px 8px rgba(0,0,0,0.15); color: white; text-align: center;">
            <h3 style="margin: 0 0 15px 0; color: white; font-size: 24px;">{'B版' if lang == 'zh' else 'Version B'}</h3>
            <div style="font-size: 48px; font-weight: bold; margin: 10px 0;">{vote_b}</div>
            <div style="font-size: 18px; margin-bottom: 15px;">{'票' if lang == 'zh' else 'votes'}</div>
            <div style="background: rgba(255,255,255,0.3); border-radius: 8px; height: 30px; margin: 10px 0; overflow: hidden;">
                <div style="background: rgba(255,255,255,0.9); height: 100%; width: {percent_b}%; display: flex; align-items: center; justify-content: center; border-radius: 8px;">
                    <span style="color: #f5576c; font-weight: bold; font-size: 16px;">{percent_b:.1f}%</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # 添加对比进度条
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="padding: 15px; background: #f8f9fa; border-radius: 10px; margin-top: 10px;">
        <div style="text-align: center; margin-bottom: 10px; font-weight: bold; color: #495057;">{'对比进度' if lang == 'zh' else 'Comparison'}</div>
        <div style="display: flex; height: 50px; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); width: {percent_a}%; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 18px; min-width: {60 if vote_a > 0 else 0}px;">
                {percent_a:.1f}%
            </div>
            <div style="background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%); width: {percent_b}%; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 18px; min-width: {60 if vote_b > 0 else 0}px;">
                {percent_b:.1f}%
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 显示领先信息
    st.markdown("---")
    if st.session_state.vote_a > st.session_state.vote_b:
        if lang == 'zh':
            st.success(f"🎉 当前 A 版领先！领先 {st.session_state.vote_a - st.session_state.vote_b} 票")
        else:
            st.success(f"🎉 Version A is leading! Ahead by {st.session_state.vote_a - st.session_state.vote_b} votes")
    elif st.session_state.vote_b > st.session_state.vote_a:
        if lang == 'zh':
            st.success(f"🎉 当前 B 版领先！领先 {st.session_state.vote_b - st.session_state.vote_a} 票")
        else:
            st.success(f"🎉 Version B is leading! Ahead by {st.session_state.vote_b - st.session_state.vote_a} votes")
    else:
        if lang == 'zh':
            st.info("🤝 平局！")
        else:
            st.info("🤝 It's a tie!")
else:
    # 没有投票时的提示
    if lang == 'zh':
        st.info("👆 点击上方按钮开始投票")
    else:
        st.info("👆 Click the buttons above to start voting")
