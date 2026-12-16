import base64
import html

import numpy as np
import pandas as pd
import streamlit as st

from backend.authentication import logout_user


NAV_ITEMS = [
    ("Dashboard", "home", "Dashboard"),
    ("Data Upload", "upload", "Upload Dataset"),
    ("Data Cleaning", "file", "Data Cleaning"),
    ("Sales Analytics", "chart", "Sales Analytics"),
    ("Sales Forecasting", "trend", "Sales Forecast"),
    ("Customer Segmentation", "users", "Customer Segments"),
    ("Business Insights", "spark", "Business Insights"),
]

ICON_PATHS = {
    "money": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/>',
    "box": '<path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    "avg": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 14l3-3 2 2 4-4"/>',
    "chart": '<path d="M18 20V10M12 20V4M6 20v-6"/>',
    "trend": '<path d="M22 7l-8.5 8.5-5-5L2 17M16 7h6v6"/>',
    "spark": '<path d="M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8z"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
}

KPIS = [
    ("Total Revenue", "money"),
    ("Total Orders", "box"),
    ("Active Customers", "users"),
    ("Average Order Value", "avg"),
]

MODULES = [
    (
        "Data Cleaning",
        "open_data_cleaning",
        "file",
        "Review uploaded sales records, identify issues, and prepare reliable data for analysis.",
        ("Duplicate records", "Returns review", "Clean sales data"),
    ),
    (
        "Sales Analytics",
        "open_sales_analytics",
        "chart",
        "Analyze top-performing products, daily revenue trends, and monthly sales growth.",
        ("Top products", "Revenue trends", "Monthly growth"),
    ),
    (
        "Sales Forecasting",
        "open_sales_forecasting",
        "trend",
        "Project upcoming demand to guide inventory planning and stock allocation.",
        ("Demand projections", "Stock planning", "Seasonal shifts"),
    ),
    (
        "Customer Segmentation",
        "open_customer_segmentation",
        "users",
        "Identify repeat buyers, first-time customers, and high-value accounts.",
        ("Repeat buyers", "New shoppers", "VIP cohorts"),
    ),
    (
        "Business Insights",
        "open_business_insights",
        "spark",
        "Review structured findings and practical growth opportunities for your store.",
        ("Key findings", "Action items", "Growth plays"),
    ),
]

THEMES = {
    False: {
        "bg": "#F4F3F9",
        "surface": "#FFFFFF",
        "soft": "#EFEBF9",
        "ink": "#18132B",
        "muted": "#5E5775",
        "line": "#E1DCF0",
        "accent": "#6A38D0",
        "accent_alt": "#D63A7A",
        "side": "#1B1133",
        "hero": "linear-gradient(125deg, #1E123B 0%, #441E7E 58%, #6A38D0 100%)",
        "pill_bg": "rgba(255, 255, 255, 0.12)",
        "pill_fg": "#F7B2CE",
        "hero_sub": "#E2D9F8",
        "bar_dim": "rgba(255, 255, 255, 0.28)",
        "bar_hi": "#F27BAA",
    },
    True: {
        "bg": "#090612",
        "surface": "#130D24",
        "soft": "#1D1436",
        "ink": "#F6F3FF",
        "muted": "#A99EC9",
        "line": "#2A1F4A",
        "accent": "#9D7BFF",
        "accent_alt": "#FF6BA6",
        "side": "#07040E",
        "hero": "linear-gradient(125deg, #140B29 0%, #2D145C 52%, #5A238F 100%)",
        "pill_bg": "rgba(56, 232, 209, 0.14)",
        "pill_fg": "#5EF2DF",
        "hero_sub": "#D7CEEF",
        "bar_dim": "rgba(157, 123, 255, 0.32)",
        "bar_hi": "#38E8D1",
    },
}

