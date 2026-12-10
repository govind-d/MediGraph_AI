"""Shared UI pieces: theme CSS, cards, badges, disclaimers, graph rendering."""
from __future__ import annotations

import html

import streamlit as st

from utils.config import DISCLAIMER, EMERGENCY_GUIDANCE
from utils.helpers import SEVERITY_COLOR, SEVERITY_ICON, SEVERITY_LABEL, SEVERITY_TIER

THEME_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
  :root {
    --mg-ink:        #0f2537;
    --mg-primary:    #0d6e8c;
    --mg-primary-dk: #0a5570;
    --mg-accent:     #12a3b4;
    --mg-mint:       #10b981;
    --mg-amber:      #f59e0b;
    --mg-rose:       #e11d48;
    --mg-muted:      #5c7383;
    --mg-line:       #e3eef3;
    --mg-line-soft:  #eef6f9;
    --mg-soft:       #f5fafc;
    --mg-shadow:     0 1px 2px rgba(15,37,55,.04), 0 8px 24px rgba(15,37,55,.06);
    --mg-shadow-lg:  0 2px 4px rgba(15,37,55,.04), 0 18px 44px rgba(15,37,55,.10);
    --mg-r:          16px;
  }
  /* ---------- canvas ---------- */
  html, body, .stApp {
    font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .stApp { background: #fbfdfe; color: var(--mg-ink); }
  header[data-testid="stHeader"] { background: transparent; height: 0; }
  #MainMenu, footer, [data-testid="stDecoration"] { display: none; }
  div.block-container { padding-top: 2.1rem; padding-bottom: 3rem; max-width: 1320px; }
  h1, h2, h3, h4 { color: var(--mg-ink); font-weight: 700; letter-spacing: -0.018em; }
  h2 { font-size: 1.35rem; margin-top: .4rem; }
  h3 { font-size: 1.12rem; }
  p, li, label, .stMarkdown { color: #26404f; }
  a { color: var(--mg-primary); text-decoration: none; }
  a:hover { text-decoration: underline; }
  hr { border-color: var(--mg-line); }
  /* ---------- sidebar ---------- */
  section[data-testid="stSidebar"] {
    background: linear-gradient(195deg, #0c4254 0%, #0d2d3f 58%, #0f2537 100%);
    border-right: none;
    box-shadow: 4px 0 28px rgba(15,37,55,.12);
  }
  section[data-testid="stSidebar"] * { color: #e4f2f6; }
  section[data-testid="stSidebar"] div.block-container { padding-top: 1.1rem; }
  section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,.11); margin: .85rem 0;
  }
  section[data-testid="stSidebar"] label {
    color: #9ec6d3 !important; font-size: .74rem !important; font-weight: 600;
    text-transform: uppercase; letter-spacing: .07em;
  }
  section[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div,
  section[data-testid="stSidebar"] [data-baseweb="select"] > div,
  section[data-testid="stSidebar"] [data-baseweb="input"],
  section[data-testid="stSidebar"] [data-baseweb="select"] div[role="combobox"] {
    background: rgba(255,255,255,.08) !important; border-color: rgba(255,255,255,.18) !important;
    border-radius: 11px;
  }
  section[data-testid="stSidebar"] [data-testid="stSelectbox"] *,
  section[data-testid="stSidebar"] [data-baseweb="select"] *,
  section[data-testid="stSidebar"] [data-baseweb="select"] input { color: #eaf6f9 !important; }
  section[data-testid="stSidebar"] [data-testid="stSelectbox"] input::placeholder { color: #8fb6c4 !important; }
  section[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #9ec6d3; }
  section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
  section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {
    color: #8fb6c4 !important; font-size: .76rem;
  }
  /* navigation rows */
  section[data-testid="stSidebar"] .stButton > button {
    background: transparent; border: 1px solid transparent; color: #cfe6ed;
    justify-content: flex-start; text-align: left; font-weight: 500;
    padding: .52rem .7rem; border-radius: 11px; box-shadow: none;
    transition: background .14s ease, color .14s ease, transform .14s ease;
  }
  section[data-testid="stSidebar"] .stButton > button[kind="secondary"],
  section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-secondary"] {
    background: transparent; color: #cfe6ed; border-color: transparent; box-shadow: none;
  }
  section[data-testid="stSidebar"] .stButton > button:hover,
  section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255,255,255,.09); color: #ffffff; border-color: transparent;
    transform: none;
  }
  section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(100deg, var(--mg-accent), #0d8ea0);
    color: #ffffff; font-weight: 650;
    box-shadow: 0 6px 18px rgba(18,163,180,.32);
  }
  .mg-brand { display: flex; align-items: center; gap: 11px; padding: 2px 2px 14px; }
  .mg-brand .mark {
    width: 40px; height: 40px; border-radius: 12px; flex: 0 0 40px;
    background: linear-gradient(135deg, var(--mg-accent), #0a7f93);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.16rem; box-shadow: 0 6px 16px rgba(18,163,180,.36);
  }
  .mg-brand .name { font-size: 1.07rem; font-weight: 750; color: #fff; line-height: 1.1; }
  .mg-brand .tag { font-size: .72rem; color: #8fb6c4; letter-spacing: .02em; }
  .mg-navlabel {
    font-size: .68rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
    color: #7ba7b7; margin: 6px 0 4px 4px;
  }
  .mg-sidecard {
    background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.1);
    border-radius: 13px; padding: 10px 12px; margin-bottom: 4px;
  }
  .mg-sidecard .who { font-size: .9rem; font-weight: 650; color: #fff; }
  .mg-sidecard .meta { font-size: .74rem; color: #9ec6d3; }
  .mg-chip {
    display: inline-flex; align-items: center; gap: 5px; font-size: .7rem; font-weight: 600;
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.12);
    color: #bfdde6; border-radius: 999px; padding: 3px 9px; margin: 4px 4px 0 0;
  }
  .mg-chip .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--mg-mint); }
  .mg-chip.local .dot { background: var(--mg-amber); }
  /* ---------- hero ---------- */
  .mg-hero {
    position: relative; overflow: hidden; color: #fff;
    background: linear-gradient(118deg, #0a5570 0%, #0d6e8c 46%, #12a3b4 100%);
    padding: 26px 30px; border-radius: 20px; margin-bottom: 20px;
    box-shadow: 0 14px 38px rgba(13,110,140,.26);
  }
  .mg-hero::after {
    content: ""; position: absolute; right: -60px; top: -90px; width: 290px; height: 290px;
    z-index: 0; pointer-events: none;
    border-radius: 50%; background: radial-gradient(circle, rgba(255,255,255,.17), transparent 68%);
  }
  .mg-hero > * { position: relative; z-index: 1; }
  .mg-hero .eyebrow {
    font-size: .7rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
    color: rgba(255,255,255,.76); margin-bottom: 7px;
  }
  .mg-hero h1 {
    color: #fff; margin: 0; font-size: 1.72rem; font-weight: 780; letter-spacing: -0.028em;
    display: flex; align-items: center; gap: 11px;
  }
  .mg-hero p, .mg-hero li, .mg-hero span { color: #ffffff; }
  .mg-hero p { margin: 7px 0 0; color: rgba(255,255,255,.93); font-size: .95rem; max-width: 70ch; }
  /* ---------- cards ---------- */
  .mg-card {
    background: #fff; border: 1px solid var(--mg-line); border-radius: var(--mg-r);
    padding: 18px 20px; margin-bottom: 14px; box-shadow: var(--mg-shadow);
    transition: box-shadow .18s ease, transform .18s ease, border-color .18s ease;
  }
  .mg-card:hover { box-shadow: var(--mg-shadow-lg); border-color: #cfe4ec; }
  .mg-card h4 {
    margin: 0 0 9px; color: var(--mg-ink); font-size: 1rem; font-weight: 700;
    display: flex; align-items: center; gap: 8px;
  }
  .mg-row {
    background: #fff; border: 1px solid var(--mg-line); border-radius: 13px;
    padding: 12px 15px; margin-bottom: 9px; box-shadow: 0 1px 2px rgba(15,37,55,.03);
    transition: border-color .16s ease, box-shadow .16s ease;
  }
  .mg-row:hover { border-color: #c9e0e9; box-shadow: var(--mg-shadow); }
  .mg-row .t { font-weight: 650; font-size: .95rem; color: var(--mg-ink); }
  .mg-row .s { font-size: .82rem; color: var(--mg-muted); margin-top: 3px; }
  /* ---------- metric tiles ---------- */
  .mg-metric {
    position: relative; overflow: hidden; background: #fff; height: 100%;
    border: 1px solid var(--mg-line); border-radius: var(--mg-r);
    padding: 16px 18px 15px; box-shadow: var(--mg-shadow);
    transition: transform .18s ease, box-shadow .18s ease;
  }
  .mg-metric:hover { transform: translateY(-2px); box-shadow: var(--mg-shadow-lg); }
  .mg-metric::before {
    content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px;
    background: linear-gradient(180deg, var(--mg-accent), var(--mg-primary));
  }
  .mg-metric.mint::before  { background: linear-gradient(180deg,#34d399,var(--mg-mint)); }
  .mg-metric.amber::before { background: linear-gradient(180deg,#fbbf24,var(--mg-amber)); }
  .mg-metric.rose::before  { background: linear-gradient(180deg,#fb7185,var(--mg-rose)); }
  .mg-metric .top {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
  }
  .mg-metric .label {
    color: var(--mg-muted); font-size: .73rem; font-weight: 650; text-transform: uppercase;
    letter-spacing: .07em;
  }
  .mg-metric .ico {
    font-size: .95rem; width: 28px; height: 28px; border-radius: 9px; flex: 0 0 28px;
    background: var(--mg-soft); display: flex; align-items: center; justify-content: center;
  }
  .mg-metric .value {
    color: var(--mg-ink); font-size: 2rem; font-weight: 780; line-height: 1.1; margin-top: 8px;
    letter-spacing: -0.03em;
  }
  .mg-metric .hint { color: var(--mg-muted); font-size: .79rem; margin-top: 5px; }
  /* ---------- section heading ---------- */
  .mg-sec { margin: 22px 0 12px; }
  .mg-sec .eyebrow {
    font-size: .68rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase;
    color: var(--mg-accent);
  }
  .mg-sec .title {
    font-size: 1.14rem; font-weight: 720; color: var(--mg-ink); letter-spacing: -0.02em;
    margin-top: 2px;
  }
  .mg-sec .sub { font-size: .84rem; color: var(--mg-muted); margin-top: 3px; }
  /* ---------- badges & pills ---------- */
  .mg-badge {
    display: inline-block; padding: 3px 11px; border-radius: 999px; font-size: .75rem;
    font-weight: 650; color: #fff; margin-right: 6px; letter-spacing: .005em;
  }
  .mg-pill {
    display: inline-block; padding: 3px 11px; border-radius: 999px; font-size: .75rem;
    background: var(--mg-soft); border: 1px solid var(--mg-line); color: var(--mg-muted);
    margin: 0 6px 6px 0; font-weight: 550;
  }
  /* ---------- findings ---------- */
  .mg-finding {
    background: #fff; border: 1px solid var(--mg-line); border-left: 5px solid var(--mg-accent);
    border-radius: 14px; padding: 15px 19px; margin-bottom: 12px; box-shadow: var(--mg-shadow);
    transition: box-shadow .18s ease;
  }
  .mg-finding:hover { box-shadow: var(--mg-shadow-lg); }
  .mg-finding h4 { margin: 8px 0 7px; font-size: 1.01rem; }
  .mg-finding p { margin: 5px 0; font-size: .9rem; color: #26404f; line-height: 1.55; }
  .mg-finding .src {
    font-size: .78rem; color: var(--mg-muted); margin-top: 9px;
    border-top: 1px dashed var(--mg-line); padding-top: 7px;
  }
  /* ---------- notices ---------- */
  .mg-disclaimer {
    background: linear-gradient(100deg,#fffaf0,#fff8ea); border: 1px solid #f3e0b8;
    border-left: 5px solid var(--mg-amber); border-radius: 13px; padding: 13px 17px;
    font-size: .86rem; color: #6b4e18; margin-bottom: 16px; line-height: 1.55;
  }
  .mg-emergency {
    background: linear-gradient(100deg,#fff5f6,#fdeeee); border: 1px solid #f6cdd3;
    border-left: 5px solid var(--mg-rose); border-radius: 13px; padding: 13px 17px;
    font-size: .86rem; color: #8a1f36; line-height: 1.55;
  }
  /* ---------- table ---------- */
  .mg-tablewrap {
    border: 1px solid var(--mg-line); border-radius: 14px; overflow: hidden;
    box-shadow: var(--mg-shadow); margin-bottom: 12px; background: #fff;
  }
  .mg-table { width: 100%; border-collapse: collapse; font-size: .86rem; }
  .mg-table th {
    background: var(--mg-soft); color: var(--mg-ink); text-align: left; padding: 10px 13px;
    border-bottom: 1px solid var(--mg-line); font-weight: 680; font-size: .76rem;
    text-transform: uppercase; letter-spacing: .05em; white-space: nowrap;
  }
  .mg-table td {
    padding: 11px 13px; border-bottom: 1px solid var(--mg-line-soft); vertical-align: top;
  }
  .mg-table tr:last-child td { border-bottom: none; }
  .mg-table tbody tr:hover td { background: #fafdfe; }
  .mg-missing { color: #b4701f; font-style: italic; }
  /* ---------- widgets ---------- */
  .stButton > button {
    border-radius: 11px; border: 1px solid var(--mg-accent); font-weight: 620;
    padding: .46rem 1.05rem; background: var(--mg-accent); color: #fff;
    box-shadow: 0 2px 8px rgba(18,163,180,.22);
    transition: background .15s ease, transform .15s ease, box-shadow .15s ease;
  }
  .stButton > button:hover {
    background: var(--mg-primary); border-color: var(--mg-primary); transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(13,110,140,.26);
  }
  .stButton > button[kind="secondary"] {
    background: #fff; color: var(--mg-primary); border-color: var(--mg-line);
    box-shadow: none;
  }
  .stButton > button[kind="secondary"]:hover {
    background: var(--mg-soft); border-color: var(--mg-accent); color: var(--mg-primary-dk);
  }
  .stDownloadButton > button {
    border-radius: 11px; font-weight: 620; background: #fff; color: var(--mg-primary);
    border: 1px solid var(--mg-line);
  }
  .stDownloadButton > button:hover { border-color: var(--mg-accent); background: var(--mg-soft); }
  div[data-testid="stForm"] {
    border: 1px solid var(--mg-line); border-radius: var(--mg-r); padding: 20px;
    background: #fff; box-shadow: var(--mg-shadow);
  }
  .stTextInput input, .stTextArea textarea, .stNumberInput input, .stDateInput input {
    border-radius: 11px !important; border-color: var(--mg-line) !important;
    background: #fff !important;
  }
  .stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--mg-accent) !important;
    box-shadow: 0 0 0 3px rgba(18,163,180,.14) !important;
  }
  div.block-container [data-baseweb="select"] > div {
    border-radius: 11px; border-color: var(--mg-line);
  }
  .stTabs [data-baseweb="tab-list"] {
    gap: 4px; border-bottom: 1px solid var(--mg-line); padding-bottom: 0;
  }
  .stTabs [data-baseweb="tab"] {
    height: 42px; padding: 0 16px; border-radius: 11px 11px 0 0; font-weight: 600;
    font-size: .9rem; color: var(--mg-muted); background: transparent;
  }
  .stTabs [aria-selected="true"] {
    color: var(--mg-primary) !important; background: var(--mg-soft);
  }
  .stTabs [data-baseweb="tab-highlight"] { background: var(--mg-accent); height: 3px; }
  div[data-testid="stExpander"] {
    border: 1px solid var(--mg-line); border-radius: 13px; box-shadow: var(--mg-shadow);
    background: #fff; overflow: hidden;
  }
  div[data-testid="stExpander"] summary { font-weight: 620; font-size: .92rem; }
  div[data-testid="stAlert"] { border-radius: 13px; border: none; }
  [data-testid="stChatMessage"] {
    background: #fff; border: 1px solid var(--mg-line); border-radius: 15px;
    box-shadow: var(--mg-shadow); padding: 12px 15px; margin-bottom: 9px;
  }
  [data-testid="stFileUploaderDropzone"] {
    border-radius: 14px; border: 1.6px dashed #bcd9e3; background: var(--mg-soft);
    transition: border-color .16s ease, background .16s ease;
  }
  [data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--mg-accent); background: #f0fafc;
  }
  div[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, var(--mg-accent), var(--mg-primary));
  }
  .stSlider [data-baseweb="slider"] div[role="slider"] { background: var(--mg-accent); }
  /* ---------- footer ---------- */
  .mg-foot {
    color: var(--mg-muted); font-size: .78rem; margin-top: 34px;
    border-top: 1px solid var(--mg-line); padding-top: 12px; line-height: 1.6;
  }
  /* ---------- motion ---------- */
  @keyframes mgFade { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
  .mg-hero, .mg-card, .mg-metric, .mg-finding, .mg-row { animation: mgFade .3s ease both; }
  @media (prefers-reduced-motion: reduce) {
    .mg-hero, .mg-card, .mg-metric, .mg-finding, .mg-row { animation: none; }
    .mg-card:hover, .mg-metric:hover, .stButton > button:hover { transform: none; }
  }
  /* ---------- small screens ---------- */
  @media (max-width: 820px) {
    div.block-container { padding-top: 1.3rem; padding-left: 1rem; padding-right: 1rem; }
    .mg-hero { padding: 19px 20px; border-radius: 17px; }
    .mg-hero h1 { font-size: 1.36rem; }
    .mg-metric .value { font-size: 1.6rem; }
    .mg-card { padding: 15px 16px; }
    .mg-table th, .mg-table td { padding: 9px 10px; }
  }
</style>
"""


def inject_css() -> None:
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def esc(value) -> str:
    return html.escape(str(value)) if value is not None else ""


def hero(title: str, subtitle: str = "", *, eyebrow: str = "", icon: str = "") -> None:
    """Gradient page header with an optional eyebrow label and icon."""
    bits = []
    if eyebrow:
        bits.append('<div class="eyebrow">%s</div>' % esc(eyebrow))
    heading = "%s %s" % (icon, esc(title)) if icon else esc(title)
    bits.append("<h1>%s</h1>" % heading)
    if subtitle:
        bits.append("<p>%s</p>" % esc(subtitle))
    st.markdown('<div class="mg-hero">%s</div>' % "".join(bits), unsafe_allow_html=True)


def section(title: str, subtitle: str = "", *, eyebrow: str = "") -> None:
    """Section heading used in place of st.subheader for a tighter look."""
    bits = []
    if eyebrow:
        bits.append('<div class="eyebrow">%s</div>' % esc(eyebrow))
    bits.append('<div class="title">%s</div>' % esc(title))
    if subtitle:
        bits.append('<div class="sub">%s</div>' % esc(subtitle))
    st.markdown('<div class="mg-sec">%s</div>' % "".join(bits), unsafe_allow_html=True)


def metric(label: str, value, hint: str = "", *, icon: str = "", tone: str = "") -> None:
    """Stat tile. `tone` is "", "mint", "amber" or "rose" for the accent bar."""
    tone_class = (" %s" % tone) if tone in ("mint", "amber", "rose") else ""
    icon_html = '<div class="ico">%s</div>' % icon if icon else ""
    st.markdown(
        '<div class="mg-metric%s"><div class="top"><div class="label">%s</div>%s</div>'
        '<div class="value">%s</div><div class="hint">%s</div></div>'
        % (tone_class, esc(label), icon_html, esc(value), esc(hint)),
        unsafe_allow_html=True,
    )


def row(title_html: str, sub_html: str = "") -> None:
    """Compact list row used for doses, prescriptions and reports."""
    sub = '<div class="s">%s</div>' % sub_html if sub_html else ""
    st.markdown('<div class="mg-row"><div class="t">%s</div>%s</div>' % (title_html, sub),
                unsafe_allow_html=True)


def severity_badge(severity: str, *, tier: bool = True) -> str:
    """Colour-coded badge, e.g. '🔴 High concern · Major'."""
    sev = str(severity or "none").lower()
    text = SEVERITY_LABEL.get(sev, sev)
    if tier and sev in ("high", "moderate", "informational"):
        text = "%s · %s" % (text, SEVERITY_TIER[sev])
    return '<span class="mg-badge" style="background:%s">%s %s</span>' % (
        SEVERITY_COLOR.get(sev, "#888"), SEVERITY_ICON.get(sev, ""), esc(text)
    )


def disclaimer_box() -> None:
    st.markdown('<div class="mg-disclaimer">⚕️ %s</div>'
                % DISCLAIMER.replace("**", ""), unsafe_allow_html=True)


def emergency_box() -> None:
    st.markdown('<div class="mg-emergency"><strong>Emergency guidance.</strong> %s</div>'
                % esc(EMERGENCY_GUIDANCE), unsafe_allow_html=True)


def card(title: str, body_html: str) -> None:
    st.markdown('<div class="mg-card"><h4>%s</h4>%s</div>' % (esc(title), body_html),
                unsafe_allow_html=True)


def finding_card(finding: dict) -> None:
    sev = str(finding.get("severity", "none")).lower()
    color = SEVERITY_COLOR.get(sev, "#888")
    if finding.get("type") == "allergy":
        heading = "%s — recorded allergy: %s" % (finding.get("medication"), finding.get("allergy"))
    elif finding.get("type") == "condition":
        heading = "%s — recorded condition: %s" % (finding.get("medication"), finding.get("condition"))
    elif finding.get("type") == "dose":
        heading = "%s — dosage check" % finding.get("medication")
    else:
        heading = "%s + %s" % (finding.get("drug_a"), finding.get("drug_b"))
    rows = []
    if finding.get("description"):
        rows.append("<p><strong>What it means:</strong> %s</p>" % esc(finding["description"]))
    if finding.get("mechanism"):
        rows.append("<p><strong>Why it happens:</strong> %s</p>" % esc(finding["mechanism"]))
    if finding.get("management"):
        rows.append("<p><strong>What is usually done:</strong> %s</p>" % esc(finding["management"]))
    if finding.get("evidence"):
        rows.append('<p class="src">Basis: %s</p>' % esc(finding["evidence"]))
    source = finding.get("source_name") or "not recorded"
    if finding.get("source_url"):
        source = '%s — <a href="%s" target="_blank">source</a>' % (esc(source), esc(finding["source_url"]))
    else:
        source = esc(source)
    st.markdown(
        '<div class="mg-finding" style="border-left-color:%s">%s<h4>%s</h4>%s'
        '<p class="src">Source: %s</p></div>'
        % (color, severity_badge(sev), esc(heading), "".join(rows), source),
        unsafe_allow_html=True,
    )


def parsed_table(items) -> None:
    """Render parsed medications, marking anything missing instead of guessing."""
    header = ["Medication", "Strength", "Dose", "Frequency", "Duration", "Route", "Instructions",
              "Confidence"]
    rows = []
    for item in items:
        cells = []
        for key in ("display_name", "strength", "dose", "frequency", "duration", "route",
                    "instructions"):
            value = item.get(key) or item.get("medication") if key == "display_name" else item.get(key)
            if value:
                cells.append(esc(value))
            else:
                cells.append('<span class="mg-missing">not stated — verify</span>')
        confidence = round(100 * float(item.get("confidence") or 0))
        bar_color = "#10b981" if confidence >= 80 else "#f59e0b" if confidence >= 55 else "#e11d48"
        cells.append(
            '<span style="display:inline-flex;align-items:center;gap:7px;white-space:nowrap">'
            '<span style="width:38px;height:6px;border-radius:999px;background:#eef6f9;'
            'display:inline-block;position:relative;overflow:hidden">'
            '<span style="position:absolute;inset:0;width:%d%%;background:%s"></span></span>'
            '<span style="font-weight:600;font-size:.82rem">%d%%</span></span>'
            % (confidence, bar_color, confidence)
        )
        rows.append("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in cells))
    st.markdown(
        '<div class="mg-tablewrap"><table class="mg-table"><thead><tr>%s</tr></thead>'
        '<tbody>%s</tbody></table></div>'
        % ("".join("<th>%s</th>" % h for h in header), "".join(rows)),
        unsafe_allow_html=True,
    )


def graph_figure(payload, height: int = 460):
    """Render the knowledge graph.

    Uses Plotly with a NetworkX spring layout when both are installed, and
    falls back to an SVG drawn on a circular layout otherwise.
    """
    nodes = payload.get("nodes", [])
    edges = payload.get("edges", [])
    if not nodes:
        st.info("No graph to display yet.")
        return
    positions = _layout(nodes, edges)
    try:
        import plotly.graph_objects as go  # type: ignore

        edge_x, edge_y = [], []
        danger_x, danger_y = [], []
        for edge in edges:
            if edge["source"] not in positions or edge["target"] not in positions:
                continue
            x0, y0 = positions[edge["source"]]
            x1, y1 = positions[edge["target"]]
            if edge.get("rel") in ("CONTRAINDICATED_WITH", "INTERACTS_WITH"):
                danger_x += [x0, x1, None]
                danger_y += [y0, y1, None]
            else:
                edge_x += [x0, x1, None]
                edge_y += [y0, y1, None]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=edge_x, y=edge_y, mode="lines",
                                 line=dict(color="#cfe0e8", width=1.3), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=danger_x, y=danger_y, mode="lines",
                                 line=dict(color="#f0a6b4", width=2.1, dash="dot"),
                                 hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=[positions[n["id"]][0] for n in nodes if n["id"] in positions],
            y=[positions[n["id"]][1] for n in nodes if n["id"] in positions],
            mode="markers+text",
            text=[n["name"] for n in nodes if n["id"] in positions],
            textposition="top center",
            textfont=dict(size=11, color="#0f2537", family="Inter, sans-serif"),
            marker=dict(size=[30 if n["label"] == "Patient" else 20 for n in nodes if n["id"] in positions],
                        color=[n.get("color", "#12a3b4") for n in nodes if n["id"] in positions],
                        line=dict(color="#ffffff", width=2.4),
                        opacity=0.97),
            hovertext=["%s: %s" % (n["label"], n["name"]) for n in nodes if n["id"] in positions],
            hoverinfo="text",
        ))
        xs = [positions[n["id"]][0] for n in nodes if n["id"] in positions] or [0]
        ys = [positions[n["id"]][1] for n in nodes if n["id"] in positions] or [0]
        padx = (max(xs) - min(xs)) * 0.22 + 0.15
        pady = (max(ys) - min(ys)) * 0.15 + 0.12
        fig.update_layout(showlegend=False, height=height, margin=dict(l=10, r=10, t=10, b=10),
                          xaxis=dict(visible=False, range=[min(xs) - padx, max(xs) + padx]),
                          yaxis=dict(visible=False, range=[min(ys) - pady, max(ys) + pady]),
                          plot_bgcolor="#ffffff", paper_bgcolor="#ffffff",
                          hoverlabel=dict(bgcolor="#0f2537", font=dict(color="#fff", size=12)))
        st.plotly_chart(fig, use_container_width=True)
        return
    except Exception:
        pass
    st.markdown(_svg_graph(nodes, edges, positions, height), unsafe_allow_html=True)


def _layout(nodes, edges):
    try:
        import networkx as nx  # type: ignore

        g = nx.Graph()
        for node in nodes:
            g.add_node(node["id"])
        for edge in edges:
            g.add_edge(edge["source"], edge["target"])
        pos = nx.spring_layout(g, seed=7, k=0.9)
        return {k: (float(v[0]), float(v[1])) for k, v in pos.items()}
    except Exception:
        import math

        n = max(len(nodes), 1)
        out = {}
        for i, node in enumerate(nodes):
            if node["label"] == "Patient":
                out[node["id"]] = (0.0, 0.0)
            else:
                angle = 2 * math.pi * i / n
                out[node["id"]] = (math.cos(angle), math.sin(angle))
        return out


def _svg_graph(nodes, edges, positions, height):
    width, pad = 760, 70
    xs = [p[0] for p in positions.values()] or [0]
    ys = [p[1] for p in positions.values()] or [0]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)

    def sx(x):
        return pad + (x - minx) / ((maxx - minx) or 1) * (width - 2 * pad)

    def sy(y):
        return pad + (y - miny) / ((maxy - miny) or 1) * (height - 2 * pad)

    parts = ['<svg viewBox="0 0 %d %d" width="100%%" style="background:#fff;border:1px solid '
             '#e3eef3;border-radius:14px">' % (width, height)]
    for edge in edges:
        if edge["source"] not in positions or edge["target"] not in positions:
            continue
        x1, y1 = positions[edge["source"]]
        x2, y2 = positions[edge["target"]]
        color = "#e11d48" if edge.get("rel") == "CONTRAINDICATED_WITH" else "#cfe0e8"
        parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.5"/>'
                     % (sx(x1), sy(y1), sx(x2), sy(y2), color))
    for node in nodes:
        if node["id"] not in positions:
            continue
        x, y = positions[node["id"]]
        r = 13 if node["label"] == "Patient" else 9
        parts.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="#fff" stroke-width="2.4"/>'
                     % (sx(x), sy(y), r, node.get("color", "#12a3b4")))
        parts.append('<text x="%.1f" y="%.1f" font-size="11" fill="#0f2537" text-anchor="middle">%s</text>'
                     % (sx(x), sy(y) - r - 5, esc(node["name"])[:26]))
    parts.append("</svg>")
    return "".join(parts)


def source_mode_pill(text: str) -> None:
    st.markdown('<span class="mg-pill">%s</span>' % esc(text), unsafe_allow_html=True)


def footer() -> None:
    st.markdown(
        '<div class="mg-foot">MediGraph AI — NLP + knowledge graph + RAG prescription '
        'intelligence. Educational prototype: always confirm with a licensed clinician. '
        'Results marked “local dataset” are simulated lookups, not live clinical data.</div>',
        unsafe_allow_html=True,
    )


def require_patient(patient) -> bool:
    if patient:
        return True
    st.warning("Create or select a patient profile first (Patient Profiles in the sidebar).")
    return False
