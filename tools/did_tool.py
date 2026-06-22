"""
DID 因果效应估计工具 (Difference-in-Differences Estimation Tool)

回归方程：Y_it = α + β·Treated_it + μ_i + λ_t + ε_it
- β (beta_ATT): 政策对处理组的平均因果效应
- μ_i: 城市固定效应（吸收城市间固有差异）
- λ_t: 年份固定效应（吸收年份共同冲击）

支持 city_filter 参数：当用户问题涉及特定城市时，
只保留这些处理城市 + 全部对照城市组成子集再跑回归，
让不同问题产出不同的 beta_ATT。
"""

import pandas as pd
import statsmodels.formula.api as smf


def run_did(
    csv_path: str,
    outcome_col: str,
    unit_col: str = "city",
    time_col: str = "year",
    treatment_col: str = "treated",
    city_filter: list = None,
    label: str = None,
) -> dict:
    """
    运行双向固定效应 DID 回归。

    参数:
        csv_path:       面板数据 CSV 路径
        outcome_col:    结果变量列名
        city_filter:    要分析的处理城市列表（None 表示全样本）
        label:          该次回归的展示标签

    返回:
        包含 beta_ATT、std_error、p_value、ci_95、解读文字等的字典
    """
    df = pd.read_csv(csv_path)

    if city_filter:
        # 识别从未被处理的对照城市（整个面板期内 treated 恒为 0）
        city_max_treat = df.groupby(unit_col)[treatment_col].max()
        control_cities = city_max_treat[city_max_treat == 0].index.tolist()
        keep = list(set(city_filter + control_cities))
        df = df[df[unit_col].isin(keep)].copy()

    n_cities = df[unit_col].nunique()

    formula = f"{outcome_col} ~ {treatment_col} + C({unit_col}) + C({time_col})"

    # 城市数量少时改用 HC1 稳健标准误（聚类 SE 在 <10 个聚类时不可靠）
    if n_cities >= 10:
        model = smf.ols(formula=formula, data=df).fit(
            cov_type="cluster", cov_kwds={"groups": df[unit_col]}
        )
    else:
        model = smf.ols(formula=formula, data=df).fit(cov_type="HC1")

    beta = model.params[treatment_col]
    se = model.bse[treatment_col]
    p_value = model.pvalues[treatment_col]
    ci_low, ci_high = model.conf_int().loc[treatment_col]
    is_significant = p_value < 0.05

    subset_note = (
        f"（筛选城市：{'、'.join(city_filter)} + 对照组）" if city_filter else "（全样本）"
    )

    if is_significant and beta > 0:
        interpretation = (
            f"政策效应显著为正{subset_note}：试点城市设立综试区后，"
            f"结果指标平均比对照组多增长约 {beta:.2f} 个单位"
            f"（p = {p_value:.4f}，统计显著）。"
        )
    elif is_significant and beta < 0:
        interpretation = (
            f"政策效应显著为负{subset_note}（β = {beta:.2f}，p = {p_value:.4f}）。"
            f"本子样本中该指标在政策后反而下降，需进一步检查模型设定或数据质量。"
        )
    else:
        interpretation = (
            f"政策效应未达统计显著水平{subset_note}"
            f"（β = {beta:.2f}，p = {p_value:.4f} > 0.05）。"
            f"不能拒绝「政策无效应」的原假设——可能是子样本量偏小，也可能真实效应确实不明显。"
        )

    result_label = label or ("全样本" if not city_filter else "、".join(city_filter))

    return {
        "label": result_label,
        "city_filter": city_filter,
        "beta_ATT": round(float(beta), 4),
        "std_error": round(float(se), 4),
        "p_value": round(float(p_value), 4),
        "ci_95": [round(float(ci_low), 4), round(float(ci_high), 4)],
        "n_obs": int(model.nobs),
        "n_cities": n_cities,
        "significant_at_5pct": bool(is_significant),
        "interpretation": interpretation,
        "model_spec": formula,
    }


if __name__ == "__main__":
    import json

    # 全样本测试
    r1 = run_did("data/sample_panel.csv", "online_retail_index_SAMPLE")
    print("全样本 beta_ATT:", r1["beta_ATT"])

    # 深圳子集测试
    r2 = run_did("data/sample_panel.csv", "online_retail_index_SAMPLE",
                 city_filter=["深圳"], label="深圳")
    print("深圳 beta_ATT:", r2["beta_ATT"])

    # 广州 vs 苏州
    r3 = run_did("data/sample_panel.csv", "online_retail_index_SAMPLE",
                 city_filter=["广州"], label="广州")
    r4 = run_did("data/sample_panel.csv", "online_retail_index_SAMPLE",
                 city_filter=["苏州"], label="苏州")
    print("广州 beta_ATT:", r3["beta_ATT"], "苏州 beta_ATT:", r4["beta_ATT"])