CSS = """
html body .stApp {
    background: var(--bg);
    color: var(--ink);
}

.stApp, .stApp button, .stApp p, .stApp div[class^="dv-"] {
    font-family: 'Manrope', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

div[data-testid="stDecoration"], #MainMenu, .stAppDeployButton {
    display: none;
}

div[data-testid="stMainBlockContainer"] {
    max-width: 1240px;
    padding: 2.75rem 2rem 2rem;
}

section[data-testid="stSidebar"] {
    background: var(--side);
}

section[data-testid="stSidebar"][aria-expanded="true"] {
    min-width: 264px;
}

.dv-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    font-weight: 800;
    font-size: 17px;
}

.dv-side {
    color: #F6F3FF;
    padding-bottom: 16px;
    margin-bottom: 6px;
    border-bottom: 1px solid #2A1F4A;
}

.dv-user {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #F6F3FF;
    font-weight: 700;
    margin-top: 16px;
    padding-top: 14px;
    border-top: 1px solid #2A1F4A;
    overflow-wrap: anywhere;
}

.dv-avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--accent_alt), var(--accent));
    color: #FFFFFF;
    display: grid;
    place-items: center;
    flex: none;
    font-size: 13px;
}

html body .stApp .stButton button {
    min-height: 42px;
    border-radius: 10px;
    font-weight: 700;
    background: var(--surface);
    color: var(--ink);
    border: 1.5px solid var(--outline);
    transition: transform .18s ease, box-shadow .18s ease,
                background .18s ease, border-color .18s ease;
}

html body .stApp .stButton button:hover {
    transform: translateY(-2px);
    border-color: var(--accent);
    background: var(--soft);
    box-shadow: 0 8px 18px color-mix(in srgb, var(--accent) 24%, transparent);
}

html body .stApp .stButton button:focus-visible {
    outline: 3px solid var(--accent);
    outline-offset: 2px;
}

html body .stApp section[data-testid="stSidebar"] .stButton button {
    justify-content: flex-start;
    background: transparent;
    border-color: #2A1F4A;
    color: #D9D0F2;
}

html body .stApp section[data-testid="stSidebar"] .stButton button:hover {
    background: #1D1436;
    color: #FFFFFF;
    border-color: var(--accent_alt);
}

html body .stApp section[data-testid="stSidebar"] .st-key-nav_dashboard button {
    background: #271A4A;
    border-color: var(--accent);
    color: #FFFFFF;
    box-shadow: inset 3px 0 0 var(--accent_alt);
}

html body .stApp section[data-testid="stSidebar"] .st-key-dashboard_sidebar_logout button {
    justify-content: center;
    border-color: #36275E;
    margin-top: 10px;
}

.dv-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 28px;
    background: var(--hero);
    color: #FFFFFF;
    border-radius: 20px;
    padding: 32px 36px;
    border: 1px solid color-mix(in srgb, var(--accent) 32%, transparent);
    box-shadow: 0 14px 30px rgba(8, 4, 20, .35);
}

.dv-hero-pill {
    display: inline-block;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .07em;
    text-transform: uppercase;
    color: var(--pill_fg);
    background: var(--pill_bg);
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 10px;
}

.dv-hero h1 {
    font-size: clamp(25px, 3.2vw, 35px);
    font-weight: 800;
    letter-spacing: -.03em;
    color: #FFFFFF;
    margin: 0 0 8px;
    padding: 0;
    line-height: 1.15;
}

.dv-hero p {
    color: var(--hero_sub);
    max-width: 58ch;
    margin: 0;
    line-height: 1.6;
    font-size: 14.5px;
}

.dv-bars {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    height: 98px;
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

.dv-head {
    margin: 12px 0 0;
    padding: 16px 22px;
    border-left: 5px solid var(--accent);
    background: linear-gradient(90deg, var(--soft), var(--surface) 65%);
    border-top: 1px solid var(--outline);
    border-right: 1px solid var(--outline);
    border-bottom: 1px solid var(--outline);
    border-radius: 14px;
}

.dv-head h2 {
    font-size: 21px;
    font-weight: 800;
    letter-spacing: -.02em;
    color: var(--ink);
    margin: 0;
    padding: 0;
}

.dv-head p {
    font-size: 13.5px;
    color: var(--muted);
    margin: 3px 0 0;
}

.dv-kpi {
    background: var(--surface);
    border: 1.5px solid var(--outline);
    border-radius: 16px;
    padding: 18px 20px;
    min-height: 138px;
    box-shadow: 0 6px 18px rgba(6, 3, 15, .18);
    transition: transform .18s ease, border-color .18s ease,
                box-shadow .18s ease;
}

.dv-kpi:hover {
    transform: translateY(-4px);
    border-color: var(--accent);
    box-shadow: 0 12px 24px color-mix(in srgb, var(--accent) 24%, transparent);
}

.dv-kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    min-height: 36px;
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
    margin: 4px 0;
    overflow-wrap: anywhere;
}

.dv-kpi small {
    color: var(--muted);
    font-size: 12px;
}

.dv-tool {
    background: var(--surface);
    border: 1.5px solid var(--outline);
    border-radius: 18px;
    padding: 22px 24px;
    min-height: 214px;
    box-shadow: 0 6px 18px rgba(6, 3, 15, .18);
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}

.dv-tool:hover {
    transform: translateY(-4px);
    border-color: var(--accent);
    box-shadow: 0 12px 24px color-mix(in srgb, var(--accent) 26%, transparent);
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
    margin: 14px 0 4px;
    padding: 0;
}

.dv-tool p {
    font-size: 13.5px;
    color: var(--muted);
    line-height: 1.55;
    min-height: 42px;
    margin: 0 0 12px;
}

.dv-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
}

.dv-tags span {
    font-size: 11.5px;
    font-weight: 600;
    color: var(--ink);
    background: var(--soft);
    border: 1px solid var(--outline);
    border-radius: 6px;
    padding: 4px 9px;
}

.dv-file {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-top: 14px;
    padding: 20px 22px;
    border: 1.5px dashed var(--accent);
    border-radius: 16px;
    background: linear-gradient(90deg, var(--soft), var(--surface) 75%);
}

.dv-file strong {
    color: var(--ink);
    font-size: 16px;
}

.dv-file div div {
    color: var(--muted);
    font-size: 13.5px;
}

html body .stApp .st-key-dashboard_upload_dataset button {
    background: linear-gradient(95deg, #6A38D0, #D63A7A);
    border-color: transparent;
    color: #FFFFFF;
}

html body .stApp .st-key-dashboard_upload_dataset button:hover {
    background: linear-gradient(95deg, #7B48E2, #E64988);
    color: #FFFFFF;
}

.dv-footer {
    display: flex;
    align-items: center;
    justify-content: center;
    flex-wrap: wrap;
    gap: 9px;
    margin-top: 24px;
    padding: 15px 18px;
    border: 1.5px solid var(--outline);
    border-radius: 14px;
    background: var(--surface);
    color: var(--muted);
    font-size: 13px;
}

.dv-footer strong {
    color: var(--ink);
    font-weight: 800;
}

.dv-brand:not(.dv-side) {
    background: var(--surface);
    padding: 6px 14px 6px 8px;
    border: 1.5px solid var(--outline);
    border-radius: 12px;
}

.dv-user {
    border: 1.5px solid #2A1F4A;
    border-radius: 12px;
    padding: 10px 12px;
}

html body .stApp,
html body [data-testid="stAppViewContainer"],
html body [data-testid="stMain"] {
    background: var(--bg) !important;
}

html body [data-testid="stMainBlockContainer"] {
    background: transparent !important;
    padding-top: 2.5rem !important;
}

[data-testid="stElementContainer"]:has(style) {
    display: none;
}

[data-testid="stMain"] [data-testid="stVerticalBlock"] {
    gap: 1.3rem !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: .8rem !important;
}

[data-testid="stMarkdownContainer"] {
    margin-bottom: 0 !important;
}

.stApp .dv-hero h1,
.stApp .dv-head h2,
.stApp .dv-tool h3 {
    font-family: 'Manrope', sans-serif !important;
}

html body section[data-testid="stSidebar"],
html body section[data-testid="stSidebar"] > div {
    background: var(--side) !important;
}

section[data-testid="stSidebar"] {
    border-right: 1.5px solid var(--outline);
}

@media (max-width: 700px) {
    div[data-testid="stMainBlockContainer"] {
        padding: 2.75rem 1rem 1.5rem;
    }

    .dv-hero {
        padding: 24px 20px;
    }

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
    st.markdown(markup, unsafe_allow_html=True)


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


def _creators_logo(size: int = 19) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <circle cx="9" cy="8.5" r="3" fill="#713BDB"/>
        <path d="M4 18.5C4 15.8 6.2 14 9 14C11.8 14 14 15.8 14 18.5" stroke="#713BDB" stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="16.5" cy="9.5" r="2.5" fill="#F04491"/>
        <path d="M13.5 18.5C13.8 16.5 15.1 15.2 16.8 15.2C18.6 15.2 20 16.6 20 18.5" stroke="#F04491" stroke-width="1.8" stroke-linecap="round"/>
    </svg>
    """
    return _svg_img(svg, size, size)


