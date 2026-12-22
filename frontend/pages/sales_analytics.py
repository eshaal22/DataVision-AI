import base64
from io import BytesIO
import html

import pandas as pd
import streamlit as st

from frontend.components.data_cache import dataset_key, to_csv_bytes
from frontend.components.ui import (
    MONEY,
    WHOLE,
    apply_polish,
    build_chart,
    chart_colors,
    render_footer,
    show_chart,
    show_markers,
)


# ============================================================
# DATAVISION AI — SALES ANALYTICS
# frontend/pages/sales_analytics.py
# ============================================================

THEMES = {
    False: {
        "bg": "#F2EFFA",
        "frame": "#F8F6FD",
        "surface": "#FFFFFF",
        "soft": "#EFEAFB",
        "ink": "#18122B",
        "muted": "#5E5675",
        "tab_inactive": "#2D234A",
        "line": "#D8CEF0",
        "card_line": "#E3DDF2",
        "accent": "#6A38D0",
        "pink": "#E63E8A",
        "teal": "#12A898",
    },
    True: {
        "bg": "#070510",
        "frame": "#0F0A1F",
        "surface": "#150E2B",
        "soft": "#1E153B",
        "ink": "#F7F4FF",
        "muted": "#C4B9E3",
        "tab_inactive": "#EAE4FA",
        "line": "#32235C",
        "card_line": "#2A1D4F",
        "accent": "#A78BFA",
        "pink": "#FF69A8",
        "teal": "#2DD4BF",
    },
}

COLORS = [
    "#7C3AED",
    "#EC4899",
    "#2DD4BF",
    "#FBBF24",
    "#A78BFA",
    "#60A5FA",
]


def _theme():
    return THEMES[
        st.session_state.get("dashboard_dark_mode", False)
    ]


def _money(value):
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return "0.00"


def _safe_text(value):
    return html.escape(str(value))


def _render_html(markup):
    cleaned = "\n".join(
        line.lstrip()
        for line in markup.strip().splitlines()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


def _svg_img(svg_code: str, width: int, height: int) -> str:
    b64 = base64.b64encode(svg_code.strip().encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" '
        f'style="display:inline-block;vertical-align:middle;flex-shrink:0;" alt="" />'
    )


def _datavision_logo(size: int = 28) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">
        <defs>
            <linearGradient id="dvSaLogoBg" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#4F46E5"/>
                <stop offset="52%" stop-color="#8B5CF6"/>
                <stop offset="100%" stop-color="#EC4899"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvSaLogoBg)"/>
        <rect x="11" y="26" width="5" height="11" rx="2.2" fill="#FFFFFF"/>
        <rect x="20.5" y="21" width="5" height="16" rx="2.2" fill="#2DD4BF"/>
        <rect x="30" y="16" width="5" height="21" rx="2.2" fill="#FBBF24"/>
        <path d="M12.5 22L22.5 16.5L34.5 10.5" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <polyline points="29.5,10 35,10.2 33.2,15.5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """
    return _svg_img(svg, size, size)


def _icon_svg(name: str, color: str = "#A78BFA", size: int = 16) -> str:
    icons = {
        "revenue": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
        "orders": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
        "units": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>',
        "customers": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
        "aov": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
        "records": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
        "star": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
        "check": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
        "shield": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
        "users": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    }
    svg = icons.get(name, icons["star"])
    return _svg_img(svg, size, size)


# ============================================================
# NAVIGATION
# ============================================================

def _navigate(page):
    st.session_state["page"] = page
    st.rerun()


def _top_navigation():
    nav_col1, brand_col = st.columns([1.8, 4.2], vertical_alignment="center")

    with nav_col1:
        if st.button(
            "← Back to Dashboard",
            key="sa_back_dashboard_top",
            type="secondary",
            width="stretch",
        ):
            _navigate("Dashboard")

    with brand_col:
        _render_html(
            f"""
            <div style="display:flex;justify-content:flex-end;">
                <div class="sa-brand">
                    {_datavision_logo(28)}
                    <span>DataVision AI</span>
                </div>
            </div>
            """
        )


def _bottom_navigation():
    st.markdown("---")

    nav_col1, nav_col2 = st.columns(2, gap="large")

    with nav_col1:
        if st.button(
            "← Back to Dashboard",
            key="sa_back_dashboard_bottom",
            type="secondary",
            width="stretch",
        ):
            _navigate("Dashboard")

    with nav_col2:
        if st.button(
            "Continue to Sales Forecasting →",
            key="sa_continue_forecasting",
            type="primary",
            width="stretch",
        ):
            _navigate("Sales Forecasting")


# ============================================================
# DESIGN
# ============================================================

