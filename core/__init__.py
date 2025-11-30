"""
Core 模块：提供 LLM 调用和提示词管理功能
"""

from .llm import OllamaClient
from .prompts import PromptManager

__all__ = ['OllamaClient', 'PromptManager']
