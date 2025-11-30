"""
智能对话页面

与本地大模型进行自然语言交互，支持流式输出（打字机效果）。
"""

import streamlit as st
from core.llm import chat, stream_chat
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
    st.title("💬 智能对话")
    st.markdown("与本地大模型进行自然语言交互，获取内容创作建议和灵感。")
    
    config = load_config()
    default_model = config.get('model', {}).get('name', 'deepseek-r1:7b')
    
    # 初始化历史消息
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "system",
                "content": "你是一个专业的小红书爆文助手，语气活泼、爱用表情，擅长写种草文、测评文、日记体。"
            }
        ]
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 对话设置")
        
        # 模型选择
        model_name = st.selectbox(
            "选择模型",
            options=["deepseek-r1:7b", "qwen2.5:7b", "llama3.1:8b", "自定义"],
            index=0,
            help="选择要使用的 Ollama 模型"
        )
        
        if model_name == "自定义":
            model_name = st.text_input(
                "输入模型名称",
                value="deepseek-r1:7b",
                help="例如：deepseek-r1:7b"
            )
        
        # 当前使用的模型
        if 'current_model' not in st.session_state:
            st.session_state.current_model = model_name
        
        if st.session_state.current_model != model_name:
            st.session_state.current_model = model_name
            st.info(f"已切换到模型: {model_name}")
        
        st.markdown("---")
        
        # 清空对话
        if st.button("🗑️ 清空对话历史", use_container_width=True):
            st.session_state.messages = [
                {
                    "role": "system",
                    "content": "你是一个专业的小红书爆文助手，语气活泼、爱用表情，擅长写种草文、测评文、日记体。"
                }
            ]
            st.rerun()
        
        # 显示当前模型信息
        st.markdown("---")
        st.markdown(f"**当前模型**: `{st.session_state.current_model}`")
    
    # 显示历史消息（排除 system 消息）
    for msg in st.session_state.messages[1:]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    # 用户输入
    if prompt := st.chat_input("说点什么～"):
        # 添加用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # 显示用户消息
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # 生成回复（流式输出）
        with st.chat_message("assistant"):
            try:
                # 使用流式输出，实现打字机效果
                response_placeholder = st.empty()
                full_response = ""
                
                # 构建消息列表（包含 system 消息）
                messages_to_send = st.session_state.messages.copy()
                
                # 调用流式接口
                for chunk in stream_chat(messages_to_send, model=st.session_state.current_model):
                    full_response += chunk
                    response_placeholder.markdown(full_response + "▌")
                
                # 移除光标
                response_placeholder.markdown(full_response)
                
                # 保存回复
                st.session_state.messages.append({"role": "assistant", "content": full_response})
                
            except Exception as e:
                error_msg = f"生成失败: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})


if __name__ == "__main__":
    main()
