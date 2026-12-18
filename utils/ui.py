"""Shared Streamlit UI helpers & centralized Burgundy + Blush Minimal & Premium design system."""

from __future__ import annotations

from pathlib import Path
import html
from typing import Any

import streamlit as st

from utils.analysis import enrich_student_data
from utils.data_loader import load_and_clean_survey

STYLE_PATH = Path(__file__).resolve().parent.parent / "assets" / "style.css"

BURGUNDY_THEME: dict[str, str] = {
    "name": "burgundy_blush_minimal",
    "bg": "#FCF9F8",
    "sidebar_bg": "#FCF9F8",
    "card_bg": "#FFFFFF",
    "card_alt": "#FAF0F1",
    "primary": "#632C43",
    "secondary": "#7B3854",
    "rose": "#A64D68",
    "soft_rose": "#C77C91",
    "blush": "#E8B9C6",
    "pale_blush": "#FAF0F1",
    "champagne": "#D9AE75",
    "peach": "#A64D68",
    "soft_peach": "#FAF0F1",
    "text": "#35242B",
    "text_muted": "#806D73",
    "border": "#EBDDE1",
    "pink_border": "#EBDDE1",
    "input_bg": "#FFFFFF",
    "badge_bg": "#FAF0F1",
    "badge_text": "#632C43",
    "chart_grid": "#F2E7EA",
    "bar_mid": "#A64D68",
    "bar_light": "#E8B9C6",
    "green_text": "#27865C",
    "warning_text": "#D9AE75",
    "error_text": "#A64D68",
    "info_text": "#7B3854",
    "gap_text": "#A64D68",
    "hero_grad": "linear-gradient(135deg, #FFFFFF 0%, #FAF0F1 100%)",
}
CORAL_THEME = BURGUNDY_THEME


def get_theme() -> dict[str, str]:
    """Return the single fixed Burgundy + Blush Minimal & Premium design tokens."""
    return BURGUNDY_THEME


