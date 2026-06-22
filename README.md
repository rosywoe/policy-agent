# Policy Agent · 跨境电商政策效应分析演示

基于双重差分（DID）方法的 AI Agent 演示系统，自动识别用户问题意图、筛选数据子集、运行政策效应回归，并以结构化结果呈现分析过程。

## 技术栈

- **界面**：Streamlit + 自定义 CSS（黑白主色 + #F4C2C2 淡粉点缀，Linear/Notion 风格）
- **图表**：Plotly 交互式误差棒图
- **回归**：statsmodels TWFE OLS + 聚类/HC1 稳健标准误
- **检索**：关键词词袋匹配（无需外部 API Key）

## 快速启动

```bash
pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 http://localhost:8501

## 核心功能

### 城市自动识别

Agent 从用户问题中识别城市名（杭州/深圳/广州/苏州/宁波/郑州）和批次关键词（第一批/第二批），自动筛选对应数据子集再跑回归，不同问题产出不同的 beta_ATT。

| 问题类型 | 识别结果 | 回归次数 |
|---------|---------|---------|
| 无特定城市 | 全样本（10城市×7年） | 1 次 |
| 单一城市（如深圳） | 深圳 + 对照组 | 1 次 |
| 两批次对比 | 第一批 vs 第二批 | 2 次 |
| 两城市对比（如广州和苏州） | 各城市 + 对照组 | 2 次 |

### 预设问题

1. 跨境电商综试区政策整体上有没有显著效果？
2. 深圳作为第二批试点城市，政策效应有多大？
3. 杭州（第一批）和第二批试点相比，谁的效果更强？
4. 广州和苏州的政策效应有什么差别？

### 结果展示（四块）

1. **Workflow Trace** — Agent 实际执行的每一步
2. **检索到的知识片段** — 最多 3 条，带来源文件名
3. **DID 回归结果** — beta 值 + 95% CI 误差棒图 + 大白话解释（仅当问题含效应/影响/显著等关键词时显示）
4. **结构化 JSON 输出** — 默认折叠

## 项目结构

```
policy_agent/
├── app.py                    # Streamlit 主界面（完整重写）
├── requirements.txt
├── agent/
│   └── orchestrator.py       # Agent 编排：城市识别 + 多次 DID 调用
├── tools/
│   └── did_tool.py           # TWFE DID 回归（支持 city_filter 参数）
├── retrieval/
│   └── retrieval.py          # 关键词匹配知识检索
├── knowledge/
│   ├── policy_mechanism.md   # 综试区政策机制说明
│   └── did_methodology.md    # DID 方法论说明
└── data/
    └── sample_panel.csv      # 示例面板数据（10城市×7年）
```

## 数据说明

- **政策处理变量**（哪个城市、哪年设立综试区）：来自国务院历批批复文件，真实公开数据
- **结果变量** `online_retail_index_SAMPLE`：**模拟生成的示例数据**，不反映真实统计值
- 示例数据仅用于验证回归计算逻辑，分析结论不构成任何实质性政策判断