def _svg_icon(kind: str, size: int = 19) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">'
        f'{ICON_PATHS.get(kind, ICON_PATHS["chart"])}</svg>'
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


def _calculate_dashboard_kpis(df):
    """
    Calculate dashboard KPIs from the cleaned dataset.

    Returns:
        Dictionary containing revenue, orders, customers and AOV.
    """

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
            "totalprice",
            "total_price",
        ],
    )

    quantity_col = _find_column(
        df,
        ["quantity", "qty", "items"],
    )

    price_col = _find_column(
        df,
        ["unitprice", "unit_price", "price", "selling_price"],
    )

    order_col = _find_column(
        df,
        [
            "invoiceno",
            "invoice_no",
            "order_id",
            "orderid",
            "order_number",
        ],
    )

    customer_col = _find_column(
        df,
        [
            "customerid",
            "customer_id",
            "customer id",
            "client_id",
        ],
    )

    # Calculate revenue
    if revenue_col is not None:
        revenue = pd.to_numeric(
            df[revenue_col],
            errors="coerce",
        ).fillna(0).sum()

    elif quantity_col is not None and price_col is not None:
        quantity = pd.to_numeric(
            df[quantity_col],
            errors="coerce",
        ).fillna(0)

        price = pd.to_numeric(
            df[price_col],
            errors="coerce",
        ).fillna(0)

        revenue = (quantity * price).sum()

    else:
        revenue = None

    # Calculate orders
    if order_col is not None:
        orders = df[order_col].dropna().nunique()
    else:
        # Without an order ID, rows are only a proxy for orders.
        orders = len(df)

    # Calculate active customers
    if customer_col is not None:
        active_customers = df[customer_col].dropna().nunique()
    else:
        active_customers = None

    # Calculate average order value
    if revenue is not None and orders > 0:
        average_order_value = revenue / orders
    else:
        average_order_value = None

    return {
        "revenue": revenue,
        "orders": orders,
        "customers": active_customers,
        "average_order_value": average_order_value,
    }