def _build_theme_css(t: dict[str, str]) -> str:
    """Generate centralized CSS variables, typography, cards, buttons & inputs."""
    return f"""
:root {{
    --sm-bg: {t["bg"]};
    --sm-sidebar: {t["sidebar_bg"]};
    --sm-card: {t["card_bg"]};
    --sm-card-alt: {t["card_alt"]};
    --sm-primary: {t["primary"]};
    --sm-secondary: {t["secondary"]};
    --sm-peach: {t["peach"]};
    --sm-soft-peach: {t["soft_peach"]};
    --sm-text: {t["text"]};
    --sm-text-muted: {t["text_muted"]};
    --sm-border: {t["border"]};
    --sm-pink-border: {t["pink_border"]};
    --sm-input-bg: {t["input_bg"]};
    --sm-badge-bg: {t["badge_bg"]};
    --sm-badge-text: {t["badge_text"]};
}}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    font-family: "Inter", "Rubik", "Segoe UI", system-ui, -apple-system, sans-serif !important;
    background-color: {t["bg"]} !important;
    color: {t["text"]} !important;
}}

[data-testid="stHeader"] {{
    background-color: {t["bg"]} !important;
    border-bottom: 1px solid {t["border"]} !important;
}}

/* Sidebar — Clean Cream Background, Burgundy Text, Coral Active Highlight */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {{
    background-color: {t["sidebar_bg"]} !important;
    border-right: 1px solid {t["border"]} !important;
    color: {t["secondary"]} !important;
}}

[data-testid="stSidebarNav"] a,
[data-testid="stSidebarNav"] span,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {{
    color: {t["secondary"]} !important;
    font-size: 0.92rem !important;
}}

[data-testid="stSidebarNav"] a[aria-current="page"] {{
    background-color: {t["soft_peach"]} !important;
    border-left: 3px solid {t["primary"]} !important;
    border-radius: 10px !important;
}}

[data-testid="stSidebarNav"] a[aria-current="page"] span {{
    color: {t["primary"]} !important;
    font-weight: 700 !important;
}}

[data-testid="stSidebarNav"] a:hover {{
    background-color: #FAF0F1 !important;
    border-radius: 10px !important;
}}

/* Consistent Typography Hierarchy */
h1, .pink-header-title, .skillmap-header-title {{
    font-size: 1.95rem !important;
    font-weight: 800 !important;
    line-height: 1.2 !important;
    color: {t["secondary"]} !important;
}}

h2, h3 {{
    font-size: 1.38rem !important;
    font-weight: 700 !important;
    line-height: 1.28 !important;
    color: {t["secondary"]} !important;
}}

h4, h5, h6 {{
    font-size: 1.08rem !important;
    font-weight: 700 !important;
    line-height: 1.35 !important;
    color: {t["secondary"]} !important;
}}

.stMarkdown p, .stMarkdown li {{
    font-size: 0.94rem !important;
    line-height: 1.55 !important;
    color: {t["text"]} !important;
}}

label {{
    font-size: 0.875rem !important;
    font-weight: 600 !important;
    color: {t["text"]} !important;
}}

[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{
    font-size: 0.8rem !important;
    color: {t["text_muted"]} !important;
}}

/* Page Headers */
.pink-header, .skillmap-header {{
    background: {t["hero_grad"]} !important;
    border: 1px solid {t["border"]} !important;
    border-left: 5px solid {t["primary"]} !important;
    border-radius: 14px !important;
    padding: 1.25rem 1.5rem !important;
    margin-bottom: 1rem !important;
    box-shadow: 0 2px 8px rgba(100, 43, 58, 0.04);
}}

.pink-header-eyebrow, .skillmap-header-eyebrow {{
    font-size: 0.78rem !important;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: {t["primary"]} !important;
    font-weight: 700 !important;
    margin-bottom: 0.2rem;
}}

.pink-header-subtitle, .skillmap-header-subtitle {{
    font-size: 0.94rem !important;
    color: {t["text_muted"]} !important;
    margin: 0.25rem 0 0 0 !important;
}}

/* Unified Card Design System (14px radius, white bg, subtle warm border) */
.pink-card, .kpi-card, .insight-card, .pink-kpi,
[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: {t["card_bg"]} !important;
    border: 1px solid {t["border"]} !important;
    border-radius: 14px !important;
    color: {t["text"]} !important;
    box-shadow: 0 2px 10px rgba(99, 44, 67, 0.05);
    transition: box-shadow 0.2s ease, border-color 0.2s ease;
}}

.pink-card:hover, .kpi-card:hover, .insight-card:hover, .pink-kpi:hover {{
    box-shadow: 0 4px 16px rgba(99, 44, 67, 0.08);
    border-color: {t["blush"]} !important;
}}

.pink-kpi {{
    border: 1px solid {t["border"]} !important;
    border-top: 3px solid {t["primary"]} !important;
    padding: 1rem 1.1rem !important;
}}

.pink-kpi-label, .kpi-label {{
    font-size: 0.78rem !important;
    color: {t["text_muted"]} !important;
}}

.pink-kpi-value, .kpi-value {{
    font-size: 1.65rem !important;
    font-weight: 800 !important;
    color: {t["secondary"]} !important;
}}

.pink-kpi-sub, .kpi-delta {{
    font-size: 0.8rem !important;
    color: {t["text_muted"]} !important;
}}

.pink-badge {{
    background-color: {t["soft_peach"]} !important;
    color: {t["secondary"]} !important;
    border: 1px solid {t["border"]} !important;
    border-radius: 999px !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
}}

.sidebar-footer-card {{
    background-color: {t["card_bg"]} !important;
    border: 1px solid {t["border"]} !important;
    border-radius: 12px !important;
}}

.sidebar-footer-title {{
    color: {t["secondary"]} !important;
}}

.sidebar-footer-sub {{
    color: {t["text_muted"]} !important;
}}

/* Standardized Inputs & Forms */
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-baseweb="select"] > div,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input {{
    background-color: {t["input_bg"]} !important;
    color: {t["text"]} !important;
    border-color: {t["border"]} !important;
    border-radius: 10px !important;
    font-size: 0.92rem !important;
}}

[data-baseweb="input"]:focus-within,
[data-baseweb="textarea"]:focus-within,
[data-baseweb="select"] > div:focus-within {{
    border-color: {t["primary"]} !important;
}}

[data-baseweb="select"] span,
[data-baseweb="select"] svg {{
    color: {t["text"]} !important;
    fill: {t["text"]} !important;
}}

[data-baseweb="popover"], [data-baseweb="menu"], ul[role="listbox"] {{
    background-color: {t["card_bg"]} !important;
    color: {t["text"]} !important;
    border: 1px solid {t["border"]} !important;
    border-radius: 10px !important;
}}

ul[role="listbox"] li:hover {{
    background-color: {t["soft_peach"]} !important;
}}

[data-baseweb="tag"] {{
    background-color: {t["soft_peach"]} !important;
    color: {t["secondary"]} !important;
}}

/* Consistent Buttons */
.stButton > button,
.stDownloadButton > button,
.stLinkButton > a {{
    min-height: 2.5rem !important;
    border-radius: 10px !important;
    font-size: 0.9rem !important;
    font-weight: 600 !important;
}}

.stButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"],
.stLinkButton > a[kind="primary"] {{
    background-color: {t["primary"]} !important;
    border-color: {t["primary"]} !important;
    color: #FFFFFF !important;
}}

.stButton > button[kind="primary"]:hover,
.stLinkButton > a[kind="primary"]:hover {{
    background-color: {t["secondary"]} !important;
    border-color: {t["secondary"]} !important;
}}

.stButton > button[kind="secondary"],
.stDownloadButton > button,
.stLinkButton > a[kind="secondary"] {{
    background-color: {t["card_bg"]} !important;
    border: 1px solid {t["primary"]} !important;
    color: {t["secondary"]} !important;
}}

.stButton > button[kind="secondary"]:hover,
.stDownloadButton > button:hover,
.stLinkButton > a[kind="secondary"]:hover {{
    background-color: {t["soft_peach"]} !important;
    border-color: {t["primary"]} !important;
}}

/* Expanders, Tabs, Dataframes, Forms, Uploader */
[data-testid="stExpander"] {{
    background-color: {t["card_bg"]} !important;
    border: 1px solid {t["border"]} !important;
    border-radius: 12px !important;
}}

[data-baseweb="tab"] {{
    color: {t["text_muted"]} !important;
    font-size: 0.92rem !important;
}}

[data-baseweb="tab"][aria-selected="true"] {{
    color: {t["primary"]} !important;
    font-weight: 700 !important;
}}

[data-testid="stMetricValue"] {{
    color: {t["secondary"]} !important;
}}

[data-testid="stMetricLabel"] {{
    color: {t["text_muted"]} !important;
}}

[data-testid="stAlert"] {{
    background-color: {t["soft_peach"]} !important;
    border-color: {t["peach"]} !important;
    color: {t["secondary"]} !important;
    border-radius: 12px !important;
}}

[data-testid="stForm"] {{
    background-color: {t["card_bg"]} !important;
    border-color: {t["border"]} !important;
    border-radius: 14px !important;
}}

[data-testid="stFileUploaderDropzone"] {{
    background-color: {t["card_bg"]} !important;
    border: 1.5px dashed {t["primary"]} !important;
    border-radius: 12px !important;
    color: {t["text"]} !important;
}}

[data-testid="stFileUploaderDropzone"] button {{
    background-color: {t["card_bg"]} !important;
    color: {t["secondary"]} !important;
    border: 1px solid {t["primary"]} !important;
}}

.jobs-hero-banner {{
    background: linear-gradient(135deg, #632C43 0%, #7B3854 65%, #A64D68 100%) !important;
    color: #FFFFFF !important;
    border-radius: 14px !important;
    padding: 1.35rem 1.6rem !important;
    margin-bottom: 1rem !important;
}}

.jobs-hero-banner *,
.jobs-hero-title,
.jobs-hero-sub,
.jobs-hero-eyebrow {{
    color: #FFFFFF !important;
}}

.jobs-hero-pill {{
    background: rgba(255, 255, 255, 0.2) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.35) !important;
}}

hr {{
    border-color: {t["border"]} !important;
}}

@media (max-width: 768px) {{
    .pink-header, .skillmap-header, .jobs-hero-banner {{
        padding: 1rem !important;
    }}
    .pink-kpi {{
        margin-bottom: 0.5rem !important;
    }}
}}
"""


