"""
Ollama LLM 统一调用封装模块

提供统一的接口调用本地 Ollama 模型，支持聊天和流式输出。
"""

import ollama
from typing import List, Dict, Optional, Generator
import yaml

# 读取默认模型
try:
    with open("config.yaml", encoding="utf-8") as f:
        config = yaml.safe_load(f)
        DEFAULT_MODEL = config.get("default_model", "llama3.1:8b")
except:
    DEFAULT_MODEL = "llama3.1:8b"


def check_ollama_service() -> tuple[bool, str]:
    """
    检查Ollama服务是否可用
    
    Returns:
        (是否可用, 错误信息)
    """
    try:
        # 尝试列出模型来检查服务是否可用
        ollama.list()
        return True, ""
    except Exception as e:
        error_str = str(e)
        if "Connection" in error_str or "connection" in error_str.lower() or "refused" in error_str.lower():
            return False, "无法连接到Ollama服务，请确保Ollama正在运行"
        else:
            return False, f"检查Ollama服务时出错: {error_str}"


def chat(messages: List[Dict[str, str]], model: Optional[str] = None) -> str:
    """
    统一调用入口，model 为 None 时用默认模型
        
    Args:
        messages: 消息列表，格式为 [{"role": "user", "content": "..."}, ...]
        model: 模型名称，如果为 None 则使用配置文件中的默认模型
            
    Returns:
        模型回复内容
        
    Raises:
        Exception: 当Ollama服务不可用或调用失败时
    """
    if not model:
        model = DEFAULT_MODEL
    
    # 直接调用模型，让ollama.chat()自己处理连接错误
    # 移除服务检查，因为如果服务不可用，ollama.chat()会抛出异常
    try:
        response = ollama.chat(
            model=model,
            messages=messages,
            options={
                "temperature": 0.82,
                "num_predict": 3072,      # 7B 安全上限 ≈ 1600汉字，14B/32B 也完全够用
                "top_p": 0.9,
            }
        )
        return response['message']['content']
    except Exception as e:
        error_str = str(e)
        if "Connection" in error_str or "connection" in error_str.lower() or "refused" in error_str.lower():
            raise Exception(f"无法连接到Ollama服务，请确保Ollama正在运行。\n\n解决方法：\n1. 启动Ollama服务\n2. 检查Ollama是否在 http://localhost:11434 运行\n3. 在终端运行: ollama serve")
        elif "model" in error_str.lower() or "not found" in error_str.lower():
            raise Exception(f"模型 '{model}' 不可用，请检查模型是否已下载。\n\n解决方法：\n在终端运行: ollama pull {model}")
        else:
            raise Exception(f"模型调用失败: {error_str}")


def stream_chat(messages: List[Dict[str, str]], model: Optional[str] = None) -> Generator[str, None, None]:
    """
    流式输出（打字机效果）
        
    Args:
        messages: 消息列表，格式为 [{"role": "user", "content": "..."}, ...]
        model: 模型名称，如果为 None 则使用配置文件中的默认模型
            
    Yields:
        模型回复的文本片段
    """
    if not model:
        model = DEFAULT_MODEL
    
    try:
        stream = ollama.chat(
            model=model,
            messages=messages,
            stream=True,
            options={
                "temperature": 0.82,
                "num_predict": 3072,
                "top_p": 0.9,
            }
        )
        for chunk in stream:
            if 'message' in chunk and 'content' in chunk['message']:
                yield chunk['message']['content']
    except Exception as e:
        raise Exception(f"Ollama 流式调用失败: {e}")


# 为了向后兼容，保留原有的类接口（可选）
class OllamaClient:
    """
    Ollama 客户端封装类（向后兼容）
    
    保留原有接口以支持其他模块的调用
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        """初始化客户端"""
        self.config = self._load_config(config_path)
        self.model_name = self.config.get('default_model', DEFAULT_MODEL)
        self.temperature = 0.82
    
    def _load_config(self, config_path: str) -> Dict:
        """加载配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except:
            return {'default_model': DEFAULT_MODEL}
    
    def chat(self, messages: List[Dict[str, str]], stream: bool = False) -> str:
        """聊天接口（兼容旧代码）"""
        if stream:
            full_response = ""
            for chunk in stream_chat(messages, self.model_name):
                full_response += chunk
            return full_response
        else:
            return chat(messages, self.model_name)
    
    def generate(self, prompt: str, system: Optional[str] = None, stream: bool = False) -> str:
        """生成接口（兼容旧代码）"""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(messages, stream=stream)
    
    def set_model(self, model_name: str):
        """切换模型"""
        self.model_name = model_name
    
    def update_temperature(self, temperature: float):
        """更新温度参数（保留接口，实际由 Ollama 处理）"""
        self.temperature = temperature


# 全局单例实例（向后兼容）
_client_instance: Optional[OllamaClient] = None


def get_client(config_path: str = "config.yaml") -> OllamaClient:
    """
    获取全局 Ollama 客户端实例（向后兼容）
        
    Args:
        config_path: 配置文件路径
        
    Returns:
        OllamaClient 实例
    """
    global _client_instance
    if _client_instance is None:
        _client_instance = OllamaClient(config_path)
    return _client_instance
