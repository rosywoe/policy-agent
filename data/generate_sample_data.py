"""
生成示例面板数据 (Sample panel data generator)

诚实声明 / Honesty note:
- 城市名单 + 试点设立年份 (treatment timing) ：真实公开数据，来自国务院历批批复文件
- 结果变量 (outcome: 网络零售额指数)：示例数据，按照真实政策机制模拟生成
  (因为城市级跨境电商出口微观数据无公开免费来源，发表论文也是用城市统计年鉴里的
  替代指标，这里用清楚标注的示例数据演示回归工具的计算逻辑是否正确)
"""

import numpy as np
import pandas as pd

np.random.seed(42)

# ---- 真实数据：城市 + 试点设立年份 (来自国务院批复文件，公开可查) ----
# 杭州: 2015年3月 (首批，唯一一个)
# 天津/上海/重庆/合肥/郑州/广州/成都/大连/宁波/青岛/深圳/苏州: 2016年1月 (第二批)
# 选几个晚批次城市作为样本期内的"未受政策影响"对照组
CITY_TREATMENT_YEAR = {
    "杭州": 2015,
    "深圳": 2016,
    "广州": 2016,
    "苏州": 2016,
    "郑州": 2016,
    "宁波": 2016,
    # 对照组：在样本窗口(2013-2019)内还未被设立试点的城市
    "兰州": None,   # 兰州第五批 2020年才设立，样本窗口内是对照组
    "南宁": None,   # 第四批 2018年设立，晚于样本窗口
    "贵阳": None,   # 第五批 2020年设立
    "太原": None,   # 第五批 2020年设立
}

YEARS = list(range(2013, 2020))  # 2013-2019

rows = []
for city, treat_year in CITY_TREATMENT_YEAR.items():
    # 给每个城市一个随机的"城市固定效应"(基础发展水平不同)
    city_base = np.random.uniform(50, 150)
    city_trend = np.random.uniform(3, 8)  # 每个城市本身的自然增长趋势

    for year in YEARS:
        is_treated_now = 1 if (treat_year is not None and year >= treat_year) else 0

        # 年份共同冲击 (比如2015年后电商大盘整体增长加快)
        year_shock = (year - 2013) * 2.5

        # 政策真实效应设定为正，让试点城市政策生效后额外多增长这么多
        # 这是我们"埋"进模拟数据里的真实参数，回归算出来的系数应该要能还原这个数字
        TRUE_EFFECT = 12.0
        policy_effect = TRUE_EFFECT * is_treated_now

        noise = np.random.normal(0, 4)

        outcome = (
            city_base
            + city_trend * (year - 2013)
            + year_shock
            + policy_effect
            + noise
        )

        rows.append({
            "city": city,
            "year": year,
            "treated": is_treated_now,
            "treat_year": treat_year if treat_year else "未设立(对照组)",
            "online_retail_index_SAMPLE": round(outcome, 2),  # 示例结果变量
        })

df = pd.DataFrame(rows)
df.to_csv("/home/claude/policy_agent/data/sample_panel.csv", index=False, encoding="utf-8-sig")
print(f"生成 {len(df)} 行面板数据，{len(CITY_TREATMENT_YEAR)} 个城市 × {len(YEARS)} 年")
print(df.head(10).to_string(index=False))