def _format_currency(value):
    if value is None or not np.isfinite(value):
        return "N/A"

    return f"{value:,.2f}"


def _format_number(value):
    if value is None:
        return "N/A"

    return f"{value:,.0f}"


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

def _section_head(title: str, subtitle: str):
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)

    _render(
        f'<div class="dv-head">'
        f'<h2>{safe_title}</h2>'
        f'<p>{safe_subtitle}</p>'
        '</div>'
    )


def _render_sidebar(display_name: str, initials: str):
    with st.sidebar:
        _render(
            '<div class="dv-brand dv-side">'
            f'{_datavision_logo(34)}'
            'DataVision AI</div>'
        )

        current_page = st.session_state.get("page", "Dashboard")

        for page_name, _, label in NAV_ITEMS:
            key = f"nav_{page_name.lower().replace(' ', '_')}"

            if st.button(
                label,
                key=key,
                use_container_width=True,
                type="primary" if page_name == current_page else "secondary",
            ):
                if page_name != current_page:
                    _navigate(page_name)

        if st.button(
            "Sign Out",
            key="dashboard_sidebar_logout",
            use_container_width=True,
        ):
            _handle_logout()

        _render(
            '<div class="dv-user">'
            f'<span class="dv-avatar">{initials}</span>'
            f'{display_name}</div>'
        )


def _render_module(
    page: str,
    key: str,
    icon: str,
    description: str,
    tags: tuple,
):
    safe_page = html.escape(page)
    safe_description = html.escape(description)

    tag_html = "".join(
        f"<span>{html.escape(tag)}</span>"
        for tag in tags
    )

    _render(
        '<div class="dv-tool">'
        f'<div class="dv-icon">{_svg_icon(icon, 21)}</div>'
        f'<h3>{safe_page}</h3>'
        f'<p>{safe_description}</p>'
        f'<div class="dv-tags">{tag_html}</div>'
        '</div>'
    )

    if st.button(
        f"Open {page}",
        key=key,
        use_container_width=True,
    ):
        _navigate(page)


