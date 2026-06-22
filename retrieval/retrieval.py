"""
检索模块 (Knowledge Retrieval)

做的事情：
1. 读取 knowledge/ 目录下所有 .md 文件
2. 把每个文件按段落（空行分隔）切分成若干"检索单元"
3. 统计用户问题里每个词在各个段落里出现了多少次，作为相关度分数
4. 返回得分最高的段落 + 来源文件名

这是最简单的"词袋匹配"检索，足够应对知识库较小、问题关键词明确的场景。
"""

import os
import re
from pathlib import Path


def _split_into_paragraphs(text: str) -> list[str]:
    """把 md 文本按空行切成段落，过滤掉太短的片段（标题行等）"""
    raw = re.split(r"\n{2,}", text)
    return [p.strip() for p in raw if len(p.strip()) > 30]


def _score_paragraph(paragraph: str, keywords: list[str]) -> int:
    """计算段落与关键词列表的匹配分数：每个关键词出现一次 +1 分"""
    score = 0
    lower_para = paragraph.lower()
    for kw in keywords:
        score += lower_para.count(kw.lower())
    return score


def _extract_keywords(query: str) -> list[str]:
    """
    从用户问题中提取关键词。
    策略：中文按单字符和2字符滑窗切分（覆盖大多数中文词汇），
    同时保留整串英文单词。长度 >= 2 的词才参与匹配。
    """
    keywords = []

    # 提取英文单词
    english_words = re.findall(r"[a-zA-Z]{2,}", query)
    keywords.extend(english_words)

    # 提取中文字符，按滑窗生成 2 字词和 3 字词
    chinese_chars = re.findall(r"[一-鿿]+", query)
    for segment in chinese_chars:
        # 把问题字符串本身整段也放进去（精确匹配优先）
        if len(segment) >= 2:
            keywords.append(segment)
        # 2字滑窗
        for i in range(len(segment) - 1):
            keywords.append(segment[i:i+2])
        # 3字滑窗
        for i in range(len(segment) - 2):
            keywords.append(segment[i:i+3])

    return list(set(keywords))  # 去重


def retrieve(query: str, knowledge_dir: str = None) -> dict:
    """
    主检索函数。

    参数:
        query: 用户输入的问题字符串
        knowledge_dir: knowledge 目录路径，默认自动定位到本文件同级的 knowledge/ 文件夹

    返回:
        {
          "content": "最相关的段落文本",
          "source": "来源文件名（不含路径）",
          "score": 匹配分数（整数）,
          "all_results": [ {"content":..., "source":..., "score":...}, ... ]  # 前3名
        }
    """
    if knowledge_dir is None:
        # 自动定位：本文件所在目录的上一级 / knowledge
        base_dir = Path(__file__).parent.parent
        knowledge_dir = base_dir / "knowledge"

    knowledge_dir = Path(knowledge_dir)
    md_files = list(knowledge_dir.glob("*.md"))

    if not md_files:
        return {
            "content": "未找到知识库文件。",
            "source": "N/A",
            "score": 0,
            "all_results": [],
        }

    keywords = _extract_keywords(query)

    # 收集所有文件的所有段落及其得分
    candidates = []
    for md_file in md_files:
        text = md_file.read_text(encoding="utf-8")
        paragraphs = _split_into_paragraphs(text)
        for para in paragraphs:
            score = _score_paragraph(para, keywords)
            if score > 0:
                candidates.append({
                    "content": para,
                    "source": md_file.name,
                    "score": score,
                })

    if not candidates:
        # 没有任何段落命中关键词时，返回第一个文件的第一段作为兜底
        fallback_file = md_files[0]
        fallback_text = fallback_file.read_text(encoding="utf-8")
        fallback_paras = _split_into_paragraphs(fallback_text)
        return {
            "content": fallback_paras[0] if fallback_paras else "知识库内容为空。",
            "source": fallback_file.name,
            "score": 0,
            "all_results": [],
        }

    # 按得分排序，取前3
    candidates.sort(key=lambda x: x["score"], reverse=True)
    top3 = candidates[:3]

    return {
        "content": top3[0]["content"],
        "source": top3[0]["source"],
        "score": top3[0]["score"],
        "all_results": top3,
    }


if __name__ == "__main__":
    # 快速测试：模拟用户提问
    test_query = "跨境电商综试区政策对城市出口有没有因果效应？"
    result = retrieve(test_query)
    print(f"最佳匹配来源: {result['source']}（得分 {result['score']}）")
    print(result["content"][:300])
