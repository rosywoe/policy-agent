"""
Policy Agent — Dark Theme UI
跨境电商综试区政策效应分析演示系统
"""

import sys
import json
from pathlib import Path

_PROJECT_ROOT = Path(__file__).parent.resolve()
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import streamlit as st
import plotly.graph_objects as go

from agent.orchestrator import run_agent

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Policy Agent · 跨境电商政策分析",
    page_icon="◎",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Dark theme CSS ────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
/* ── Global dark background ──────────────────── */
.stApp {
    background: #0D0D0D;
}
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {
    background: #0D0D0D !important;
}
[data-testid="stHeader"] {
    background: #0D0D0D !important;
    border-bottom: 1px solid #1A1A1A !important;
    box-shadow: none !important;
}
.main .block-container {
    background: #0D0D0D !important;
    padding: 2.5rem 3rem 6rem;
    max-width: 1100px;
}
/* ── Hide sidebar, toolbar, deploy ──────────── */
section[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
.stDeployButton {
    display: none !important;
}

/* ── Default text white on dark ──────────────── */
body, .stApp { color: #FFFFFF; }
.stApp p, .stApp li { color: #CCCCCC; }
label[data-testid="stWidgetLabel"] span { color: #666 !important; }

/* ── Preset question cards — radio widget ────── */
[data-testid="stRadio"] { margin-bottom: 0 !important; }
[data-testid="stRadio"] fieldset {
    border: none !important;
    padding: 0 !important;
    margin: 0 !important;
}
/* Hide widget label even if label_visibility=collapsed leaves it in DOM */
[data-testid="stRadio"] > div > label,
[data-testid="stWidgetLabel"] { display: none !important; }

/* Hide the actual radio circle */
[data-testid="stRadio"] [role="radiogroup"] input[type="radio"] {
    position: absolute !important;
    opacity: 0 !important;
    width: 0 !important;
    height: 0 !important;
    pointer-events: none !important;
}

/* Each option label = a dark card (unselected default) */
[data-testid="stRadio"] [role="radiogroup"] > label {
    display: flex !important;
    align-items: center !important;
    background: #1A1A1A !important;
    color: #FFFFFF !important;
    border: 1px solid #252525 !important;
    border-left: 4px solid #F4C2C2 !important;
    border-radius: 10px !important;
    padding: 11px 14px !important;
    margin-bottom: 8px !important;
    cursor: pointer !important;
    font-size: 0.87rem !important;
    line-height: 1.45 !important;
    transition: background 0.15s !important;
    user-select: none !important;
    -webkit-user-select: none !important;
}
[data-testid="stRadio"] [role="radiogroup"] > label:last-of-type {
    margin-bottom: 0 !important;
}
[data-testid="stRadio"] [role="radiogroup"] > label:hover {
    background: #242424 !important;
}

/* Hide the visual radio-circle indicator (first child div of each label) */
[data-testid="stRadio"] [role="radiogroup"] > label > div:first-child {
    display: none !important;
}

/* Text container (third child) — inherit color/bg from label */
[data-testid="stRadio"] [role="radiogroup"] > label > div:last-child,
[data-testid="stRadio"] [role="radiogroup"] > label > div:last-child > p,
[data-testid="stRadio"] [role="radiogroup"] > label > div:last-child span {
    background: transparent !important;
    color: inherit !important;
    font-size: 0.87rem !important;
    margin: 0 !important;
    padding: 0 !important;
    line-height: 1.45 !important;
}

/* ── SELECTED: :has() fallback for modern Chromium ── */
[data-testid="stRadio"] [role="radiogroup"] > label:has(input[type="radio"]:checked) {
    background: #FFFFFF !important;
    color: #111111 !important;
    border-color: #DDDDDD !important;
    border-left-color: #F4C2C2 !important;
}
/* Dynamic nth-child rule injected by Python (see below) takes precedence */

/* ── Run button — primary (pink) ─────────────── */
[data-testid="stBaseButton-primary"] {
    background: #F4C2C2 !important;
    color: #111111 !important;
    border: none !important;
    border-radius: 8px !important;
    width: 100% !important;
    padding: 0.68rem 2rem !important;
    font-size: 0.93rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em !important;
    transition: background 0.15s !important;
}
[data-testid="stBaseButton-primary"]:hover {
    background: #EBA8A8 !important;
    color: #111111 !important;
}
[data-testid="stBaseButton-primary"]:focus,
[data-testid="stBaseButton-primary"]:focus-visible {
    outline: none !important;
    box-shadow: none !important;
}

/* ── Text area ───────────────────────────────── */
.stTextArea > div > div > textarea {
    background: #1A1A1A !important;
    color: #FFFFFF !important;
    border: 1.5px solid #2A2A2A !important;
    border-radius: 10px !important;
    font-size: 0.92rem !important;
    caret-color: #F4C2C2 !important;
    resize: none !important;
}
.stTextArea > div > div > textarea:focus {
    border-color: #F4C2C2 !important;
    box-shadow: 0 0 0 2px rgba(244,194,194,0.12) !important;
    outline: none !important;
}
.stTextArea > div > div > textarea::placeholder {
    color: #444 !important;
}

/* ── Plotly chart card (dark) ────────────────── */
.stPlotlyChart > div {
    background: #1A1A1A !important;
    border: 1px solid #2A2A2A !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

/* ── Expander (dark) ─────────────────────────── */
details[data-testid="stExpander"] {
    background: #1A1A1A !important;
    border: 1px solid #2A2A2A !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}
details[data-testid="stExpander"] summary {
    color: #555 !important;
    font-size: 0.82rem !important;
    padding: 12px 16px !important;
    background: #1A1A1A !important;
}
details[data-testid="stExpander"] summary:hover { color: #AAAAAA !important; }
details[data-testid="stExpander"] > div > div { background: #1A1A1A !important; }

/* ── Code block (JSON) — light pink ──────────── */
/* Outer wrapper */
.stCode,
[data-testid="stCode"] {
    background: #F8E0E0 !important;
    border-radius: 8px !important;
    overflow: hidden !important;
}
/* Inner <pre> has no data-testid — target as descendant */
[data-testid="stCode"] pre,
[data-testid="stCode"] pre > div {
    background: #F8E0E0 !important;
}
/* Code text */
[data-testid="stCode"] code {
    background: transparent !important;
    color: #3A1010 !important;
}

/* ── Alert ───────────────────────────────────── */
.stAlert { border-radius: 8px !important; font-size: 0.85rem !important; }

/* ── Spinner ─────────────────────────────────── */
.stSpinner > div { border-top-color: #F4C2C2 !important; }

/* ── Divider ─────────────────────────────────── */
hr { border-color: #1E1E1E !important; margin: 2rem 0 !important; }

/* ── Run button text ─────────────────────────── */
[data-testid="stBaseButton-primary"] p,
[data-testid="stBaseButton-primary"] span {
    user-select: none !important;
    -webkit-user-select: none !important;
    background: transparent !important;
    color: inherit !important;
}

/* ── Streamlit header top bar ────────────────── */
[data-testid="stHeader"] { height: 0 !important; min-height: 0 !important; }
[data-testid="stAppViewBlockContainer"] { padding-top: 0 !important; }

/* ── Scrollbar ───────────────────────────────── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #0D0D0D; }
::-webkit-scrollbar-thumb { background: #2A2A2A; border-radius: 2px; }
::-webkit-scrollbar-thumb:hover { background: #F4C2C2; }
</style>
""",
    unsafe_allow_html=True,
)

# ── Session state ─────────────────────────────────────────────────────────────
_DEFAULTS = {
    "query_text": "",
    "auto_run": False,
    "result": None,
    "selected_preset": None,   # int or None — index of currently selected preset
    "_radio_prev": None,       # tracks last processed radio selection for change detection
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

PRESET_QUESTIONS = [
    "跨境电商综试区政策整体上有没有显著效果？",
    "深圳作为第二批试点城市，政策效应有多大？",
    "杭州（第一批）和第二批试点相比，谁的效果更强？",
    "广州和苏州的政策效应有什么差别？",
]


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
<div style="padding:3rem 0 2.5rem;border-bottom:1px solid #1A1A1A;margin-bottom:2.5rem;">
  <div style="font-size:2.2rem;font-weight:700;color:#FFFFFF;
              letter-spacing:-0.03em;margin-bottom:8px;">◎ Policy Agent</div>
  <div style="font-size:0.92rem;color:#555;letter-spacing:0.01em;">
    跨境电商综试区政策效应分析演示 &nbsp;·&nbsp;
    双重差分（TWFE DID）&nbsp;·&nbsp; 示例数据
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Two-column landing layout ─────────────────────────────────────────────────
col_left, col_right = st.columns([4, 6], gap="large")

# ── LEFT: Preset questions (radio widget styled as cards) ─────────────────────
with col_left:
    st.markdown(
        '<div style="font-size:0.65rem;font-weight:700;letter-spacing:0.1em;'
        'text-transform:uppercase;color:#444;margin-bottom:12px;">预设研究问题</div>',
        unsafe_allow_html=True,
    )

    # Restore previously selected index so selection persists across reruns
    _prev_idx = st.session_state["selected_preset"]
    selected_q = st.radio(
        "预设研究问题",
        options=PRESET_QUESTIONS,
        index=_prev_idx,   # None = no selection; int = restore last selection
        key="preset_radio",
        label_visibility="collapsed",
    )

    # Detect a NEW selection and trigger auto-run
    if selected_q and selected_q != st.session_state["_radio_prev"]:
        st.session_state["_radio_prev"] = selected_q
        st.session_state["query_text"] = selected_q
        st.session_state["selected_preset"] = PRESET_QUESTIONS.index(selected_q)
        st.session_state["auto_run"] = True

    # Inject dynamic CSS: highlight the currently selected card as white/black.
    # :has() may not always fire reliably; nth-child from Python is a sure bet.
    _sel = st.session_state["selected_preset"]
    if _sel is not None:
        _n = _sel + 1  # CSS nth-child is 1-indexed
        st.markdown(
            f"""<style>
[data-testid="stRadio"] [role="radiogroup"] > label:nth-child({_n}) {{
    background: #FFFFFF !important;
    color: #111111 !important;
    border-color: #DDDDDD !important;
    border-left-color: #F4C2C2 !important;
}}
[data-testid="stRadio"] [role="radiogroup"] > label:nth-child({_n}) > div,
[data-testid="stRadio"] [role="radiogroup"] > label:nth-child({_n}) > div > p,
[data-testid="stRadio"] [role="radiogroup"] > label:nth-child({_n}) span {{
    color: #111111 !important;
}}
[data-testid="stRadio"] [role="radiogroup"] > label:nth-child({_n}):hover {{
    background: #F0F0F0 !important;
}}
</style>""",
            unsafe_allow_html=True,
        )

# ── RIGHT: Input + button + hints ────────────────────────────────────────────
with col_right:
    st.markdown(
        '<div style="font-size:0.65rem;font-weight:700;letter-spacing:0.1em;'
        'text-transform:uppercase;color:#444;margin-bottom:16px;">自定义研究问题</div>',
        unsafe_allow_html=True,
    )

    query = st.text_area(
        "研究问题输入",
        key="query_text",
        height=96,
        placeholder="输入研究问题，或从左侧点击预设问题自动填入…",
        label_visibility="collapsed",
    )

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    run_clicked = st.button("运行 Agent 分析 →", type="primary", key="run_btn")

    st.markdown(
        """
<div style="margin-top:22px;display:flex;flex-direction:column;gap:11px;">
  <div style="display:flex;align-items:center;gap:12px;">
    <span style="font-size:1.1rem;width:22px;text-align:center;">🔍</span>
    <span style="font-size:0.83rem;color:#555;">
      <span style="color:#888;">检索知识库</span> — 政策机制 &amp; DID 方法论，关键词匹配最相关段落
    </span>
  </div>
  <div style="display:flex;align-items:center;gap:12px;">
    <span style="font-size:1.1rem;width:22px;text-align:center;">📊</span>
    <span style="font-size:0.83rem;color:#555;">
      <span style="color:#888;">DID 双向固定效应回归</span> — 自动识别城市、筛选子集，不同问题算出不同 β
    </span>
  </div>
  <div style="display:flex;align-items:center;gap:12px;">
    <span style="font-size:1.1rem;width:22px;text-align:center;">📋</span>
    <span style="font-size:0.83rem;color:#555;">
      <span style="color:#888;">结构化输出</span> — Workflow Trace + 知识片段 + 回归结果 + JSON
    </span>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

# ── Run agent ─────────────────────────────────────────────────────────────────
if run_clicked or st.session_state["auto_run"]:
    st.session_state["auto_run"] = False
    q = st.session_state["query_text"].strip()
    if q:
        with st.spinner("Agent 正在运行…"):
            st.session_state["result"] = run_agent(q)
    else:
        st.warning("请先输入或选择一个研究问题。")


# ── Display helpers ───────────────────────────────────────────────────────────

def _dark_card(content: str, label: str = "", padding: str = "20px 24px") -> str:
    header = (
        f'<div style="font-size:0.65rem;font-weight:700;letter-spacing:0.1em;'
        f'text-transform:uppercase;color:#444;margin-bottom:14px;">{label}</div>'
        if label
        else ""
    )
    return (
        f'<div style="background:#1A1A1A;border:1px solid #242424;border-radius:12px;'
        f'padding:{padding};margin-bottom:16px;">{header}{content}</div>'
    )


def _workflow_trace_html(steps: list) -> str:
    n = len(steps)
    nodes = ""
    for i, step in enumerate(steps):
        parts = step.split("：", 1)
        num_label = parts[0].replace("步骤 ", "").strip() if len(parts) == 2 else str(i + 1)
        desc = parts[1] if len(parts) == 2 else step
        desc_short = desc[:24] + "…" if len(desc) > 24 else desc

        left_line = (
            '<div style="flex:1;height:2px;background:#F4C2C2;opacity:0.5;"></div>'
            if i > 0
            else '<div style="flex:1;"></div>'
        )
        right_line = (
            '<div style="flex:1;height:2px;background:#F4C2C2;opacity:0.5;"></div>'
            if i < n - 1
            else '<div style="flex:1;"></div>'
        )

        nodes += (
            f'<div style="display:flex;flex-direction:column;align-items:center;'
            f'min-width:90px;max-width:140px;flex:1;">'
            f'<div style="display:flex;align-items:center;width:100%;">'
            f"{left_line}"
            f'<div style="width:10px;height:10px;border-radius:50%;'
            f'background:#F4C2C2;flex-shrink:0;box-shadow:0 0 6px rgba(244,194,194,0.4);"></div>'
            f"{right_line}"
            f'</div>'
            f'<div style="font-size:0.62rem;color:#F4C2C2;font-weight:700;'
            f'text-align:center;margin-top:7px;">{num_label}</div>'
            f'<div style="font-size:0.68rem;color:#555;text-align:center;'
            f'margin-top:3px;line-height:1.3;padding:0 3px;">{desc_short}</div>'
            f'</div>'
        )

    inner = (
        f'<div style="display:flex;align-items:flex-start;overflow-x:auto;'
        f'padding-bottom:4px;gap:0;">{nodes}</div>'
    )
    return _dark_card(inner, "Workflow Trace")


def _knowledge_html(retrieved: dict) -> str:
    chunks = retrieved.get("all_results", [])
    if not chunks:
        chunks = [
            {
                "content": retrieved["content"],
                "source": retrieved["source"],
                "score": retrieved["match_score"],
            }
        ]
    body = ""
    for chunk in chunks:
        preview = chunk["content"][:420] + ("…" if len(chunk["content"]) > 420 else "")
        body += (
            f'<div style="border-left:2px solid #F4C2C2;padding:10px 14px;'
            f'margin-bottom:10px;background:#141414;border-radius:0 8px 8px 0;">'
            f'<div style="font-size:0.86rem;line-height:1.75;color:#BBBBBB;">{preview}</div>'
            f'<div style="margin-top:8px;display:flex;align-items:center;gap:8px;">'
            f'<span style="font-size:0.68rem;background:#2A1515;color:#F4C2C2;'
            f'border-radius:4px;padding:2px 8px;font-weight:700;">{chunk["source"]}</span>'
            f'<span style="font-size:0.68rem;color:#3A3A3A;">匹配分 {chunk["score"]}</span>'
            f'</div></div>'
        )
    return _dark_card(body, "检索到的知识片段")


def _sig_badge_dark(sig: bool) -> str:
    if sig:
        return (
            '<span style="font-size:0.7rem;font-weight:600;border-radius:5px;'
            'padding:4px 10px;background:#0D1F14;color:#4ADE80;">统计显著 p&lt;0.05</span>'
        )
    return (
        '<span style="font-size:0.7rem;font-weight:600;border-radius:5px;'
        'padding:4px 10px;background:#1F0D0D;color:#F87171;">未显著 p≥0.05</span>'
    )


def _make_chart(did_results: list) -> go.Figure:
    labels = [r["label"] for r in did_results]
    betas = [r["beta_ATT"] for r in did_results]
    err_plus = [r["ci_95"][1] - r["beta_ATT"] for r in did_results]
    err_minus = [r["beta_ATT"] - r["ci_95"][0] for r in did_results]
    colors = ["#F4C2C2" if r["significant_at_5pct"] else "#2E2E2E" for r in did_results]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=labels,
            y=betas,
            error_y=dict(
                type="data",
                array=err_plus,
                arrayminus=err_minus,
                visible=True,
                color="#FFFFFF",
                thickness=2,
                width=10,
            ),
            marker_color=colors,
            marker_line=dict(color="#2A2A2A", width=1),
            width=0.35 if len(labels) == 1 else 0.48,
            hovertemplate="<b>%{x}</b><br>β = %{y:.4f}<extra></extra>",
        )
    )
    fig.add_hline(y=0, line_dash="dot", line_color="#333", line_width=1.5)
    fig.update_layout(
        height=260,
        margin=dict(l=10, r=10, t=20, b=10),
        plot_bgcolor="#1A1A1A",
        paper_bgcolor="#1A1A1A",
        yaxis=dict(
            title="β (ATT 估计值)",
            title_font=dict(size=11, color="#555"),
            gridcolor="#222",
            zerolinecolor="#333",
            tickfont=dict(size=11, color="#666"),
        ),
        xaxis=dict(gridcolor="#222", tickfont=dict(size=12, color="#FFFFFF")),
        showlegend=False,
        font=dict(
            family="-apple-system,'PingFang SC','Hiragino Sans GB',sans-serif",
            color="#FFFFFF",
        ),
    )
    return fig


def display_result(result: dict):
    st.markdown("---")

    # ── 1. Workflow Trace ─────────────────────────────────────────────────────
    st.markdown(
        _workflow_trace_html(result.get("workflow_trace", [])),
        unsafe_allow_html=True,
    )

    # ── 2. Retrieved Knowledge ────────────────────────────────────────────────
    st.markdown(
        _knowledge_html(result["retrieved_knowledge"]),
        unsafe_allow_html=True,
    )

    # ── 3. DID Results (conditional on needs_did) ─────────────────────────────
    if result.get("needs_did") and result.get("did_results"):
        did_results = result["did_results"]
        is_cmp = len(did_results) >= 2

        st.markdown(
            '<div style="font-size:0.65rem;font-weight:700;letter-spacing:0.1em;'
            'text-transform:uppercase;color:#444;margin-bottom:14px;">DID 回归结果</div>',
            unsafe_allow_html=True,
        )

        if is_cmp:
            cols = st.columns(len(did_results), gap="medium")
            for col, r in zip(cols, did_results):
                with col:
                    st.markdown(
                        f'<div style="background:#1A1A1A;border:1px solid #242424;'
                        f'border-radius:12px;padding:20px;text-align:center;">'
                        f'<div style="font-size:0.82rem;color:#666;font-weight:500;'
                        f'margin-bottom:10px;">{r["label"]}</div>'
                        f'<div style="font-size:2rem;font-weight:700;color:#FFFFFF;'
                        f'letter-spacing:-0.02em;">β = {r["beta_ATT"]}</div>'
                        f'<div style="font-size:0.74rem;color:#3A3A3A;margin-top:6px;">'
                        f'N = {r["n_obs"]} &nbsp;|&nbsp; SE = {r["std_error"]}</div>'
                        f'<div style="margin-top:12px;">{_sig_badge_dark(r["significant_at_5pct"])}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
            # Comparison conclusion
            if len(did_results) == 2:
                a, b = did_results
                winner = a if a["beta_ATT"] >= b["beta_ATT"] else b
                loser = b if a["beta_ATT"] >= b["beta_ATT"] else a
                cmp_txt = (
                    f'「{winner["label"]}」政策效应更强 (β = {winner["beta_ATT"]})'
                    f' vs 「{loser["label"]}」(β = {loser["beta_ATT"]})'
                )
                st.markdown(
                    f'<div style="background:#111;border:1px solid #1E1E1E;border-radius:8px;'
                    f'padding:10px 16px;margin:12px 0;font-size:0.84rem;color:#888;">'
                    f'<span style="color:#F4C2C2;">◆</span>&nbsp; {cmp_txt}</div>',
                    unsafe_allow_html=True,
                )
        else:
            r = did_results[0]
            st.markdown(
                f'<div style="background:#1A1A1A;border:1px solid #242424;border-radius:12px;'
                f'padding:22px 26px;margin-bottom:12px;">'
                f'<div style="display:flex;align-items:center;gap:28px;flex-wrap:wrap;">'
                f'<div>'
                f'<div style="font-size:2.4rem;font-weight:700;color:#FFFFFF;'
                f'letter-spacing:-0.03em;font-variant-numeric:tabular-nums;">β = {r["beta_ATT"]}</div>'
                f'<div style="font-size:0.76rem;color:#444;margin-top:6px;">'
                f'ATT 估计值 · {r["label"]} · N = {r["n_obs"]}</div>'
                f'</div>'
                f'<div style="display:flex;flex-direction:column;gap:8px;">'
                f'{_sig_badge_dark(r["significant_at_5pct"])}'
                f'<span style="font-size:0.79rem;color:#3A3A3A;">'
                f'SE = {r["std_error"]} &nbsp;|&nbsp; '
                f'95% CI [{r["ci_95"][0]}, {r["ci_95"][1]}]</span>'
                f'</div></div></div>',
                unsafe_allow_html=True,
            )

        # Error-bar chart
        st.plotly_chart(
            _make_chart(did_results),
            use_container_width=True,
            config={"displayModeBar": False},
        )

        # Plain-language interpretation
        interp_body = ""
        for r in did_results:
            prefix = f'<span style="color:#F4C2C2;font-weight:600;">{r["label"]}</span>：' if is_cmp else ""
            interp_body += (
                f'<div style="border-left:1px solid #2A2A2A;padding:8px 14px;'
                f'margin-bottom:8px;font-size:0.86rem;line-height:1.75;color:#888;">'
                f"{prefix}{r['interpretation']}</div>"
            )
        st.markdown(_dark_card(interp_body, "大白话解读"), unsafe_allow_html=True)

    elif not result.get("needs_did"):
        st.markdown(
            _dark_card(
                '<div style="font-size:0.87rem;color:#444;line-height:1.7;">'
                "当前问题不含效应/影响/显著等因果关键词，"
                "Agent 判断无需运行 DID 回归，仅呈现知识检索结果。"
                "</div>",
                "DID 回归结果",
            ),
            unsafe_allow_html=True,
        )

    # ── Disclaimer ────────────────────────────────────────────────────────────
    st.markdown(
        f'<div style="font-size:0.74rem;color:#2E2E2E;border:1px solid #1A1A1A;'
        f'border-radius:8px;padding:12px 16px;margin:12px 0;line-height:1.7;">'
        f'{result.get("disclaimer","").replace(chr(10),"<br>")}</div>',
        unsafe_allow_html=True,
    )

    # ── 4. Structured JSON ────────────────────────────────────────────────────
    with st.expander("结构化 JSON 输出 — 点击展开", expanded=False):
        display_data = {
            "query": result["query"],
            "needs_did": result["needs_did"],
            "city_groups": result["city_groups"],
            "did_results": result["did_results"],
            "retrieved_knowledge": {
                "source": result["retrieved_knowledge"]["source"],
                "match_score": result["retrieved_knowledge"]["match_score"],
                "content_preview": result["retrieved_knowledge"]["content"][:200] + "…",
            },
            "workflow_trace": result["workflow_trace"],
        }
        st.code(json.dumps(display_data, ensure_ascii=False, indent=2), language="json")


# ── Render results or empty-state hint ───────────────────────────────────────
if st.session_state["result"]:
    display_result(st.session_state["result"])
else:
    st.markdown(
        '<div style="text-align:center;padding:2.5rem 0 1rem;">'
        '<div style="font-size:0.8rem;color:#2A2A2A;">'
        "← 点击左侧预设问题或在上方输入框输入问题后运行"
        "</div></div>",
        unsafe_allow_html=True,
    )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    '<div style="text-align:center;padding:2rem 0 0.5rem;font-size:0.7rem;color:#222;">'
    "Policy Agent Demo &nbsp;·&nbsp; 示例数据，不构成政策建议 &nbsp;·&nbsp; TWFE DID"
    "</div>",
    unsafe_allow_html=True,
)