def _apply_design():

    t = _theme()
    dark = st.session_state.get("dashboard_dark_mode", False)

    if dark:
        background = (
            "radial-gradient(ellipse 75% 42% at 50% -8%, rgba(139,92,246,0.22), transparent 72%),"
            "radial-gradient(ellipse 45% 30% at 90% 10%, rgba(236,72,153,0.13), transparent 70%),"
            f"{t['bg']}"
        )
    else:
        background = (
            "radial-gradient(ellipse 75% 42% at 50% -8%, rgba(106,56,208,0.10), transparent 72%),"
            "radial-gradient(ellipse 45% 30% at 90% 10%, rgba(230,62,138,0.07), transparent 70%),"
            f"{t['bg']}"
        )

    st.markdown(
        f"""
        <style>

        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

        html, body, .stApp, [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {{
            background: {background} !important;
            color: {t['ink']} !important;
            font-family: 'Manrope', sans-serif !important;
        }}

        [data-testid="stHeader"] {{
            background: transparent !important;
        }}

        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        #MainMenu,
        footer {{
            visibility: hidden !important;
        }}

        /* Outer workspace */
        [data-testid="stMainBlockContainer"] {{
            max-width: 1260px !important;
            width: calc(100% - 40px) !important;
            background: color-mix(in srgb, {t['frame']} 94%, transparent) !important;
            backdrop-filter: blur(12px);
            border: 1.5px solid {t['line']} !important;
            border-top: 4px solid {t['accent']} !important;
            border-radius: 24px !important;
            padding: 36px 36px 42px !important;
            margin: 28px auto 46px !important;
            box-shadow: 0 22px 54px rgba(4, 2, 12, {"0.55" if dark else "0.10"}) !important;
        }}

        /* Brand pill */
        .sa-brand {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
            font-weight: 800;
            font-size: 15.5px;
            color: {t['ink']};
            background: {t['soft']};
            border: 1.5px solid {t['line']};
            border-radius: 13px;
            padding: 6px 15px 6px 8px;
            box-shadow: 0 4px 14px rgba(4, 2, 12, {"0.28" if dark else "0.05"});
        }}

        /* Hero banner */
        .sa-hero {{
            position: relative;
            overflow: hidden;
            background: linear-gradient(
                125deg,
                {"#160B30 0%, #3B1678 52%, #831869 100%" if dark else "#1E123B 0%, #441E7E 56%, #6A38D0 100%"}
            );
            border: 1.5px solid color-mix(in srgb, {t['accent']} 45%, transparent);
            border-radius: 20px;
            padding: 34px 36px 32px;
            margin: 18px 0 30px;
            box-shadow: 0 16px 36px rgba(6, 3, 18, {"0.45" if dark else "0.18"});
        }}

        .sa-hero::after {{
            content: "";
            position: absolute;
            top: -30px;
            right: -30px;
            width: 190px;
            height: 190px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(236,72,153,0.24), transparent 72%);
            pointer-events: none;
        }}

        .sa-eyebrow {{
            color: {"#5EEAD4" if dark else "#F7B2CE"} !important;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.8px;
            text-transform: uppercase;
            margin-bottom: 10px;
        }}

        .sa-hero h1 {{
            color: #FFFFFF !important;
            font-size: clamp(26px, 3vw, 33px);
            font-weight: 800;
            letter-spacing: -0.02em;
            line-height: 1.2;
            margin: 0 0 10px;
        }}

        .sa-hero p {{
            color: #EDE7FA !important;
            font-size: 14px;
            line-height: 1.75;
            max-width: 740px;
            margin: 0 0 18px;
        }}

        .sa-hero-badge {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.24);
            color: #FFFFFF;
            font-size: 10.5px;
            font-weight: 800;
            letter-spacing: 0.9px;
            text-transform: uppercase;
            padding: 7px 15px;
            border-radius: 999px;
        }}

        /* Section headers */
        .sa-section {{
            color: {t['ink']} !important;
            font-size: 19.5px;
            font-weight: 800;
            letter-spacing: -0.015em;
            line-height: 1.3;
            margin: 30px 0 5px;
            padding-left: 12px;
            border-left: 4px solid {t['accent']};
        }}

        .sa-desc {{
            color: {t['muted']} !important;
            font-size: 13px;
            font-weight: 500;
            line-height: 1.65;
            margin: 0 0 18px;
            padding-left: 16px;
        }}

        /* KPI boxes */
        .sa-kpi {{
            background: linear-gradient(165deg, {t['surface']} 0%, color-mix(in srgb, {t['soft']} 55%, {t['surface']}) 100%) !important;
            border: 1.5px solid {t['card_line']};
            border-top: 3.5px solid {t['accent']};
            border-radius: 16px;
            padding: 20px 21px;
            min-height: 134px;
            margin-bottom: 8px;
            box-shadow: 0 8px 20px rgba(4, 2, 12, {"0.32" if dark else "0.06"});
            transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
        }}

        .sa-kpi:hover {{
            transform: translateY(-3px);
            border-color: {t['accent']};
            box-shadow: 0 14px 26px color-mix(in srgb, {t['accent']} 22%, transparent);
        }}

        .sa-kpi.pink {{ border-top-color: {t['pink']}; }}
        .sa-kpi.teal {{ border-top-color: {t['teal']}; }}

        .sa-kpi-head {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            margin-bottom: 10px;
        }}

        .sa-kpi-label {{
            color: {t['muted']} !important;
            font-size: 10.5px;
            font-weight: 800;
            letter-spacing: 0.75px;
            text-transform: uppercase;
            margin: 0;
        }}

        .sa-kpi-icon {{
            width: 30px;
            height: 30px;
            border-radius: 9px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background: color-mix(in srgb, {t['accent']} 15%, transparent);
            border: 1px solid color-mix(in srgb, {t['accent']} 30%, transparent);
            flex-shrink: 0;
        }}

        .sa-kpi.pink .sa-kpi-icon {{
            background: color-mix(in srgb, {t['pink']} 15%, transparent);
            border-color: color-mix(in srgb, {t['pink']} 30%, transparent);
        }}

        .sa-kpi.teal .sa-kpi-icon {{
            background: color-mix(in srgb, {t['teal']} 15%, transparent);
            border-color: color-mix(in srgb, {t['teal']} 30%, transparent);
        }}

        .sa-kpi-value {{
            color: {t['ink']} !important;
            font-size: 24px;
            font-weight: 800;
            letter-spacing: -0.02em;
            line-height: 1.2;
            overflow-wrap: anywhere;
        }}

        .sa-kpi-note {{
            color: {t['muted']} !important;
            font-size: 11.5px;
            font-weight: 500;
            line-height: 1.45;
            margin-top: 8px;
        }}

        /* Insight boxes */
        .sa-insight {{
            background: linear-gradient(135deg, {t['surface']} 0%, color-mix(in srgb, {t['soft']} 65%, {t['surface']}) 100%) !important;
            border: 1.5px solid {t['card_line']};
            border-left: 4px solid {t['accent']};
            border-radius: 14px;
            padding: 17px 20px;
            margin: 12px 0;
            box-shadow: 0 6px 16px rgba(4, 2, 12, {"0.26" if dark else "0.05"});
            transition: transform 0.18s ease, border-color 0.18s ease;
        }}

        .sa-insight:hover {{
            transform: translateY(-2px);
            border-color: {t['accent']};
        }}

        .sa-insight-head {{
            display: inline-flex;
            align-items: center;
            gap: 7px;
        }}

        .sa-insight strong {{
            color: {"#5EEAD4" if dark else t['accent']} !important;
            font-size: 10.5px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.75px;
        }}

        .sa-insight p {{
            color: {t['ink']} !important;
            font-size: 13.5px;
            font-weight: 500;
            line-height: 1.65;
            margin: 7px 0 0;
        }}

        /* Filter container box */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: linear-gradient(180deg, {t['surface']} 0%, color-mix(in srgb, {t['soft']} 45%, {t['surface']}) 100%) !important;
            border: 1.5px solid {t['card_line']} !important;
            border-radius: 18px !important;
            padding: 10px 8px !important;
            box-shadow: 0 8px 22px rgba(4, 2, 12, {"0.28" if dark else "0.05"}) !important;
        }}

        /* Chart containers */
        div[data-testid="stPlotlyChart"] {{
            background: {t['surface']} !important;
            border: 1.5px solid {t['card_line']} !important;
            border-radius: 16px !important;
            padding: 12px !important;
            margin-bottom: 14px !important;
            box-shadow: 0 8px 20px rgba(4, 2, 12, {"0.28" if dark else "0.05"}) !important;
        }}

        /* Inputs & labels */
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] span {{
            color: {t['ink']} !important;
            font-weight: 750 !important;
            font-size: 12.5px !important;
        }}

        [data-baseweb="select"] > div,
        [data-testid="stDateInput"] input,
        [data-testid="stTextInput"] input {{
            background: {t['soft']} !important;
            color: {t['ink']} !important;
            border: 1.5px solid {t['line']} !important;
            border-radius: 11px !important;
            min-height: 42px;
        }}

        /* Buttons */
        .stButton button,
        .stDownloadButton button {{
            border-radius: 11px !important;
            font-weight: 750 !important;
            min-height: 43px;
            transition: all 0.18s ease !important;
        }}

        div[data-testid="stButton"] > button[kind="primary"],
        div[data-testid="stDownloadButton"] > button[kind="primary"] {{
            background: linear-gradient(100deg, #7C3AED, #EC4899) !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 8px 20px rgba(236, 72, 153, {"0.28" if dark else "0.20"});
        }}

        div[data-testid="stButton"] > button[kind="secondary"],
        div[data-testid="stDownloadButton"] > button[kind="secondary"] {{
            background: {t['soft']} !important;
            color: {t['ink']} !important;
            border: 1.5px solid {t['line']} !important;
        }}

        div[data-testid="stButton"] > button:hover,
        div[data-testid="stDownloadButton"] > button:hover {{
            transform: translateY(-2px);
            border-color: {t['accent']} !important;
        }}

        /* High-contrast Tabs */
        [data-baseweb="tab-list"] {{
            gap: 8px !important;
            margin-top: 16px !important;
            padding-bottom: 2px !important;
            border-bottom: 1.5px solid {t['line']} !important;
            background: transparent !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"],
        [data-baseweb="tab-list"] button[role="tab"] * {{
            color: {t['tab_inactive']} !important;
            opacity: 1 !important;
            -webkit-text-fill-color: {t['tab_inactive']} !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"] {{
            background: {t['soft']} !important;
            border: 1px solid {t['card_line']} !important;
            border-bottom: 3px solid transparent !important;
            border-radius: 10px 10px 0 0 !important;
            padding: 11px 16px !important;
            font-weight: 750 !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"]:hover,
        [data-baseweb="tab-list"] button[role="tab"]:hover * {{
            background: color-mix(in srgb, {t['accent']} 20%, {t['soft']}) !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"],
        [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] * {{
            background: color-mix(in srgb, {t['accent']} 22%, {t['surface']}) !important;
            color: {t['accent']} !important;
            -webkit-text-fill-color: {t['accent']} !important;
            font-weight: 800 !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] {{
            border-bottom: 3px solid {t['accent']} !important;
        }}

        [data-baseweb="tab-panel"] {{
            padding-top: 14px !important;
        }}

        /* Dataframes */
        [data-testid="stDataFrame"] {{
            background: {t['surface']} !important;
            border: 1.5px solid {t['card_line']} !important;
            border-radius: 15px !important;
            overflow: hidden !important;
            margin-bottom: 14px !important;
        }}

        @media (max-width: 700px) {{
            [data-testid="stMainBlockContainer"] {{
                width: calc(100% - 16px) !important;
                padding: 18px !important;
                margin: 12px auto 24px !important;
            }}

            .sa-hero {{
                padding: 24px 22px;
            }}

            .sa-hero h1 {{
                font-size: 25px;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


def _section(title, description=""):

    _render_html(
        f'<div class="sa-section">{_safe_text(title)}</div>'
    )

    if description:
        _render_html(
            f'<div class="sa-desc">{_safe_text(description)}</div>'
        )


def _kpi(label, value, note, tone="", icon="revenue"):

    t = _theme()
    tone_class = f" {tone}" if tone else ""
    icon_color = (
        t["pink"]
        if tone == "pink"
        else t["teal"]
        if tone == "teal"
        else t["accent"]
    )

    _render_html(
        f"""
        <div class="sa-kpi{tone_class}">
            <div class="sa-kpi-head">
                <div class="sa-kpi-label">{_safe_text(label)}</div>
                <div class="sa-kpi-icon">{_icon_svg(icon, icon_color, 15)}</div>
            </div>
            <div class="sa-kpi-value">{_safe_text(value)}</div>
            <div class="sa-kpi-note">{_safe_text(note)}</div>
        </div>
        """
    )


def _find_column(df, candidates):

    lookup = {}

    for col in df.columns:
        key = (
            str(col)
            .strip()
            .lower()
            .replace("_", "")
            .replace(" ", "")
        )
        lookup.setdefault(key, col)

    for candidate in candidates:
        key = (
            candidate.strip()
            .lower()
            .replace("_", "")
            .replace(" ", "")
        )

        if key in lookup:
            return lookup[key]

    return None


# ============================================================
# DATA PREPARATION
# ============================================================

def _prepare_analytics_data(source_df):

    if not isinstance(source_df, pd.DataFrame):
        return None, "The loaded dataset is not a valid table."

    df = source_df.copy()

    invoice_col = _find_column(
        df,
        ["InvoiceNo", "Invoice", "OrderID", "OrderNumber"],
    )

    quantity_col = _find_column(
        df,
        ["Quantity", "Qty", "Units"],
    )

    price_col = _find_column(
        df,
        ["UnitPrice", "Price", "Unit Price", "SellingPrice"],
    )

    date_col = _find_column(
        df,
        ["InvoiceDate", "Date", "OrderDate", "TransactionDate"],
    )

    product_col = _find_column(
        df,
        ["Description", "ProductName", "Product", "StockCode"],
    )

    country_col = _find_column(
        df,
        ["Country", "Region", "Market", "Location"],
    )

    customer_col = _find_column(
        df,
        ["CustomerID", "CustomerId", "Customer", "ClientID"],
    )

    missing = []

    if quantity_col is None:
        missing.append("Quantity")

    if price_col is None:
        missing.append("Unit Price")

    if date_col is None:
        missing.append("Date")

    if missing:
        return None, (
            "Your dataset needs these columns: "
            + ", ".join(missing)
        )

    df["_quantity"] = pd.to_numeric(
        df[quantity_col],
        errors="coerce",
    )

    df["_unit_price"] = pd.to_numeric(
        df[price_col],
        errors="coerce",
    )

    df["_date"] = pd.to_datetime(
        df[date_col],
        errors="coerce",
        dayfirst=True,
    )

    if invoice_col:

        df["_order"] = (
            df[invoice_col]
            .astype("string")
            .str.strip()
        )

        cancelled = (
            df["_order"]
            .str.upper()
            .str.startswith("C", na=False)
        )

        df = df.loc[~cancelled].copy()

    else:
        df["_order"] = df.index.astype(str)

    df = df.loc[
        df["_quantity"].gt(0)
        & df["_unit_price"].gt(0)
        & df["_date"].notna()
    ].copy()

    if df.empty:
        return None, (
            "No valid sales transactions were found after validation."
        )

    df["_revenue"] = (
        df["_quantity"] * df["_unit_price"]
    )

    df["_month"] = (
        df["_date"].dt.to_period("M").astype(str)
    )

    df["_day"] = df["_date"].dt.date

    df["_product"] = (
        df[product_col]
        .fillna("Unspecified product")
        .astype(str)
        if product_col
        else "All products"
    )

    df["_country"] = (
        df[country_col]
        .fillna("Unspecified market")
        .astype(str)
        if country_col
        else "All markets"
    )

    df["_customer"] = (
        df[customer_col]
        .astype("string")
        .fillna("Unknown")
        .astype(str)
        if customer_col
        else "Unknown"
    )

    return df, None


# ============================================================
# FILTERS AND METRICS
# ============================================================

@st.cache_data(scope="session", max_entries=2, show_spinner=False)
def _cached_analytics_data(key, _df):
    return _prepare_analytics_data(_df)


@st.cache_data(scope="session", max_entries=2, show_spinner=False)
def _cached_filter_options(key, _df):
    def options(column):
        return sorted(_df[column].dropna().astype(str).unique().tolist())

    return options("_country"), options("_product"), options("_customer")


@st.cache_data(scope="session", max_entries=4, show_spinner=False)
def _cached_filter(key, dates, market, product, customer, order, _df):
    mask = pd.Series(True, index=_df.index)

    if dates:
        mask &= _df["_day"].between(dates[0], dates[-1])

    if market != "All markets":
        mask &= _df["_country"] == market

    if product != "All products":
        mask &= _df["_product"] == product

    if customer != "All customers":
        mask &= _df["_customer"] == customer

    if order:
        mask &= _df["_order"].astype(str).str.contains(
            order, case=False, na=False, regex=False
        )

    return _df[mask]


def _filter_panel(df, data_key):
    """Show the filters. Returns the filtered data and its cache key."""

    market_names, product_names, customer_names = _cached_filter_options(
        data_key, df
    )

    _section(
        "Filter Your Sales",
        "Filters apply across all five analytics sections.",
    )

    with st.container(border=True):

        c1, c2, c3 = st.columns(3, gap="medium")

        min_date = df["_date"].min().date()
        max_date = df["_date"].max().date()

        with c1:
            date_range = st.date_input(
                "Reporting period",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="sa_date_range",
            )

        with c2:
            markets = ["All markets"] + market_names

            market = st.selectbox(
                "Market / Country",
                markets,
                key="sa_market",
            )

        with c3:
            products = ["All products"] + product_names

            product = st.selectbox(
                "Product",
                products,
                key="sa_product",
            )

        st.write("")

        c4, c5, c6 = st.columns(3, gap="medium")

        with c4:
            customers = ["All customers"] + customer_names

            customer = st.selectbox(
                "Customer",
                customers,
                key="sa_customer",
            )

        with c5:
            search_order = st.text_input(
                "Order number contains",
                key="sa_order_search",
            )

        with c6:
            st.caption(
                f"Available records: {len(df):,}"
            )

            if st.button(
                "Reset all filters",
                key="sa_reset",
                width="stretch",
            ):
                for key in [
                    "sa_date_range",
                    "sa_market",
                    "sa_product",
                    "sa_customer",
                    "sa_order_search",
                ]:
                    st.session_state.pop(key, None)

                st.rerun()

    dates = (
        tuple(date_range)
        if isinstance(date_range, (tuple, list))
        else (date_range,)
    )

    filters = (dates, market, product, customer, search_order.strip())

    return (
        _cached_filter(data_key, *filters, df),
        (data_key, *filters),
    )


def _calculate_kpis(df):

    if df.empty:
        return {
            "revenue": 0.0,
            "orders": 0,
            "units": 0.0,
            "customers": 0,
            "aov": 0.0,
            "lines": 0,
        }

    revenue = float(df["_revenue"].sum())

    orders = int(
        df["_order"].nunique()
    )

    known_customers = (
        df.loc[
            df["_customer"] != "Unknown",
            "_customer",
        ].nunique()
    )

    return {
        "revenue": revenue,
        "orders": orders,
        "units": float(df["_quantity"].sum()),
        "customers": int(known_customers),
        "aov": revenue / orders if orders else 0.0,
        "lines": int(len(df)),
    }


# ============================================================
# CACHED AGGREGATES AND CHARTS
# ============================================================

@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_kpis(key, _df):
    return _calculate_kpis(_df)


@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_overview(key, _df):
    def total(column):
        return _df.groupby(column, as_index=False)["_revenue"].sum()

    daily = total("_day")
    daily["_day"] = pd.to_datetime(daily["_day"])

    return {
        "monthly": total("_month").sort_values("_month"),
        "markets": total("_country").nlargest(7, "_revenue"),
        "products": (
            total("_product").nlargest(10, "_revenue").sort_values("_revenue")
        ),
        "daily": daily,
    }


@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_performance(key, _df):
    products = (
        _df.groupby("_product", as_index=False)
        .agg(
            Sales=("_revenue", "sum"),
            Units=("_quantity", "sum"),
            Orders=("_order", "nunique"),
        )
        .sort_values("Sales", ascending=False)
        .rename(columns={"_product": "Product"})
    )

    markets = (
        _df.groupby("_country", as_index=False)
        .agg(
            Sales=("_revenue", "sum"),
            Orders=("_order", "nunique"),
        )
        .sort_values("Sales", ascending=False)
        .rename(columns={"_country": "Market"})
    )

    return products, markets


@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_customers(key, _df):
    """Customer-level totals, or None when no customer is identified."""

    known = _df[_df["_customer"] != "Unknown"]

    if known.empty:
        return None

    customers = known.groupby("_customer", as_index=False).agg(
        Sales=("_revenue", "sum"),
        Orders=("_order", "nunique"),
        Units=("_quantity", "sum"),
        Last_Purchase=("_date", "max"),
    )

    customers["Average_Order_Value"] = (
        customers["Sales"] / customers["Orders"].clip(lower=1)
    )

    customers["Segment"] = (
        customers["Orders"]
        .gt(1)
        .map({True: "Repeat customer", False: "One-time customer"})
    )

    return customers.sort_values("Sales", ascending=False)


@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_insights(key, _df):
    return _get_insights(_df)


@st.cache_data(scope="session", max_entries=4, show_spinner=False)
def _cached_pdf(key, _df):
    return _build_pdf(_df)


def _chart(kind, data, title, height=390, **options):
    t = _theme()
    colors = chart_colors(
        t["surface"], t["ink"], t["muted"], t["card_line"], t["accent"]
    )
    show_chart(build_chart(kind, data, colors, title, height, **options))


def _ranking_chart(data, value, label, title, scale, height=420):
    _chart(
        "bar", data, title, height,
        px_args={
            "x": value,
            "y": label,
            "orientation": "h",
            "color": value,
            "color_continuous_scale": scale,
        },
        trace={
            "hovertemplate": "%{y}<br>Sales: %{x:,.2f}<extra></extra>",
        },
        # Customer IDs are labels, not numbers to place along an axis.
        layout={
            "xaxis_title": "Sales",
            "yaxis_title": None,
            "yaxis_type": "category",
        },
    )


SALES_SCALE = ["#A78BFA", "#7C3AED", "#EC4899"]
MARKET_SCALE = ["#2DD4BF", "#7C3AED"]


def _show_kpis(df, key):

    _section(
        "Business Performance",
        "Your key sales indicators for the selected reporting period.",
    )

    k = _cached_kpis(key, df)

    columns = st.columns(5, gap="medium")

    items = [
        ("Total Sales", _money(k["revenue"]), "Gross sales value", "", "revenue"),
        ("Total Orders", f'{k["orders"]:,}', "Unique order IDs", "pink", "orders"),
        ("Units Sold", f'{k["units"]:,.0f}', "Positive units sold", "teal", "units"),
        ("Customers", f'{k["customers"]:,}', "Identified customers", "", "customers"),
        ("Average Order Value", _money(k["aov"]), "Sales ÷ unique orders", "pink", "aov"),
    ]

    for col, item in zip(columns, items):
        with col:
            _kpi(*item)


# ============================================================
# OVERVIEW
# ============================================================

def _overview_tab(df, key):

    _show_kpis(df, key)

    if df.empty:
        st.info(
            "No sales data is available for the selected filters."
        )
        return

    left, right = st.columns([1.55, 1], gap="large")

    totals = _cached_overview(key, df)

    with left:

        _section(
            "Revenue Trend",
            "Monthly sales movement across the selected period.",
        )

        _chart(
            "area", totals["monthly"], "Monthly Revenue",
            px_args={
                "x": "_month",
                "y": "_revenue",
                "markers": True,
                "labels": {"_month": "Month", "_revenue": "Sales"},
            },
            trace={
                "line": {"color": "#8B5CF6", "width": 3},
                "hovertemplate": "%{x}<br>Sales: %{y:,.2f}<extra></extra>",
            },
            layout={"xaxis_type": "category"},
        )

    with right:

        _section(
            "Sales Mix",
            "Contribution of leading markets.",
        )

        _chart(
            "pie", totals["markets"], "Revenue by Market",
            px_args={
                "names": "_country",
                "values": "_revenue",
                "hole": .62,
                "color_discrete_sequence": COLORS,
            },
            trace={
                "textposition": "inside",
                "texttemplate": "%{percent:.1%}",
                "hovertemplate": (
                    "%{label}<br>Sales: %{value:,.2f}"
                    "<br>Share: %{percent:.1%}<extra></extra>"
                ),
            },
        )

    c1, c2 = st.columns(2, gap="large")

    with c1:

        _section(
            "Top Products",
            "Products ranked by total sales value.",
        )

        _ranking_chart(
            totals["products"], "_revenue", "_product",
            "Top 10 Products", SALES_SCALE,
        )

    with c2:

        _section(
            "Daily Sales Activity",
            "Daily sales totals in the selected reporting period.",
        )

        _chart(
            "line", totals["daily"], "Daily Sales", 420,
            px_args={
                "x": "_day",
                "y": "_revenue",
                "markers": show_markers(totals["daily"]),
                "labels": {"_day": "Date", "_revenue": "Sales"},
            },
            trace={
                "line": {"color": "#EC4899", "width": 2.5},
                "hovertemplate": (
                    "%{x|%d %b %Y}<br>Sales: %{y:,.2f}<extra></extra>"
                ),
            },
        )

    _show_insights(df, key)


# ============================================================
# PRODUCTS AND MARKETS
# ============================================================

def _products_markets_tab(df, key):

    if df.empty:
        st.info("No records match the current filters.")
        return

    c1, c2 = st.columns(2, gap="large")

    product_perf, market_perf = _cached_performance(key, df)

    with c1:

        _section(
            "Product Performance",
            "Sales, units and order reach by product.",
        )

        _ranking_chart(
            product_perf.head(15).sort_values("Sales"),
            "Sales", "Product", "Top 15 Products by Sales", SALES_SCALE, 480,
        )

    with c2:

        _section(
            "Market Performance",
            "Compare sales across countries or regions.",
        )

        _ranking_chart(
            market_perf.head(15).sort_values("Sales"),
            "Sales", "Market", "Top Markets by Sales", MARKET_SCALE, 480,
        )

    _section(
        "Product Performance Table",
        "Use this table to compare product-level performance.",
    )

    st.dataframe(
        product_perf,
        width="stretch",
        hide_index=True,
        column_config={
            "Sales": st.column_config.NumberColumn(
                "Sales",
                format=MONEY,
            ),
            "Units": st.column_config.NumberColumn(
                "Units",
                format=WHOLE,
            ),
            "Orders": st.column_config.NumberColumn(
                "Orders",
                format=WHOLE,
            ),
        },
    )

    _section(
        "Market Performance Table",
        "Sales and unique orders by market.",
    )

    st.dataframe(
        market_perf,
        width="stretch",
        hide_index=True,
        column_config={
            "Sales": st.column_config.NumberColumn(
                "Sales",
                format=MONEY,
            ),
            "Orders": st.column_config.NumberColumn("Orders", format=WHOLE),
        },
    )


# ============================================================
# CUSTOMER INTELLIGENCE
# ============================================================

def _customers_tab(df, key):

    if df.empty:
        st.info("No records match the current filters.")
        return

    customer_perf = _cached_customers(key, df)

    if customer_perf is None:
        st.info(
            "Customer IDs are not available in this dataset, "
            "so customer intelligence cannot be calculated."
        )
        return

    repeat_count = int(
        (customer_perf["Orders"] > 1).sum()
    )

    total_count = int(len(customer_perf))

    repeat_rate = (
        repeat_count / total_count * 100
        if total_count
        else 0
    )

    top_customer = customer_perf.iloc[0]

    cols = st.columns(3, gap="medium")

    with cols[0]:
        _kpi(
            "Identified Customers",
            f"{total_count:,}",
            "Unique customer IDs",
            "",
            "customers",
        )

    with cols[1]:
        _kpi(
            "Repeat Customers",
            f"{repeat_count:,}",
            "More than one unique order",
            "pink",
            "orders",
        )

    with cols[2]:
        _kpi(
            "Repeat Customer Rate",
            f"{repeat_rate:.1f}%",
            "Share of identified customers",
            "teal",
            "aov",
        )

    c1, c2 = st.columns(2, gap="large")

    with c1:

        _section(
            "Top Customers",
            "Customers ranked by sales value.",
        )

        _ranking_chart(
            customer_perf.head(12).sort_values("Sales"),
            "Sales", "_customer", "Top 12 Customers", SALES_SCALE,
        )

    with c2:

        _section(
            "Customer Type",
            "One-time versus repeat customer distribution.",
        )

        segment = (
            customer_perf["Segment"]
            .value_counts()
            .rename_axis("Customer Type")
            .reset_index(name="Customers")
        )

        _chart(
            "pie", segment, "Customer Segments", 420,
            px_args={
                "names": "Customer Type",
                "values": "Customers",
                "hole": .58,
                "color": "Customer Type",
                "color_discrete_map": {
                    "Repeat customer": "#2DD4BF",
                    "One-time customer": "#EC4899",
                },
            },
            trace={
                "texttemplate": "%{percent:.1%}",
                "hovertemplate": (
                    "%{label}<br>Customers: %{value:,}"
                    "<br>Share: %{percent:.1%}<extra></extra>"
                ),
            },
        )

    t = _theme()
    _render_html(
        f"""
        <div class="sa-insight">
            <div class="sa-insight-head">
                {_icon_svg("star", t["teal"], 14)}
                <strong>Highest-value customer</strong>
            </div>
            <p>
                Customer {_safe_text(top_customer['_customer'])}
                has the highest sales value in the current selection:
                {_money(top_customer['Sales'])}
                across {int(top_customer['Orders'])} unique orders.
            </p>
        </div>
        """
    )

    _section(
        "Customer Details",
        "Customer-level sales, order frequency and last purchase date.",
    )

    st.dataframe(
        customer_perf,
        width="stretch",
        hide_index=True,
        column_config={
            "Sales": st.column_config.NumberColumn(
                "Sales",
                format=MONEY,
            ),
            "_customer": "Customer",
            "Orders": st.column_config.NumberColumn("Orders", format=WHOLE),
            "Units": st.column_config.NumberColumn("Units", format=WHOLE),
            "Average_Order_Value": st.column_config.NumberColumn(
                "Average Order Value",
                format=MONEY,
            ),
            "Last_Purchase": st.column_config.DatetimeColumn(
                "Last Purchase",
                format="YYYY-MM-DD",
            ),
        },
    )


# ============================================================
# TRANSACTIONS
# ============================================================

@st.cache_data(scope="session", max_entries=4, show_spinner=False)
def _cached_transactions(key, query, _df):
    display = pd.DataFrame(
        {
            "Date": _df["_date"].dt.strftime("%Y-%m-%d %H:%M"),
            "Order": _df["_order"].astype(str),
            "Product": _df["_product"].astype(str),
            "Market": _df["_country"].astype(str),
            "Customer": _df["_customer"].astype(str),
            "Quantity": _df["_quantity"],
            "Unit Price": _df["_unit_price"],
            "Sales": _df["_revenue"],
        },
        index=_df.index,
    )

    if query:
        mask = display.astype(str).apply(
            lambda col: col.str.contains(
                query, case=False, na=False, regex=False
            )
        ).any(axis=1)

        display = display.loc[mask]

    return display


def _transactions_tab(df, key):

    _section(
        "Transaction Explorer",
        "Search and inspect the individual sales records behind your metrics.",
    )

    if df.empty:
        st.info("No records match the current filters.")
        return

    query = st.text_input(
        "Search transactions",
        placeholder=(
            "Search order, product, market or customer..."
        ),
        key="sa_transaction_search",
    )

    display = _cached_transactions(key, query.strip(), df)

    st.caption(
        f"{len(display):,} matching transaction lines"
    )

    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        height=480,
        column_config={
            "Quantity": st.column_config.NumberColumn(
                "Quantity",
                format=WHOLE,
            ),
            "Unit Price": st.column_config.NumberColumn(
                "Unit Price",
                format=MONEY,
            ),
            "Sales": st.column_config.NumberColumn(
                "Sales",
                format=MONEY,
            ),
        },
    )

    csv_bytes = to_csv_bytes(
        ("transactions", key, query.strip()), display
    )

    st.download_button(
        "Export visible transactions (CSV)",
        csv_bytes,
        "DataVision_AI_Transactions.csv",
        "text/csv",
        width="stretch",
    )


# ============================================================
# BUSINESS INSIGHTS
# ============================================================

def _get_insights(df):

    if df.empty:
        return [], []

    insights = []
    actions = []

    total = float(
        df["_revenue"].sum()
    )

    product_sales = (
        df.groupby("_product")["_revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    market_sales = (
        df.groupby("_country")["_revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    if not product_sales.empty and total:

        name = str(product_sales.index[0])
        value = float(product_sales.iloc[0])

        share = value / total * 100

        insights.append(
            f"{name} is the top product, "
            f"contributing {share:.1f}% of selected sales."
        )

        actions.append(
            f"Monitor stock availability and demand for {name}."
        )

    if not market_sales.empty and total:

        name = str(market_sales.index[0])
        value = float(market_sales.iloc[0])

        share = value / total * 100

        insights.append(
            f"{name} is the leading market, "
            f"contributing {share:.1f}% of selected sales."
        )

        actions.append(
            f"Review customer demand and delivery performance in {name}."
        )

    monthly = (
        df.groupby("_month")["_revenue"]
        .sum()
        .sort_index()
    )

    if len(monthly) >= 2:

        previous = float(monthly.iloc[-2])
        latest = float(monthly.iloc[-1])

        if previous > 0:

            change = (
                (latest - previous) / previous * 100
            )

            direction = (
                "increased"
                if change > 0
                else "decreased"
                if change < 0
                else "remained unchanged"
            )

            insights.append(
                f"Sales {direction} by {abs(change):.1f}% "
                "in the latest month compared with the previous month."
            )

            actions.append(
                "Compare the products and markets that contributed "
                "most to this monthly movement."
            )

    k = _calculate_kpis(df)

    insights.append(
        f"The selected period contains {k['orders']:,} "
        f"unique orders and {k['units']:,.0f} units sold."
    )

    actions.append(
        "Use the product, market and customer sections "
        "to investigate the strongest sales drivers."
    )

    return insights, actions


def _show_insights(df, key):

    _section(
        "AI-Ready Business Observations",
        "Evidence-based observations generated from the selected sales data.",
    )

    insights, actions = _cached_insights(key, df)

    if not insights:
        st.info(
            "Not enough data to generate business observations."
        )
        return

    t = _theme()
    left, right = st.columns(2, gap="large")

    with left:

        for item in insights:

            _render_html(
                f"""
                <div class="sa-insight">
                    <div class="sa-insight-head">
                        {_icon_svg("star", t["accent"], 14)}
                        <strong>Observation</strong>
                    </div>
                    <p>{_safe_text(item)}</p>
                </div>
                """
            )

    with right:

        for item in actions:

            _render_html(
                f"""
                <div class="sa-insight">
                    <div class="sa-insight-head">
                        {_icon_svg("check", t["teal"], 14)}
                        <strong>Suggested action</strong>
                    </div>
                    <p>{_safe_text(item)}</p>
                </div>
                """
            )


# ============================================================
# PDF EXECUTIVE REPORT
# ============================================================

def _build_pdf(df):

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle,
    )
    from reportlab.lib.units import mm

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    if df.empty:
        raise ValueError(
            "There are no records to include in the report."
        )

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="DVTitle",
            parent=styles["Title"],
            fontSize=23,
            textColor=colors.HexColor("#321047"),
            alignment=1,
            spaceAfter=7,
        )
    )

    styles.add(
        ParagraphStyle(
            name="DVSub",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#625B78"),
            alignment=1,
            spaceAfter=13,
        )
    )

    styles.add(
        ParagraphStyle(
            name="DVHead",
            parent=styles["Heading2"],
            fontSize=13,
            textColor=colors.HexColor("#572080"),
            spaceBefore=13,
            spaceAfter=7,
        )
    )

    styles.add(
        ParagraphStyle(
            name="DVBody",
            parent=styles["BodyText"],
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#332B43"),
            spaceAfter=6,
        )
    )

    k = _calculate_kpis(df)

    story = [
        Paragraph(
            "DataVision AI",
            styles["DVTitle"],
        ),
        Paragraph(
            "Executive Sales Performance Report",
            styles["DVSub"],
        ),
        Paragraph(
            (
                f"Reporting period: "
                f"{df['_date'].min():%d %B %Y} to "
                f"{df['_date'].max():%d %B %Y}"
            ),
            styles["DVBody"],
        ),
        Paragraph(
            "Executive KPIs",
            styles["DVHead"],
        ),
    ]

    rows = [
        ["Metric", "Result"],
        ["Total sales", _money(k["revenue"])],
        ["Unique orders", f"{k['orders']:,}"],
        ["Units sold", f"{k['units']:,.0f}"],
        ["Identified customers", f"{k['customers']:,}"],
        ["Average order value", _money(k["aov"])],
        ["Transaction lines", f"{k['lines']:,}"],
    ]

    table = Table(
        rows,
        colWidths=[82 * mm, 72 * mm],
        repeatRows=1,
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#572080"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
                (
                    "BACKGROUND",
                    (0, 1),
                    (-1, -1),
                    colors.HexColor("#F6F3FB"),
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    .5,
                    colors.HexColor("#E4E0EF"),
                ),
                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    story.extend(
        [
            table,
            Paragraph(
                "Business Observations",
                styles["DVHead"],
            ),
        ]
    )

    insights, actions = _get_insights(df)

    for item in insights:
        story.append(
            Paragraph(
                "• " + _safe_text(item),
                styles["DVBody"],
            )
        )

    story.append(
        Paragraph(
            "Suggested Actions",
            styles["DVHead"],
        )
    )

    for item in actions:
        story.append(
            Paragraph(
                "• " + _safe_text(item),
                styles["DVBody"],
            )
        )

    product = (
        df.groupby("_product")["_revenue"]
        .sum()
        .nlargest(8)
    )

    story.append(
        Paragraph(
            "Top Products",
            styles["DVHead"],
        )
    )

    product_rows = (
        [["Product", "Sales"]]
        + [
            [_safe_text(name), _money(value)]
            for name, value in product.items()
        ]
    )

    product_table = Table(
        product_rows,
        colWidths=[110 * mm, 44 * mm],
        repeatRows=1,
    )

    product_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#713BDB"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    .4,
                    colors.HexColor("#E4E0EF"),
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    story.append(product_table)

    story += [
        Spacer(1, 12),
        Paragraph(
            "Sales value is not profit. Profit analysis requires product cost information.",
            styles["DVBody"],
        ),
        Paragraph(
            "Generated by DataVision AI | Developed by Hareem &amp; Eshaal",
            styles["DVSub"],
        ),
    ]

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ============================================================
# REPORTS TAB
# ============================================================

def _reports_tab(df, key):

    _section(
        "Executive Report",
        "Download a shareable PDF report or export the filtered dataset.",
    )

    if df.empty:
        st.info(
            "No records are available for the report."
        )
        return

    k = _cached_kpis(key, df)

    a, b, c = st.columns(3, gap="medium")

    with a:
        _kpi(
            "Sales in report",
            _money(k["revenue"]),
            "Current filters applied",
            "",
            "revenue",
        )

    with b:
        _kpi(
            "Orders in report",
            f'{k["orders"]:,}',
            "Unique order IDs",
            "pink",
            "orders",
        )

    with c:
        _kpi(
            "Records in report",
            f'{k["lines"]:,}',
            "Transaction lines",
            "teal",
            "records",
        )

    st.write("")

    left, right = st.columns(2, gap="large")

    with left:

        try:

            st.download_button(
                "Download Executive PDF",
                _cached_pdf(key, df),
                "DataVision_AI_Executive_Report.pdf",
                "application/pdf",
                type="primary",
                width="stretch",
            )

        except Exception as exc:
            st.error(
                f"Could not create PDF: {exc}"
            )

    with right:

        csv_data = to_csv_bytes(
            ("analytics", key),
            df.drop(columns=["_day"], errors="ignore"),
        )

        st.download_button(
            "Download Filtered Data (CSV)",
            csv_data,
            "DataVision_AI_Filtered_Sales.csv",
            "text/csv",
            width="stretch",
        )

    _show_insights(df, key)


# ============================================================
# MAIN PAGE
# ============================================================

def show_sales_analytics_page():

    _apply_design()
    apply_polish()
    _show_analytics_content()
    render_footer()


def _show_analytics_content():

    # TOP NAVIGATION & BRAND LOGO
    _top_navigation()

    _render_html(
        f"""
        <div class="sa-hero">
            <div class="sa-eyebrow">
                DATAVISION AI / BUSINESS INTELLIGENCE
            </div>

            <h1>Sales Analytics</h1>

            <p>
                Turn cleaned sales data into clear business decisions.
                Explore revenue, product performance, customer behaviour,
                transactions and executive reports.
            </p>

            <div class="sa-hero-badge">
                {_icon_svg("star", "#5EEAD4", 13)}
                <span>SALES INTELLIGENCE WORKSPACE</span>
            </div>
        </div>
        """
    )

    source_df = st.session_state.get(
        "cleaned_sales_dataset"
    )

    user_id = None
    user = st.session_state.get("user")

    if isinstance(user, dict):
        user_id = user.get("id")

    if (
        source_df is None
        and user_id
        and not (
            st.session_state.get("dataset_restore_checked")
            and st.session_state.get("dataset_restore_checked_for")
            == str(user_id)
        )
    ):
        try:
            from backend.authentication import restore_user_dataset

            restore_user_dataset(user_id)

            source_df = st.session_state.get(
                "cleaned_sales_dataset"
            )

        except Exception as error:
            st.session_state[
                "dataset_restore_message"
            ] = f"Could not restore dataset: {error}"

    # --------------------------------------------------------
    # DATASET MISSING
    # --------------------------------------------------------

    if (
        source_df is None
        or not isinstance(source_df, pd.DataFrame)
    ):

        message = st.session_state.get(
            "cleaned_dataset_restore_message"
        ) or st.session_state.get(
            "dataset_restore_message"
        )

        st.warning(
            "Your cleaned sales data is not available. "
            "You can retry restoration or prepare your dataset "
            "from the Data Cleaning page."
        )

        if message:
            st.caption(message)

        col1, col2 = st.columns(2, gap="large")

        with col1:
            if st.button(
                "Retry Dataset Restoration",
                key="sa_retry_restore",
                width="stretch",
                type="primary",
            ):

                if user_id:

                    try:
                        from backend.authentication import (
                            restore_user_dataset,
                        )

                        restore_user_dataset(
                            user_id,
                            force=True,
                        )

                        st.rerun()

                    except Exception as error:
                        st.error(
                            f"Restoration failed: {error}"
                        )

                else:
                    st.warning(
                        "Please log in to restore your dataset."
                    )

        with col2:
            if st.button(
                "Go to Data Cleaning",
                key="sa_go_cleaning",
                width="stretch",
            ):
                _navigate("Data Cleaning")

        _bottom_navigation()
        return

    # --------------------------------------------------------
    # EMPTY DATASET
    # --------------------------------------------------------

    if source_df.empty:

        st.warning(
            "Your cleaned dataset is empty."
        )

        _bottom_navigation()
        return

    # --------------------------------------------------------
    # PREPARE ANALYTICS DATA
    # --------------------------------------------------------

    data_key = dataset_key(source_df)

    analytics_df, error = _cached_analytics_data(
        data_key,
        source_df,
    )

    if error:

        st.error(error)

        _bottom_navigation()
        return

    st.caption(
        f"Source dataset: {len(source_df):,} rows · "
        f"Valid sales records: {len(analytics_df):,} · "
        f"Date coverage: "
        f"{analytics_df['_date'].min():%d %b %Y} – "
        f"{analytics_df['_date'].max():%d %b %Y}"
    )

    # --------------------------------------------------------
    # FILTER DATA
    # --------------------------------------------------------

    filtered_df, filter_key = _filter_panel(
        analytics_df,
        data_key,
    )

    if filtered_df.empty:

        st.warning(
            "No records match the selected filters. "
            "Adjust or reset the filters."
        )

        _bottom_navigation()
        return

    # --------------------------------------------------------
    # ANALYTICS TABS
    # --------------------------------------------------------

    # Streamlit drops the state of widgets that are not drawn, so keep the
    # transaction search while another tab is open.
    if "sa_transaction_search" in st.session_state:
        st.session_state["sa_transaction_search"] = (
            st.session_state["sa_transaction_search"]
        )

    # Only the open tab is built, instead of all five on every click.
    tabs = st.tabs(
        [
            "📊 Overview",
            "📦 Products & Markets",
            "👥 Customers",
            "🧾 Transactions",
            "📄 Reports",
        ],
        key="sa_tabs",
        on_change="rerun",
    )

    sections = [
        _overview_tab,
        _products_markets_tab,
        _customers_tab,
        _transactions_tab,
        _reports_tab,
    ]

    for tab, show_section in zip(tabs, sections):
        if tab.open:
            with tab:
                show_section(filtered_df, filter_key)

    # --------------------------------------------------------
    # BOTTOM NAVIGATION
    # --------------------------------------------------------

    _bottom_navigation()