def _render_kpi_cards(kpis):
    """Display calculated KPI values in the dashboard cards."""

    values = [
        _format_currency(kpis["revenue"]),
        _format_number(kpis["orders"]),
        _format_number(kpis["customers"]),
        _format_currency(kpis["average_order_value"]),
    ]

    descriptions = [
        "Revenue from available sales records",
        "Unique orders in your dataset",
        "Unique identified customers",
        "Revenue divided by total orders",
    ]

    for col, (label, icon), value, description in zip(
        st.columns(4, gap="medium"),
        KPIS,
        values,
        descriptions,
    ):
        with col:
            _render(
                '<div class="dv-kpi">'
                f'<div class="dv-kpi-top"><span>{html.escape(label)}</span>'
                f'<span class="dv-kpi-icon">{_svg_icon(icon, 16)}</span></div>'
                f'<b>{value}</b>'
                f'<small>{html.escape(description)}</small>'
                '</div>'
            )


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

    raw_name = (
        user.get("full_name")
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

    brand_col, theme_col, logout_col = st.columns(
        [5, 1.3, 1.1],
        gap="medium",
        vertical_alignment="center",
    )

    with brand_col:
        _render(
            '<div class="dv-brand" style="color:var(--ink)">'
            f'{_datavision_logo(32)}'
            'DataVision AI</div>'
        )

    with theme_col:
        if st.button(
            "Light mode" if is_dark else "Dark mode",
            key="dashboard_theme_btn",
            use_container_width=True,
        ):
            st.session_state["dashboard_dark_mode"] = not is_dark
            st.rerun()

    with logout_col:
        if st.button(
            "Sign Out",
            key="dashboard_top_logout",
            use_container_width=True,
        ):
            _handle_logout()

    # --------------------------------------------------
    # HERO
    # --------------------------------------------------

    bars = "".join(
        f'<i style="height:{height}%"></i>'
        for height in (34, 52, 45, 70, 62, 100)
    )

    _render(
        '<div class="dv-hero">'
        f'<div><span class="dv-hero-pill">Retail Analytics Workspace</span>'
        f'<h1>Welcome back, {display_name}</h1>'
        '<p>Turn everyday sales records into clear decisions. Monitor revenue, '
        'forecast demand, segment buyers, and review practical store insights.'
        '</p></div>'
        f'<div class="dv-bars" aria-hidden="true">{bars}</div>'
        '</div>'
    )

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    cleaned_df = st.session_state.get("cleaned_sales_dataset")

    kpis = _calculate_dashboard_kpis(cleaned_df)

    _section_head(
        "Performance summary",
        "Your key business metrics, calculated from your cleaned sales dataset.",
    )

    if kpis is not None:
        _render_kpi_cards(kpis)
    else:
        for col, (label, icon) in zip(st.columns(4, gap="medium"), KPIS):
            with col:
                _render(
                    '<div class="dv-kpi">'
                    f'<div class="dv-kpi-top"><span>{html.escape(label)}</span>'
                    f'<span class="dv-kpi-icon">{_svg_icon(icon, 16)}</span></div>'
                    '<b>--</b>'
                    '<small>Upload and clean your dataset to view this metric.</small>'
                    '</div>'
                )

    # --------------------------------------------------
    # ANALYTICS MODULES
    # --------------------------------------------------

    _section_head(
        "Analytics modules",
        "Open a module for detailed reports, forecasts, and recommendations.",
    )

    for start in range(0, len(MODULES), 2):
        module_row = MODULES[start:start + 2]

        for col, module in zip(
            st.columns(2, gap="medium"),
            module_row,
        ):
            with col:
                _render_module(*module)

    # --------------------------------------------------
    # DATASET UPLOAD
    # --------------------------------------------------

    _render(
        '<div class="dv-file">'
        f'{_datavision_logo(38)}'
        '<div><strong>Dataset source</strong>'
        '<div>Upload a CSV or Excel sales file to generate '
        'reports, forecasts, and insights.</div></div>'
        '</div>'
    )

    if st.button(
        "Upload Dataset",
        key="dashboard_upload_dataset",
        use_container_width=True,
    ):
        _navigate("Data Upload")

    # --------------------------------------------------
    # FOOTER
    # --------------------------------------------------

    _render(
        '<div class="dv-footer">'
        f'{_datavision_logo(20)}'
        '<span>&copy; 2026 DataVision AI</span>'
        '<span>&bull;</span>'
        f'{_creators_logo(19)}'
        '<span>Developed by <strong>Hareem &amp; Eshaal</strong></span>'
        '</div>'
    )