import base64
import html
import logging
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st

from backend.authentication import logout_user
from backend.dates import parse_dates
from frontend.components.data_cache import dataset_key
from frontend.components.shell import (
    apply_shell,
    render_brand,
    render_hero,
    render_section,
)
from frontend.components.ui import render_footer, render_html


# Page, Material icon, menu label.
NAV_ITEMS = [
    ("Dashboard", "home", "Dashboard"),
    ("Data Upload", "upload", "Upload Dataset"),
    ("Data Cleaning", "auto_awesome", "Data Cleaning"),
    ("Sales Analytics", "bar_chart", "Sales Analytics"),
    ("Sales Forecasting", "trending_up", "Sales Forecast"),
    ("Customer Segmentation", "group", "Customer Segments"),
    ("Business Insights", "lightbulb", "Business Insights"),
]

ICON_PATHS = {
    "money": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/>',
    "rows": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    "calendar": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    "chart": '<path d="M18 20V10M12 20V4M6 20v-6"/>',
    "trend": '<path d="M22 7l-8.5 8.5-5-5L2 17M16 7h6v6"/>',
    "spark": '<path d="M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8z"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-2.8 1.17V21a2 2 0 0 1-4 0v-.09a1.65 1.65 0 0 0-2.8-1.17l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 3.1 14H3a2 2 0 0 1 0-4h.09a1.65 1.65 0 0 0 1.17-2.8l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 10 3.1V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 2.8 1.17l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 20.9 10H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
}

KPIS = [
    ("Total Records", "rows"),
    ("Total Revenue", "money"),
    ("Unique Customers", "users"),
    ("Date Range", "calendar"),
]

# Page, button key, icon, description, button label.
MODULES = [
    (
        "Data Upload",
        "dashboard_upload_dataset",
        "upload",
        "Add your sales file from Excel or CSV. This is where everything starts.",
        "Upload Dataset",
    ),
    (
        "Data Cleaning",
        "open_data_cleaning",
        "file",
        "Find repeated, cancelled or incomplete sales and set them aside.",
        "Open Data Cleaning",
    ),
    (
        "Sales Analytics",
        "open_sales_analytics",
        "chart",
        "See your best-selling products, busiest days and monthly sales.",
        "Open Sales Analytics",
    ),
    (
        "Sales Forecasting",
        "open_sales_forecasting",
        "trend",
        "Get an estimate of upcoming sales so you can plan your stock.",
        "Open Sales Forecasting",
    ),
    (
        "Customer Segmentation",
        "open_customer_segmentation",
        "users",
        "Know your top spenders, regular buyers and customers drifting away.",
        "Open Customer Segmentation",
    ),
    (
        "Business Insights",
        "open_business_insights",
        "spark",
        "Read simple findings about your store and ideas to help it grow.",
        "Open Business Insights",
    ),
]

THEMES = {
    False: {
        "bg": "#F4F3F9",
        "surface": "#FFFFFF",
        "soft": "#F2EEFC",
        "ink": "#18132B",
        "muted": "#5E5775",
        "line": "#E1DCF0",
        "accent": "#6A38D0",
        "accent_alt": "#D63A7A",
        "hero": "linear-gradient(125deg, #1E123B 0%, #441E7E 58%, #6A38D0 100%)",
        "pill_bg": "rgba(255, 255, 255, 0.12)",
        "pill_fg": "#F7B2CE",
        "hero_sub": "#E2D9F8",
        "bar_dim": "rgba(255, 255, 255, 0.28)",
        "bar_hi": "#F27BAA",
    },
    True: {
        "bg": "#090612",
        "surface": "#140E27",
        "soft": "#1F153B",
        "ink": "#F6F3FF",
        "muted": "#A99EC9",
        "line": "#2E2252",
        "accent": "#9D7BFF",
        "accent_alt": "#FF6BA6",
        "hero": "linear-gradient(125deg, #140B29 0%, #2D145C 52%, #5A238F 100%)",
        "pill_bg": "rgba(56, 232, 209, 0.14)",
        "pill_fg": "#5EF2DF",
        "hero_sub": "#D7CEEF",
        "bar_dim": "rgba(157, 123, 255, 0.32)",
        "bar_hi": "#38E8D1",
    },
}

