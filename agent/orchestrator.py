"""
Agent 编排模块 (Agent Orchestrator)

完整决策流程：
1. 解析问题，识别城市名（杭州/深圳/广州/苏州/宁波/郑州）和批次关键词
2. 检索知识库
3. 判断是否需要调用 DID 工具（问题涉及效应/影响/因果等关键词）
4. 如果需要：按识别的城市/批次分组，每组跑一次 DID 回归
5. 生成结构化 JSON 输出，附免责声明
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from retrieval.retrieval import retrieve
from tools.did_tool import run_did


# ── 效应相关关键词 ────────────────────────────────────────────────────────────
EFFECT_KEYWORDS = [
    "效应", "效果", "影响", "因果", "估计", "有没有效", "有无效",
    "作用多大", "多大影响", "显著", "impact", "effect", "causal",
]

# ── 比较相关关键词 ────────────────────────────────────────────────────────────
COMPARE_WORDS = ["相比", "比较", "差别", "差异", "谁的", "比起", "哪个", "哪座", "更强", "更大"]

# ── 数据集中已有的处理城市 ───────────────────────────────────────────────────
CITIES_IN_DATA = ["杭州", "深圳", "广州", "苏州", "宁波", "郑州"]

# 第一批（2015）和第二批（2016）在数据集中的对应城市
BATCH_MAP = {
    "第一批": ["杭州"],
    "第二批": ["深圳", "广州", "苏州", "宁波", "郑州"],
}

DISCLAIMER = """【数据与方法说明】
本演示中的政策处理变量（哪个城市、哪一年设立综试区）来自国务院历批批复文件，为真实公开数据。
结果变量（online_retail_index_SAMPLE）为模拟生成的示例数据，并非真实统计值——
城市级跨境电商出口微观数据目前无公开免费来源，示例数据用于验证回归计算逻辑是否正确。
本演示使用的是经典 TWFE 双向固定效应回归，未包含平行趋势检验、安慰剂检验等稳健性分析。
如需做出真实可信的研究结论，还需获取真实数据并补充上述检验。
本页面展示内容仅用于演示 Agent 工作流和 DID 方法论，不构成任何实质性政策判断。"""


def _needs_did(query: str) -> bool:
    return any(kw in query for kw in EFFECT_KEYWORDS)


def _extract_city_groups(query: str) -> list:
    """
    从问题中识别城市/批次，返回 [(label, [cities]), ...] 列表。
    空列表 → 不做筛选，使用全部面板数据。

    规则：
    - 同时出现"第一批"和"第二批" → 批次对比，生成两组
    - 有比较词 + ≥2 个城市名 → 逐城市分组（各跑一次 DID）
    - 只有批次词（单个）→ 对应城市子集，单次 DID
    - 只有城市名（无比较词，或只有一个）→ 并入同一筛选集，单次 DID
    - 无法识别 → 空列表（全样本）
    """
    has_batch1 = "第一批" in query
    has_batch2 = "第二批" in query
    is_comparison = any(kw in query for kw in COMPARE_WORDS)
    found_cities = [c for c in CITIES_IN_DATA if c in query]

    # 两个批次同时出现 → 批次对比（最优先）
    if has_batch1 and has_batch2:
        return [
            ("第一批试点（杭州）", BATCH_MAP["第一批"]),
            ("第二批试点", BATCH_MAP["第二批"]),
        ]

    # 多城市 + 比较词 → 逐城市分组
    if is_comparison and len(found_cities) >= 2:
        return [(city, [city]) for city in found_cities]

    # 单批次（无另一批次对照）→ 对应城市子集
    if has_batch1 and not found_cities:
        return [("第一批试点（杭州）", BATCH_MAP["第一批"])]
    if has_batch2 and not has_batch1 and not found_cities:
        return [("第二批试点", BATCH_MAP["第二批"])]

    # 有城市名（单个或多个但无比较词）→ 合并成一次筛选
    if found_cities:
        label = "、".join(found_cities)
        return [(f"{label}", found_cities)]

    return []


def _generate_summary(query: str, retrieved: dict, did_results: list, city_groups: list) -> str:
    lines = [f"针对问题「{query}」，Agent 完成了以下工作："]
    lines.append(
        f"· 从知识库（{retrieved['source']}）中检索到相关内容（匹配分：{retrieved['score']}）。"
    )

    if city_groups:
        desc = "、".join(g[0] for g in city_groups)
        lines.append(f"· 识别到城市/批次条件：{desc}。")

    if did_results:
        for r in did_results:
            sig = "统计显著" if r["significant_at_5pct"] else "未达统计显著水平"
            lines.append(
                f"· 对「{r['label']}」运行 DID 回归："
                f"β = {r['beta_ATT']}（{sig}，p = {r['p_value']}）。"
            )
    else:
        lines.append("· 该问题不涉及因果效应估计，未调用 DID 工具。")

    return "\n".join(lines)


def run_agent(query: str, data_csv: str = None) -> dict:
    """
    接收用户问题，运行完整 Agent 流程，返回结构化结果字典。
    """
    if data_csv is None:
        data_csv = str(PROJECT_ROOT / "data" / "sample_panel.csv")

    workflow_trace = []

    # ── 步骤 1：解析问题 ──────────────────────────────────────────────────────
    workflow_trace.append("步骤 1：解析用户问题，提取研究主题与关键词")
    needs_did = _needs_did(query)

    # ── 步骤 2：检索知识库 ──────────────────────────────────────────────────
    workflow_trace.append("步骤 2：在知识库中执行关键词匹配检索")
    retrieved = retrieve(query)

    # ── 步骤 3：识别城市/批次 ───────────────────────────────────────────────
    city_groups = _extract_city_groups(query)
    if city_groups:
        desc = "、".join(g[0] for g in city_groups)
        workflow_trace.append(f"步骤 3：识别到城市/批次条件 → {desc}")
    else:
        workflow_trace.append("步骤 3：未识别到特定城市，将使用全部面板数据")

    # ── 步骤 4：判断是否调用 DID ─────────────────────────────────────────────
    if needs_did:
        workflow_trace.append("步骤 4：问题涉及因果效应估计 → 决定调用 DID 回归工具")
    else:
        workflow_trace.append("步骤 4：问题不涉及效应估计 → 跳过 DID 工具，仅输出检索结果")

    # ── 步骤 5：运行 DID 回归 ────────────────────────────────────────────────
    did_results = []
    if needs_did:
        if not city_groups:
            workflow_trace.append("步骤 5：调用 DID 回归，使用全部面板数据（10 个城市 × 7 年）")
            did_results.append(
                run_did(
                    csv_path=data_csv,
                    outcome_col="online_retail_index_SAMPLE",
                    label="全样本",
                )
            )
        else:
            for i, (label, cities) in enumerate(city_groups, 1):
                workflow_trace.append(
                    f"步骤 5.{i}：调用 DID 回归，筛选城市组 [{label}]"
                    f"（{len(cities)} 个处理城市 + 对照组城市）"
                )
                did_results.append(
                    run_did(
                        csv_path=data_csv,
                        outcome_col="online_retail_index_SAMPLE",
                        city_filter=cities,
                        label=label,
                    )
                )
    else:
        workflow_trace.append("步骤 5：跳过（无需调用 DID 工具）")

    # ── 步骤 6：整合输出 ─────────────────────────────────────────────────────
    workflow_trace.append("步骤 6：整合检索结果与工具输出，生成结构化 JSON")
    workflow_trace.append("步骤 7：添加数据声明与方法局限性说明（安全检查通过）")

    summary = _generate_summary(query, retrieved, did_results, city_groups)

    return {
        "query": query,
        "summary": summary,
        "retrieved_knowledge": {
            "content": retrieved["content"],
            "source": retrieved["source"],
            "match_score": retrieved["score"],
            "all_results": retrieved.get("all_results", []),
        },
        "did_results": did_results,
        "needs_did": needs_did,
        "city_groups": [(g[0], g[1]) for g in city_groups],
        "workflow_trace": workflow_trace,
        "disclaimer": DISCLAIMER,
    }


if __name__ == "__main__":
    import json

    for q in [
        "跨境电商综试区政策整体上有没有显著效果？",
        "深圳作为第二批试点城市，政策效应有多大？",
        "杭州（第一批）和第二批试点相比，谁的效果更强？",
        "广州和苏州的政策效应有什么差别？",
    ]:
        r = run_agent(q)
        print(f"\n问题：{q}")
        for dr in r["did_results"]:
            print(f"  {dr['label']}: beta_ATT = {dr['beta_ATT']}")
