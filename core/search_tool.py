"""
联网搜索工具：使用智谱 GLM-4.5-Flash 的 web_search 能力

只提供一个按需调用的 `web_search` 函数，供陪聊 AI 等模块使用。
"""

from __future__ import annotations

import os
from typing import Optional

try:
    from zhipuai import ZhipuAI  # type: ignore
except Exception:  # 库未安装时在调用处处理
    ZhipuAI = None  # type: ignore


# 你提供的 API Key（建议后续挪到环境变量中）
ZHIPU_API_KEY = os.getenv(
    "ZHIPU_API_KEY",
    "0db809dc4ed8413f8bf8fd5305693352.YtBNzq3MQuw2qyeJ",
)


def need_web_search(user_input: str) -> bool:
    """
    粗略判断当前用户输入是否需要联网搜索。

    规则（按需触发）：
    - 出现“查一下”“搜一下”“搜索一下”“上网查”“帮我查”等显式搜索词
    - 出现“最新”“实时”“今天”“现在”“今年”“今年几号”等时间敏感词
    - 用户说“错了”“你说错了”“不对”“胡说”等质疑内容时
    """
    if not user_input:
        return False

    text = user_input.strip().lower()

    explicit_search_keywords = [
        "查一下",
        "搜一下",
        "搜索一下",
        "上网查",
        "帮我查",
        "帮我搜",
        "联网查",
        "联网搜",
        "联网搜索",
        "联网查询",
        "网络搜索",
        "网上查",
        "百度一下",
        "谷歌一下",
        "百度搜索一下",
    ]
    realtime_keywords = [
        "最新",
        "实时",
        "现在",
        "今天",
        "本周",
        "本月",
        "今年",
        "最近",
        "当前",
        "这几天",
        "近况",
    ]
    correction_keywords = [
        "错了",
        "不对",
        "你说错了",
        "胡说",
        "瞎编",
    ]

    combined = user_input  # 保留原文做中文匹配

    if any(k in combined for k in explicit_search_keywords):
        return True
    if any(k in combined for k in realtime_keywords):
        return True
    if any(k in combined for k in correction_keywords):
        return True

    return False


def web_search(query: str, timeout: int = 20) -> Optional[str]:
    """
    使用 GLM-4.5-Flash + web_search 工具做一次联网检索，并返回模型整理后的结果文本。

    注意：
    - 默认使用你提供的免费模型 GLM-4.5-Flash
    - 只返回一段总结文本，方便直接塞进 system prompt 或额外消息中
    - 出错时返回 None，不抛异常，避免影响主对话流程
    """
    if not query:
        return None

    if ZHIPU_API_KEY is None or not str(ZHIPU_API_KEY).strip():
        # 未配置 API Key，静默失败
        return None

    if ZhipuAI is None:
        # 未安装 zhipuai SDK
        return None

    try:
        client = ZhipuAI(api_key=ZHIPU_API_KEY)  # type: ignore[arg-type]

        resp = client.chat.completions.create(
            model="glm-4.5-flash",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一个联网搜索事实助手，只负责根据搜索结果给出客观精简的中文总结。"
                        "必须优先引用最新年份（例如 2024 或 2025）的信息，并在回答里标注来源时间或发布日期。"
                        "如果搜索结果全部较旧，只需说明“只查到截至 XXXX 年 XX 月的公开数据”，绝不能自己预测未来。"
                        "不要闲聊或角色扮演，禁止编造。"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "请联网检索并简要回答下面的问题，给出 3~6 行中文要点总结，"
                        "不要编造，尽量标明大致时间：\n\n"
                        f"{query}"
                    ),
                },
            ],
            tools=[
                {
                    "type": "web_search",
                    "web_search": {
                        "enable": True,
                    },
                }
            ],
            temperature=0.2,
            top_p=0.7,
            timeout=timeout,
        )

        if not resp or not getattr(resp, "choices", None):
            return None

        content = resp.choices[0].message.content  # type: ignore[assignment]
        if isinstance(content, str):
            return content.strip()
        # 新版 SDK 返回 list[dict] 的情况，做个兼容
        if isinstance(content, list) and content:
            # 取所有片段的 text 拼起来
            fragments = []
            for part in content:
                text = part.get("text") or ""
                if text:
                    fragments.append(text)
            merged = "\n".join(fragments).strip()
            return merged or None

        return None
    except Exception:
        # 联网失败一律静默，避免打断陪聊
        return None