CSS = """
.stApp, .stApp button, .stApp p, .stApp div[class^="dv-"] {
    font-family: 'Manrope', sans-serif;
}

/* Leave room for the button that opens the sidebar. */
.stApp:has([data-testid="stExpandSidebarButton"]) .st-key-dv_top_bar {
    padding-left: 36px;
}

[data-testid="stExpandSidebarButton"] * {
    color: var(--muted) !important;
}

.dv-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    font-weight: 800;
    font-size: 17px;
}

.dv-status {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 4px 11px;
    border: 1px solid rgba(255, 255, 255, .24);
    border-radius: 999px;
    background: rgba(255, 255, 255, .1);
    color: #FFFFFF;
    font-size: 12px;
    font-weight: 700;
}

.dv-status i {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #C9BDE6;
}

.dv-status.uploaded i { background: #FFAD42; }
.dv-status.cleaned i { background: #38E8D1; }

.dv-bars {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    height: 84px;
    flex: none;
}

.dv-bars i {
    width: 16px;
    border-radius: 6px 6px 2px 2px;
    background: var(--bar_dim);
}

.dv-bars i:last-child {
    background: var(--bar_hi);
}

.dv-kpi {
    background: var(--surface);
    border: 1.5px solid var(--outline);
    border-radius: 16px;
    padding: 15px 18px;
    box-shadow: 0 2px 8px rgba(6, 3, 15, .06);
    transition: transform .18s ease, border-color .18s ease,
                box-shadow .18s ease;
}

.dv-kpi:hover {
    transform: translateY(-3px);
    border-color: var(--accent);
    box-shadow: 0 8px 18px color-mix(in srgb, var(--accent) 24%, transparent);
}

.dv-kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    min-height: 40px;
    line-height: 1.3;
    font-size: 13.5px;
    font-weight: 700;
    color: var(--muted);
}

.dv-kpi-icon {
    width: 32px;
    height: 32px;
    border-radius: 9px;
    background: var(--soft);
    color: var(--accent);
    border: 1px solid var(--outline);
    display: grid;
    place-items: center;
    flex: none;
}

.dv-kpi b {
    display: block;
    font-size: clamp(22px, 2.1vw, 30px);
    font-weight: 800;
    color: var(--ink);
    line-height: 1.25;
    min-height: 38px;
    margin: 2px 0;
    overflow-wrap: anywhere;
}

.dv-kpi b.text {
    display: flex;
    align-items: center;
    font-size: clamp(15px, 1.35vw, 18px);
}

.dv-kpi.empty {
    border-style: dashed;
    box-shadow: none;
}

.dv-kpi.empty b {
    color: var(--muted);
}

.dv-kpi small {
    color: var(--muted);
    font-size: 12px;
}

.stApp [class*="st-key-dv_card_"] {
    gap: 14px !important;
    padding: 18px;
    background: var(--surface);
    border: 1.5px solid var(--outline);
    border-radius: 16px;
    box-shadow: 0 2px 8px rgba(6, 3, 15, .06);
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}

.stApp [class*="st-key-dv_card_"]:hover {
    transform: translateY(-3px);
    border-color: var(--accent);
    box-shadow: 0 8px 18px color-mix(in srgb, var(--accent) 22%, transparent);
}

.stApp [class*="st-key-dv_card_"] > :last-child {
    margin-top: auto;
}

.dv-icon {
    width: 42px;
    height: 42px;
    border-radius: 11px;
    background: var(--soft);
    color: var(--accent);
    border: 1px solid var(--outline);
    display: grid;
    place-items: center;
    flex: none;
}

.dv-tool h3 {
    font-size: 17.5px;
    font-weight: 800;
    color: var(--ink);
    margin: 12px 0 3px;
    padding: 0;
}

.dv-tool p {
    font-size: 13.5px;
    color: var(--muted);
    line-height: 1.55;
    margin: 0;
}

/* Feedback card. It shares the border and hover lift of the cards above. */
.stApp [class*="st-key-dv_card_"].st-key-dv_card_feedback {
    margin-top: 10px;
    padding: 22px 24px !important;
    border-radius: 18px !important;
}

.dv-feedback h3 {
    margin: 0;
    padding: 0;
    color: var(--ink);
    font-size: 19px;
    font-weight: 800;
    line-height: 1.35;
}

.dv-feedback p {
    margin: 3px 0 0;
    color: var(--muted);
    font-size: 13.5px;
    line-height: 1.55;
}

.stApp .st-key-dv_card_feedback [data-testid="stFeedback"] [role="radio"] {
    flex: none;
    width: 36px !important;
    min-width: 36px;
    height: 36px !important;
    padding: 0;
}

/* Chosen stars are images with a wider margin than the outline icon. */
.stApp .st-key-dv_card_feedback [data-testid="stFeedback"] [data-testid="stImageIcon"] {
    width: 31px;
    height: 31px;
    max-width: none;
}

.stApp .st-key-dv_card_feedback [data-testid="stFeedback"] [role="radio"] [data-testid="stIconMaterial"] {
    font-size: 28px;
    width: 28px;
    height: 28px;
}

.stApp .st-key-dv_card_feedback [data-testid="stFeedback"] [role="radio"][aria-checked="false"]:not(:hover) {
    color: var(--muted);
}

.stApp .st-key-dv_card_feedback [data-testid="stWidgetLabel"] p {
    color: var(--ink) !important;
    font-size: 13.5px;
    font-weight: 700;
}

.stApp .st-key-dv_card_feedback [data-testid="stTextAreaRootElement"] {
    border: 1.5px solid var(--dvx-edge) !important;
    border-radius: 12px !important;
    background: var(--soft) !important;
}

.stApp .st-key-dv_card_feedback [data-testid="stTextAreaRootElement"]:focus-within {
    border-color: var(--accent) !important;
}

.stApp .st-key-dv_card_feedback textarea {
    background: transparent !important;
    color: var(--ink) !important;
    caret-color: var(--ink);
}

.stApp .st-key-dv_card_feedback textarea::placeholder {
    color: var(--muted) !important;
    opacity: 1;
}

.stApp .st-key-dv_card_feedback [data-testid="stFormSubmitButton"] button {
    min-height: 46px;
    border: 0 !important;
    border-radius: 12px !important;
    background: linear-gradient(95deg, #6A38D0, #D63A7A) !important;
    transition: transform .22s ease, box-shadow .22s ease;
}

.stApp .st-key-dv_card_feedback [data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
    font-weight: 800;
}

.stApp .st-key-dv_card_feedback [data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 20px color-mix(in srgb, var(--accent) 30%, transparent);
}

.stApp .st-key-dv_card_feedback [data-testid="InputInstructions"],
.stApp .st-key-dv_card_feedback [data-testid="InputInstructions"] * {
    color: var(--muted) !important;
}

@media (max-width: 700px) {
    .stApp .st-key-dv_card_feedback [data-testid="stHorizontalBlock"] {
        gap: 16px;
    }
}

/* Sidebar: always dark, in both light and dark mode. */
html body section[data-testid="stSidebar"],
html body section[data-testid="stSidebar"] > div {
    background: linear-gradient(180deg, #150C2A 0%, #0B0617 100%) !important;
}

section[data-testid="stSidebar"] {
    border-right: 1px solid #2C2050;
}

section[data-testid="stSidebar"][aria-expanded="true"] {
    min-width: 276px;
}

section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] * {
    color: #B9AFD6 !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 5px !important;
}

.dv-side {
    color: #F6F3FF;
    margin-bottom: 12px;
    padding-bottom: 18px;
    border-bottom: 1px solid #2C2050;
}

.dv-side div {
    line-height: 1.25;
}

.dv-side small {
    display: block;
    margin-top: 3px;
    color: #A79BCB;
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: .11em;
    text-transform: uppercase;
    white-space: nowrap;
}

html body .stApp section[data-testid="stSidebar"] .stButton button {
    justify-content: flex-start;
    min-height: 42px;
    padding: 8px 13px;
    border: 1px solid transparent !important;
    border-radius: 11px !important;
    background: transparent !important;
    color: #CFC5EA !important;
    text-align: left;
    box-shadow: none;
}

html body .stApp section[data-testid="stSidebar"] .stButton button > div,
html body .stApp section[data-testid="stSidebar"] .stButton button > div > span {
    justify-content: flex-start;
    gap: 11px;
    width: 100%;
}

html body .stApp section[data-testid="stSidebar"] .stButton button p {
    color: inherit !important;
    font-size: 14px;
    font-weight: 600;
}

html body .stApp section[data-testid="stSidebar"] .stButton [data-testid="stIconMaterial"] {
    font-size: 20px;
}

html body .stApp section[data-testid="stSidebar"] .stButton button:hover {
    transform: none;
    border-color: #3D2D6B !important;
    background: rgba(157, 123, 255, .12) !important;
    color: #FFFFFF !important;
    box-shadow: none;
}

html body .stApp section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"],
html body .stApp section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"]:hover {
    border-color: rgba(240, 150, 255, .6) !important;
    background: linear-gradient(95deg, #7C3AED, #C026D3) !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 16px rgba(176, 58, 230, .42);
}

section[data-testid="stSidebar"] .st-key-dashboard_sidebar_logout {
    margin-top: 12px;
    padding-top: 17px;
    border-top: 1px solid #2C2050;
}

html body .stApp section[data-testid="stSidebar"] .st-key-dashboard_sidebar_logout button {
    border-color: rgba(251, 113, 133, .3) !important;
    background: rgba(190, 24, 60, .17) !important;
    color: #FDA4B5 !important;
}

html body .stApp section[data-testid="stSidebar"] .st-key-dashboard_sidebar_logout button:hover {
    border-color: rgba(251, 113, 133, .6) !important;
    background: rgba(190, 24, 60, .32) !important;
    color: #FFE1E7 !important;
}

.dv-user {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-top: 12px;
    padding: 11px 12px;
    border: 1px solid #2C2050;
    border-radius: 13px;
    background: rgba(157, 123, 255, .07);
}

.dv-user-text {
    flex: 1;
    min-width: 0;
    line-height: 1.3;
}

.dv-user-text strong {
    display: block;
    overflow: hidden;
    color: #F6F3FF;
    font-size: 13.5px;
    font-weight: 700;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.dv-user-text small {
    color: #A79BCB;
    font-size: 11.5px;
}

.dv-avatar {
    position: relative;
    display: grid;
    place-items: center;
    flex: none;
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: linear-gradient(135deg, #D63A7A, #7C3AED);
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 800;
}

.dv-avatar::after {
    content: "";
    position: absolute;
    right: -1px;
    bottom: -1px;
    width: 11px;
    height: 11px;
    border: 2px solid #150C2A;
    border-radius: 50%;
    background: #34D399;
}

@media (max-width: 700px) {
    .dv-bars {
        display: none;
    }
}

@media (prefers-reduced-motion: reduce) {
    html body .stApp * {
        transition: none !important;
    }

    html body .stApp *:hover {
        transform: none !important;
    }
}
"""