def apply_custom_css() -> None:
    """Inject the base stylesheet plus the unified Coral + Peach + Burgundy CSS."""
    base_css = STYLE_PATH.read_text(encoding="utf-8") if STYLE_PATH.exists() else ""
    theme_css = _build_theme_css(get_theme())
    st.markdown(f"<style>{base_css}\n{theme_css}</style>", unsafe_allow_html=True)


def render_page_header(eyebrow: str, title: str, subtitle: str) -> None:
    """Reusable minimal Coral + Peach + Burgundy page header."""
    st.markdown(
        f"""
        <div class="pink-header">
            <div class="pink-header-eyebrow">{html.escape(eyebrow)}</div>
            <h1 class="pink-header-title">{html.escape(title)}</h1>
            <p class="pink-header-subtitle">{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def init_page(page_title: str, eyebrow: str, subtitle: str) -> None:
    """Render consistent styling and header banner on any page."""
    apply_custom_css()
    render_sidebar_branding()
    render_page_header(eyebrow, page_title, subtitle)


def render_sidebar_branding() -> None:
    """Sidebar branding and version footer are managed globally in app.py."""
    return None


@st.cache_data
def get_survey_bundle():
    """Load, audit, clean, and enrich the survey dataset once per session."""
    raw_df, clean_df, audit_report = load_and_clean_survey()
    enriched_df = enrich_student_data(clean_df)
    return raw_df, clean_df, enriched_df, audit_report


def render_kpi_card(label: str, value: str | int | float, delta: str = "") -> None:
    """Render a consistent Coral + Peach + Burgundy KPI card."""
    delta_html = f'<div class="kpi-delta">{html.escape(str(delta))}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="pink-kpi">
            <div class="pink-kpi-label">{html.escape(str(label))}</div>
            <div class="pink-kpi-value">{html.escape(str(value))}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(message: str, button_label: str = "", target_page: str = "") -> None:
    """Reusable empty state card with optional navigation CTA."""
    with st.container(border=True):
        st.info(message)
        if button_label and target_page:
            if st.button(button_label, type="primary"):
                st.switch_page(target_page)


def render_chart_insight(text: str) -> None:
    """Render a concise plain-English explanation directly beneath a chart."""
    st.markdown(f'<div class="chart-insight">{html.escape(text)}</div>', unsafe_allow_html=True)


def render_section_title(title: str) -> None:
    """Render a clean section divider heading."""
    st.markdown(f'<div class="section-title">{html.escape(title)}</div>', unsafe_allow_html=True)


def render_insight_card(title: str, body: str) -> None:
    """Render a structured insight or recommendation card."""
    st.markdown(
        f"""
        <div class="insight-card">
            <h4>{html.escape(title)}</h4>
            <p>{html.escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
