"""
内容评分模块

使用 LLM 对生成的内容进行 10 维度自动评分。
"""

from typing import Dict, Any, List
from core.llm import get_client, chat
from core.prompts import get_prompt_manager
import re
import json

# 10维度专业评分提示词
SCORE_PROMPT = """你现在是小红书算法专家 + 爆款笔记评审团，请对下面这篇笔记打分（满分100）。

请严格按照以下10个维度，每项给0-10分，最后给总分和一句话点评：

1. 标题吸引力（是否让人想点）

2. 开头吸睛度（前三行能否留人）

3. 情绪价值（是否戳心、治愈、共鸣）

4. 种草力度（看完想不想买）

5. 细节真实感（像真人亲测而非广告）

6. 表情与语气温度（小红书味足不足）

7. 段落节奏（是否短句狂换行好刷）

8. 互动引导（有没有问大家、征集评论）

9. 话题契合度（是否当下热门）

10. 封面提示词质量（能否出爆款图）

笔记正文如下：

{text}

请直接输出 JSON 格式（严禁其他废话）：

{{
  "1_标题吸引力": 分数,
  "2_开头吸睛度": 分数,
  "3_情绪价值": 分数,
  "4_种草力度": 分数,
  "5_细节真实感": 分数,
  "6_表情与语气温度": 分数,
  "7_段落节奏": 分数,
  "8_互动引导": 分数,
  "9_话题契合度": 分数,
  "10_封面提示词质量": 分数,
  "总分": 综合分数,
  "点评": "一句话总结"
}}"""


def auto_score_note(note_text: str, model: str = None) -> dict:
    """
    自动评分函数（10维度专业评分）
    
    Args:
        note_text: 笔记文本
        model: 使用的模型（可选）
        
    Returns:
        评分结果字典
    """
    messages = [
        {"role": "system", "content": "你是严苛的小红书爆款评审专家，只输出纯JSON。"},
        {"role": "user", "content": SCORE_PROMPT.format(text=note_text)}
    ]
    
    raw = chat(messages, model=model)
    
    # 提取JSON
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except:
            pass
    
    return {"总分": "解析失败", "点评": "模型未返回标准JSON"}