# ==================================================
# HTML AND ICON HELPERS
# ==================================================

def _render(markup: str):
    render_html(markup)


def _svg_img(svg_code: str, width: int, height: int) -> str:
    b64 = base64.b64encode(svg_code.strip().encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" '
        f'style="display:block;flex-shrink:0;" alt="" />'
    )


def _datavision_logo(size: int = 34) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">
        <defs>
            <linearGradient id="dvRegBg" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#24113D"/>
                <stop offset="52%" stop-color="#713BDB"/>
                <stop offset="100%" stop-color="#F04491"/>
            </linearGradient>
            <linearGradient id="dvRegLine" x1="11" y1="28" x2="36" y2="12" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#42D8C5"/>
                <stop offset="100%" stop-color="#FFAD42"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvRegBg)"/>
        <rect x="2.8" y="2.8" width="42.4" height="42.4" rx="12.2" stroke="rgba(255,255,255,0.3)" stroke-width="1.3"/>
        <path d="M9.5 19.5C13.6 13.4 18.7 10.8 24 10.8C29.3 10.8 34.4 13.4 38.5 19.5"
              stroke="rgba(255,255,255,0.42)" stroke-width="1.8" stroke-linecap="round"/>
        <rect x="12" y="26" width="5" height="11" rx="2.5" fill="#FFFFFF"/>
        <rect x="21.5" y="20.5" width="5" height="16.5" rx="2.5" fill="#42D8C5"/>
        <rect x="31" y="15.5" width="5" height="21.5" rx="2.5" fill="#FFAD42"/>
        <path d="M14.5 23.5L24 18L33.5 13" stroke="url(#dvRegLine)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="14.5" cy="23.5" r="2.2" fill="#FFFFFF"/>
        <circle cx="24" cy="18" r="2.2" fill="#42D8C5"/>
        <circle cx="33.5" cy="13" r="2.4" fill="#FFAD42"/>
        <path d="M36.5 6.8L37.3 9L39.5 9.8L37.3 10.6L36.5 12.8L35.7 10.6L33.5 9.8L35.7 9L36.5 6.8Z" fill="#FFFFFF"/>
    </svg>
    """
    return _svg_img(svg, size, size)


def _svg_icon(kind: str, size: int = 19, color: str = "accent") -> str:
    """An icon in a theme or CSS colour. st.html removes inline SVG, so use an image."""

    theme = THEMES[bool(st.session_state.get("dashboard_dark_mode"))]
    stroke = theme.get(color, color)

    return _svg_img(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{stroke}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICON_PATHS[kind]}</svg>',
        size,
        size,
    )


# ==================================================
# DASHBOARD KPI CALCULATIONS
# ==================================================

def _find_column(df, possible_names):
    """Find a dataset column using common column names."""

    columns = {
        str(col).strip().lower().replace(" ", "").replace("_", ""): col
        for col in df.columns
    }

    for name in possible_names:
        normalized = name.strip().lower().replace(" ", "").replace("_", "")

        if normalized in columns:
            return columns[normalized]

    return None


def _summarise_dataset(df):
    """Total records, revenue, unique customers and date range."""

    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        return None

    revenue_col = _find_column(
        df,
        [
            "revenue",
            "sales",
            "total_sales",
            "total_revenue",
            "amount",
            "total_amount",
            "total_price",
        ],
    )
    quantity_col = _find_column(df, ["quantity", "qty", "items"])
    price_col = _find_column(df, ["unit_price", "price", "selling_price"])
    customer_col = _find_column(df, ["customer_id", "client_id", "customer"])
    date_col = _find_column(
        df, ["invoice_date", "order_date", "date", "transaction_date"]
    )

    revenue = None

    if revenue_col is not None:
        revenue = pd.to_numeric(df[revenue_col], errors="coerce").sum()
    elif quantity_col is not None and price_col is not None:
        revenue = (
            pd.to_numeric(df[quantity_col], errors="coerce")
            * pd.to_numeric(df[price_col], errors="coerce")
        ).sum()

    first_date = last_date = None

    if date_col is not None:
        dates = parse_dates(df[date_col]).dropna()

        if not dates.empty:
            first_date, last_date = dates.min(), dates.max()

    return {
        "records": len(df),
        "revenue": revenue,
        "customers": (
            df[customer_col].nunique() if customer_col is not None else None
        ),
        "first_date": first_date,
        "last_date": last_date,
    }


@st.cache_data(scope="session", max_entries=4, show_spinner=False)
def _cached_summary(key, _df):
    return _summarise_dataset(_df)


def _format_currency(value):
    if value is None or not np.isfinite(value):
        return "N/A"

    return f"{value:,.2f}"


def _format_number(value):
    if value is None:
        return "N/A"

    return f"{value:,.0f}"


def _format_date_range(first, last):
    if first is None or last is None:
        return "N/A"

    start = f"{first.day} {first:%b}"

    if first.year != last.year:
        start += f" {first.year}"

    return f"{start} – {last.day} {last:%b %Y}"


# ==================================================
# DATASET STATUS
# ==================================================

def _has_records(df):
    return isinstance(df, pd.DataFrame) and not df.empty


def _dataset_stage():
    """Return "empty", "uploaded", "outdated" or "cleaned".

    "outdated" means a different file was uploaded after the last cleaning.
    """

    uploaded = st.session_state.get("uploaded_dataset")

    if _has_records(st.session_state.get("cleaned_sales_dataset")):
        cleaned_key = st.session_state.get("cleaning_dataset_key")

        if (
            cleaned_key
            and _has_records(uploaded)
            and dataset_key(uploaded) not in cleaned_key
        ):
            return "outdated"

        return "cleaned"

    return "uploaded" if _has_records(uploaded) else "empty"


STATUS_BADGES = {
    "empty": ("", "No Dataset Uploaded"),
    "uploaded": ("uploaded", "Dataset Ready"),
    "outdated": ("uploaded", "Dataset Ready"),
    "cleaned": ("cleaned", "Cleaned & Ready"),
}


# ==================================================
# THEME
# ==================================================

def _inject_dashboard_css(is_dark: bool):
    tokens = "".join(
        f"--{name}:{value};"
        for name, value in THEMES[is_dark].items()
    )

    tokens += f"--outline:{THEMES[is_dark]['line']};"

    font = (
        "@import url('https://fonts.googleapis.com/css2?"
        "family=Manrope:wght@400;600;700;800&display=swap');"
    )

    _render(f"<style>{font}\n:root{{{tokens}}}\n{CSS}</style>")
    apply_shell(sidebar=True)


# ==================================================
# NAVIGATION
# ==================================================

def _navigate(page: str):
    st.session_state["page"] = page
    st.rerun()


def _handle_logout():
    result = logout_user()

    if result.get("success"):
        st.session_state["user"] = None
        st.session_state["page"] = "Login"
        st.rerun()
    else:
        st.error(result.get("message", "Could not sign out."))


# ==================================================
# DASHBOARD COMPONENTS
# ==================================================

def _render_sidebar(display_name: str, initials: str):
    with st.sidebar:
        _render(
            '<div class="dv-brand dv-side">'
            f'{_datavision_logo(38)}'
            '<div>DataVision AI'
            '<small>Business Intelligence Suite</small></div></div>'
        )

        current_page = st.session_state.get("page", "Dashboard")

        for page_name, icon, label in NAV_ITEMS:
            key = f"nav_{page_name.lower().replace(' ', '_')}"

            if st.button(
                label,
                key=key,
                icon=f":material/{icon}:",
                width="stretch",
                type="primary" if page_name == current_page else "secondary",
            ):
                if page_name != current_page:
                    _navigate(page_name)

        if st.button(
            "Sign Out",
            key="dashboard_sidebar_logout",
            icon=":material/logout:",
            width="stretch",
        ):
            _handle_logout()

        _render(
            '<div class="dv-user">'
            f'<span class="dv-avatar">{initials}</span>'
            f'<div class="dv-user-text"><strong>{display_name}</strong>'
            '<small>Active Session</small></div>'
            f'{_svg_icon("gear", 17, "#8F83B5")}</div>'
        )


def _render_module(page: str, key: str, icon: str, description: str, button: str):
    card_key = f"dv_card_{page.lower().replace(' ', '_')}"

    with st.container(key=card_key, height="stretch"):
        _render(
            '<div class="dv-tool">'
            f'<div class="dv-icon">{_svg_icon(icon, 21)}</div>'
            f'<h3>{html.escape(page)}</h3>'
            f'<p>{html.escape(description)}</p>'
            '</div>'
        )

        if st.button(button, key=key, width="stretch"):
            _navigate(page)


def _render_kpi_cards(summary, stage: str):
    """Show the dataset summary, or placeholders until there is one."""

    if summary is None:
        prompt = (
            "Upload your sales data to see this"
            if stage == "empty"
            else "Clean your data to see this"
        )
        cards = [("—", prompt)] * len(KPIS)
    else:
        first, last = summary["first_date"], summary["last_date"]
        days = (last.normalize() - first.normalize()).days + 1 if first else 0

        cards = [
            (_format_number(summary["records"]), "Clean sales records"),
            (_format_currency(summary["revenue"]), "Total value of those sales"),
            (_format_number(summary["customers"]), "Customers who bought"),
            (
                _format_date_range(first, last),
                f"{days:,} day{'s' if days != 1 else ''} of sales"
                if days
                else "No dates found in your data",
            ),
        ]

    for col, (label, icon), (value, note) in zip(
        st.columns(4, gap="small"), KPIS, cards
    ):
        text_value = summary is not None and label == "Date Range"

        with col:
            _render(
                f'<div class="dv-kpi{" empty" if summary is None else ""}">'
                f'<div class="dv-kpi-top"><span>{html.escape(label)}</span>'
                f'<span class="dv-kpi-icon">{_svg_icon(icon, 16)}</span></div>'
                f'<b{" class=text" if text_value else ""}>{html.escape(value)}</b>'
                f'<small>{html.escape(note)}</small>'
                '</div>'
            )


# ==================================================
# FEEDBACK
# ==================================================

def _save_feedback(rating_key: str, comment_key: str):
    """Save the feedback to Supabase and keep a copy in this session."""

    stars = st.session_state.get(rating_key)

    if stars is None:
        st.session_state["dv_feedback_result"] = "no_rating"
        return

    rating = stars + 1  # st.feedback counts from 0
    comment = (st.session_state.get(comment_key) or "").strip()
    user = st.session_state.get("user") or {}

    try:
        from database.feedback_queries import insert_feedback

        insert_feedback(user.get("email"), rating, comment)
    except Exception:
        logging.getLogger(__name__).exception("Could not save feedback")
        st.session_state["dv_feedback_result"] = "failed"
        return

    st.session_state.setdefault("user_feedback", []).append(
        {
            "rating": rating,
            "comment": comment,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }
    )

    st.session_state["dv_feedback_result"] = "saved"


def _render_feedback():
    # New keys after each submission give an empty form.
    count = len(st.session_state.get("user_feedback", []))
    rating_key = f"dv_feedback_rating_{count}"
    comment_key = f"dv_feedback_comment_{count}"

    with st.container(key="dv_card_feedback"):
        with st.form("dv_feedback_form", border=False):
            rating_col, comment_col = st.columns([1, 2], gap="large")

            with rating_col:
                _render(
                    '<div class="dv-feedback"><h3>Share Your Feedback</h3>'
                    '<p>Help us improve DataVision AI.</p></div>'
                )
                st.feedback("stars", key=rating_key)

            with comment_col:
                st.text_area(
                    "What did you like or what should we improve?",
                    key=comment_key,
                    height=90,
                    max_chars=500,
                    placeholder="Write a short comment (optional)",
                )
                st.form_submit_button(
                    "Submit Feedback",
                    key="dv_feedback_submit",
                    type="primary",
                    width="stretch",
                    on_click=_save_feedback,
                    args=(rating_key, comment_key),
                )

        result = st.session_state.pop("dv_feedback_result", None)

        if result == "saved":
            st.success("Thanks for your feedback!")
        elif result == "no_rating":
            st.warning("Please choose a star rating first.")
        elif result == "failed":
            st.error("Your feedback could not be saved. Please try again.")


# ==================================================
# MAIN DASHBOARD
# ==================================================

def show_dashboard_page():

    user = st.session_state.get("user")

    if not user:
        st.session_state["page"] = "Login"
        st.rerun()
        return

    st.session_state.setdefault("dashboard_dark_mode", False)

    is_dark = st.session_state["dashboard_dark_mode"]

    profile = st.session_state.get("user_profile") or {}

    raw_name = (
        profile.get("full_name")
        or user.get("full_name")
        or user.get("username")
        or (user.get("email") or "Store Owner").split("@")[0]
    )

    clean_name = (
        str(raw_name)
        .replace(".", " ")
        .replace("_", " ")
        .strip()
        .title()
        or "Store Owner"
    )

    display_name = html.escape(clean_name)

    initials = html.escape(
        "".join(
            part[0]
            for part in clean_name.split()[:2]
        ).upper()
    )

    _inject_dashboard_css(is_dark)

    _render_sidebar(display_name, initials)

    # --------------------------------------------------
    # TOP BAR
    # --------------------------------------------------

    with st.container(key="dv_top_bar"):
        action_col, brand_col = st.columns(2, vertical_alignment="center")

    with brand_col:
        render_brand()

    with action_col, st.container(horizontal=True, gap="small"):
        if st.button(
            "Light mode" if is_dark else "Dark mode",
            key="dashboard_theme_btn",
            width=140,
        ):
            st.session_state["dashboard_dark_mode"] = not is_dark
            st.rerun()

        if st.button(
            "Sign Out",
            key="dashboard_top_logout",
            width=120,
        ):
            _handle_logout()

    # --------------------------------------------------
    # HERO
    # --------------------------------------------------

    stage = _dataset_stage()
    status_class, status_label = STATUS_BADGES[stage]

    bars = "".join(
        f'<i style="height:{height}%"></i>'
        for height in (34, 52, 45, 70, 62, 100)
    )

    render_hero(
        "Retail Analytics Workspace",
        f"Welcome back, {clean_name}",
        "See your sales, forecasts and customer trends at a glance, and open any tool below.",
        badge_html=(
            f'<span class="dv-status {status_class}"><i></i>'
            f"{html.escape(status_label)}</span>"
        ),
        art_html=f'<div class="dv-bars" aria-hidden="true">{bars}</div>',
    )

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    cleaned_df = st.session_state.get("cleaned_sales_dataset")

    summary = (
        _cached_summary(dataset_key(cleaned_df), cleaned_df)
        if _has_records(cleaned_df)
        else None
    )

    render_section(
        "Your business at a glance",
        "These numbers are from your previous file. Clean the new one to update them."
        if stage == "outdated"
        else "Key numbers from your cleaned sales data.",
    )
    _render_kpi_cards(summary, stage)

    # --------------------------------------------------
    # MODULES
    # --------------------------------------------------

    render_section(
        "Explore your workspace",
        "Choose where you want to go.",
    )

    for start in range(0, len(MODULES), 3):
        for col, module in zip(
            st.columns(3, gap="small"), MODULES[start:start + 3]
        ):
            with col:
                _render_module(*module)

    # --------------------------------------------------
    # FEEDBACK
    # --------------------------------------------------

    _render_feedback()

    # --------------------------------------------------
    # FOOTER
    # --------------------------------------------------

    render_footer()