class ContentScorer:
    """
    内容评分器
    
    对小红书笔记内容进行多维度评分。
    """
    
    # 10 个评分维度
    DIMENSIONS = [
        '标题吸引力',      # 标题是否吸引眼球
        '内容原创性',      # 内容是否原创、有新意
        '情感表达',        # 情感表达是否到位
        '结构完整性',      # 结构是否完整、逻辑清晰
        '关键词密度',      # 关键词使用是否合理
        '互动引导',        # 是否有效引导用户互动
        '视觉描述',        # 视觉描述是否生动
        '话题热度',        # 话题是否具有热度
        '语言流畅度',      # 语言是否流畅自然
        '整体质量'         # 整体质量评分
    ]
    
    def __init__(self):
        """初始化内容评分器"""
        self.llm_client = get_client()
        self.prompt_manager = get_prompt_manager()
    
    def score(self, content: str, title: str = "") -> Dict[str, Any]:
        """
        对内容进行 10 维度评分
        
        Args:
            content: 笔记内容
            title: 笔记标题（可选）
            
        Returns:
            评分结果字典，包含：
            - scores: 各维度得分（0-10分）
            - total_score: 总分（0-100分）
            - average_score: 平均分
            - detailed_analysis: 详细分析文本
            - suggestions: 改进建议
        """
        # 构建完整内容（包含标题）
        full_content = f"标题：{title}\n\n内容：\n{content}" if title else content
        
        # 获取评分提示词
        prompt = self.prompt_manager.get_score_prompt(content=full_content)
        system_prompt = self.prompt_manager.get_system_prompt()
        
        try:
            # 调用 LLM 进行评分
            response = self.llm_client.generate(
                prompt=prompt,
                system=system_prompt
            )
            
            # 解析评分结果
            scores = self._parse_scores(response)
            
            # 计算总分和平均分
            score_values = [s['score'] for s in scores.values()]
            total_score = sum(score_values)
            average_score = total_score / len(score_values) if score_values else 0
            
            # 提取详细分析和建议
            analysis = self._extract_analysis(response)
            suggestions = self._extract_suggestions(response)
            
            return {
                'scores': scores,
                'total_score': round(total_score, 1),
                'average_score': round(average_score, 1),
                'detailed_analysis': analysis,
                'suggestions': suggestions,
                'raw_response': response
            }
            
        except Exception as e:
            return {
                'scores': {},
                'total_score': 0,
                'average_score': 0,
                'detailed_analysis': f"评分失败: {str(e)}",
                'suggestions': [],
                'error': str(e)
            }
    
    def _parse_scores(self, response: str) -> Dict[str, Dict[str, Any]]:
        """
        从 LLM 响应中解析各维度得分
        
        Args:
            response: LLM 返回的文本
            
        Returns:
            各维度得分字典，格式为 {维度名: {'score': 分数, 'reason': 理由}}
        """
        scores = {}
        
        # 尝试提取每个维度的分数
        for dimension in self.DIMENSIONS:
            # 尝试多种格式匹配
            patterns = [
                rf'{dimension}[：:]\s*(\d+(?:\.\d+)?)\s*分',
                rf'{dimension}[：:]\s*(\d+(?:\.\d+)?)',
                rf'{dimension}.*?(\d+(?:\.\d+)?)',
            ]
            
            score = None
            for pattern in patterns:
                match = re.search(pattern, response)
                if match:
                    try:
                        score = float(match.group(1))
                        # 确保分数在 0-10 范围内
                        score = max(0, min(10, score))
                        break
                    except ValueError:
                        continue
            
            # 如果没找到，尝试从 JSON 格式中提取
            if score is None:
                try:
                    # 尝试解析 JSON
                    json_match = re.search(r'\{.*\}', response, re.DOTALL)
                    if json_match:
                        data = json.loads(json_match.group())
                        if dimension in data:
                            score = float(data[dimension])
                            score = max(0, min(10, score))
                except:
                    pass
            
            # 如果还是没找到，使用默认值
            if score is None:
                score = 5.0  # 默认中等分数
            
            # 提取理由（如果存在）
            reason = self._extract_reason(response, dimension)
            
            scores[dimension] = {
                'score': round(score, 1),
                'reason': reason
            }
        
        return scores
    
    def _extract_reason(self, response: str, dimension: str) -> str:
        """
        提取某个维度的评分理由
        
        Args:
            response: LLM 响应文本
            dimension: 维度名称
            
        Returns:
            评分理由文本
        """
        # 尝试在维度名称附近查找理由
        pattern = rf'{dimension}[：:].*?(\d+(?:\.\d+)?).*?[，,。\n](.*?)(?=\n|$)'
        match = re.search(pattern, response, re.DOTALL)
        if match and len(match.groups()) >= 2:
            return match.group(2).strip()[:100]  # 限制长度
        
        return "暂无详细说明"
    
    def _extract_analysis(self, response: str) -> str:
        """
        提取详细分析文本
        
        Args:
            response: LLM 响应文本
            
        Returns:
            详细分析文本
        """
        # 尝试提取"分析"、"评价"等关键词后的内容
        patterns = [
            r'详细分析[：:]\s*(.*?)(?=\n\n|\n建议|$)',
            r'综合评价[：:]\s*(.*?)(?=\n\n|\n建议|$)',
            r'分析[：:]\s*(.*?)(?=\n\n|\n建议|$)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL)
            if match:
                return match.group(1).strip()[:500]  # 限制长度
        
        # 如果没找到，返回前500字符
        return response[:500]
    
    def _extract_suggestions(self, response: str) -> List[str]:
        """
        提取改进建议
        
        Args:
            response: LLM 响应文本
            
        Returns:
            建议列表
        """
        suggestions = []
        
        # 尝试提取建议部分
        patterns = [
            r'改进建议[：:]\s*(.*?)(?=\n\n|$)',
            r'建议[：:]\s*(.*?)(?=\n\n|$)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL)
            if match:
                text = match.group(1).strip()
                # 按序号或换行分割建议
                items = re.split(r'\n\d+[、.]|\n[-•]|\n', text)
                suggestions = [item.strip() for item in items if item.strip()][:5]  # 最多5条
                break
        
        return suggestions if suggestions else ["暂无具体建议"]
    
    def get_score_summary(self, score_result: Dict[str, Any]) -> str:
        """
        获取评分摘要文本
        
        Args:
            score_result: 评分结果字典
            
        Returns:
            格式化的评分摘要
        """
        summary = "📊 内容评分报告\n\n"
        summary += f"总分：{score_result.get('total_score', 0)}/100\n"
        summary += f"平均分：{score_result.get('average_score', 0)}/10\n\n"
        
        summary += "各维度得分：\n"
        scores = score_result.get('scores', {})
        for dimension in self.DIMENSIONS:
            if dimension in scores:
                score_info = scores[dimension]
                score = score_info.get('score', 0)
                summary += f"  • {dimension}：{score}/10\n"
        
        if score_result.get('suggestions'):
            summary += "\n改进建议：\n"
            for i, suggestion in enumerate(score_result['suggestions'], 1):
                summary += f"  {i}. {suggestion}\n"
        
        return summary
