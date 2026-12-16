import base64
import hashlib
import html

import pandas as pd
import streamlit as st

from backend.performance import timed_operation
from backend.authentication import (
    get_current_user_id,
    save_cleaned_dataset,
)


# =========================================================
# THEME
# =========================================================

def _get_theme():

    dark = st.session_state.get("dashboard_dark_mode", False)

    if dark:
        return {
            "bg": "#070510",
            "surface": "#120C24",
            "soft": "#1B1236",
            "ink": "#F8F6FF",
            "muted": "#A69BC7",
            "accent": "#8B5CF6",
            "accent_alt": "#EC4899",
            "teal": "#2DD4BF",
            "line": "#2B1E52",
            "frame_line": "#2E2059",
            "button": "#181030",
            "button_text": "#F8F6FF",
            "button_hover": "#26194A",
            "alert": "#160F2E",
        }

    return {
        "bg": "#F3F1FA",
        "surface": "#FFFFFF",
        "soft": "#EFEAFB",
        "ink": "#17112B",
        "muted": "#5C5475",
        "accent": "#6A38D0",
        "accent_alt": "#D9387A",
        "teal": "#0D9488",
        "line": "#DDD5F0",
        "frame_line": "#D6CCE9",
        "button": "#FFFFFF",
        "button_text": "#17112B",
        "button_hover": "#ECE5FA",
        "alert": "#EFEAFB",
    }


def _svg_img(svg_code: str, width: int, height: int) -> str:
    b64 = base64.b64encode(svg_code.strip().encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" '
        f'style="display:block;flex-shrink:0;" alt="" />'
    )


def _datavision_logo(size: int = 30) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">
        <defs>
            <linearGradient id="dvDcBg" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#1E0E38"/>
                <stop offset="52%" stop-color="#7C3AED"/>
                <stop offset="100%" stop-color="#EC4899"/>
            </linearGradient>
            <linearGradient id="dvDcLine" x1="11" y1="28" x2="36" y2="12" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#2DD4BF"/>
                <stop offset="100%" stop-color="#FBBF24"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvDcBg)"/>
        <rect x="2.8" y="2.8" width="42.4" height="42.4" rx="12.2" stroke="rgba(255,255,255,0.32)" stroke-width="1.3"/>
        <path d="M9.5 19.5C13.6 13.4 18.7 10.8 24 10.8C29.3 10.8 34.4 13.4 38.5 19.5"
              stroke="rgba(255,255,255,0.42)" stroke-width="1.8" stroke-linecap="round"/>
        <rect x="12" y="26" width="5" height="11" rx="2.5" fill="#FFFFFF"/>
        <rect x="21.5" y="20.5" width="5" height="16.5" rx="2.5" fill="#2DD4BF"/>
        <rect x="31" y="15.5" width="5" height="21.5" rx="2.5" fill="#FBBF24"/>
        <path d="M14.5 23.5L24 18L33.5 13" stroke="url(#dvDcLine)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="14.5" cy="23.5" r="2.2" fill="#FFFFFF"/>
        <circle cx="24" cy="18" r="2.2" fill="#2DD4BF"/>
        <circle cx="33.5" cy="13" r="2.4" fill="#FBBF24"/>
        <path d="M36.5 6.8L37.3 9L39.5 9.8L37.3 10.6L36.5 12.8L35.7 10.6L33.5 9.8L35.7 9L36.5 6.8Z" fill="#FFFFFF"/>
    </svg>
    """
    return _svg_img(svg, size, size)


# =========================================================
# DESIGN
# =========================================================

def _apply_design():

    theme = _get_theme()
    dark = st.session_state.get("dashboard_dark_mode", False)

    tokens = "".join(
        f"--dc-{key}:{value};"
        for key, value in theme.items()
    )

    st.markdown(
        f"""
        <style>

        :root {{
            {tokens}
        }}

        html, body, .stApp {{
            background-color: var(--dc-bg) !important;
            background-image:
                radial-gradient(ellipse 75% 42% at 50% -8%, color-mix(in srgb, var(--dc-accent) 22%, transparent), transparent 72%),
                radial-gradient(ellipse 45% 30% at 88% 12%, color-mix(in srgb, var(--dc-accent_alt) 13%, transparent), transparent 70%) !important;
            color: var(--dc-ink) !important;
        }}

        .stApp,
        .stApp :is(h1, h2, h3, p, label, small, button, input, strong, b),
        .stApp div[class^="dc-"] {{
            font-family: 'Manrope', sans-serif !important;
        }}

        [data-testid="stAppViewContainer"] {{
            background: transparent !important;
        }}

        header[data-testid="stHeader"] {{
            visibility: hidden;
            height: 0;
        }}

        [data-testid="stToolbar"],
        [data-testid="stDecoration"] {{
            visibility: hidden;
            height: 0;
        }}

        [data-testid="stMainBlockContainer"] {{
            max-width: 1250px;
            padding: 1.9rem 2.1rem 3rem !important;
            background: color-mix(in srgb, var(--dc-surface) 92%, transparent) !important;
            backdrop-filter: blur(12px);
            border: 1.5px solid var(--dc-frame_line) !important;
            border-top: 4px solid var(--dc-accent) !important;
            border-radius: 24px !important;
            box-shadow: 0 22px 54px rgba(4, 2, 12, {"0.55" if dark else "0.12"}) !important;
            margin-top: 1.2rem;
            margin-bottom: 2rem;
        }}

        .dc-brand {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
            font-weight: 800;
            font-size: 16px;
            color: var(--dc-ink);
            background: var(--dc-soft);
            border: 1.5px solid var(--dc-line);
            border-radius: 12px;
            padding: 6px 14px 6px 8px;
        }}

        /* HERO */

        .dc-hero {{
            background: linear-gradient(
                125deg,
                {"#160B30 0%, #3B1678 52%, #831869 100%" if dark else "#1E123B 0%, #441E7E 56%, #6A38D0 100%"}
            );
            padding: 32px 34px;
            border-radius: 20px;
            margin: 10px 0 24px;
            border: 1.5px solid color-mix(in srgb, var(--dc-accent) 42%, transparent);
            box-shadow: 0 16px 36px rgba(6, 3, 18, {"0.45" if dark else "0.20"});
            position: relative;
            overflow: hidden;
        }}

        .dc-hero:after {{
            content: "";
            position: absolute;
            width: 210px;
            height: 210px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(236,72,153,0.25), transparent 70%);
            right: -35px;
            top: -65px;
        }}

        .dc-eyebrow {{
            color: {"#5EEAD4" if dark else "#F7B2CE"};
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.7px;
            text-transform: uppercase;
            margin-bottom: 10px;
        }}

        .dc-hero h1 {{
            color: #FFFFFF !important;
            font-size: clamp(24px, 3vw, 31px);
            font-weight: 800;
            letter-spacing: -.02em;
            margin: 0 0 8px;
        }}

        .dc-hero p {{
            color: #EDE7FA !important;
            font-size: 14px;
            line-height: 1.65;
            margin: 0;
            max-width: 720px;
        }}

        .dc-status {{
            display: inline-block;
            margin-top: 18px;
            padding: 6px 13px;
            border-radius: 20px;
            background: rgba(255,255,255,0.12);
            border: 1px solid rgba(255,255,255,0.22);
            color: #FFFFFF;
            font-size: 11px;
            font-weight: 700;
        }}

        /* KPI CARDS */

        .dc-kpi {{
            background: linear-gradient(165deg, var(--dc-surface) 0%, var(--dc-soft) 135%);
            border: 1.5px solid var(--dc-line);
            border-top: 3.5px solid var(--dc-accent);
            border-radius: 16px;
            padding: 18px 19px;
            min-height: 120px;
            box-shadow: 0 8px 20px rgba(4, 2, 12, {"0.32" if dark else "0.07"});
            transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
        }}

        .dc-kpi:hover {{
            transform: translateY(-4px);
            border-color: var(--dc-accent);
            border-top-color: var(--dc-accent_alt);
            box-shadow: 0 14px 28px color-mix(in srgb, var(--dc-accent) 26%, transparent);
        }}

        .dc-kpi-label {{
            color: var(--dc-muted);
            font-size: 11px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: .6px;
        }}

        .dc-kpi-value {{
            color: var(--dc-ink);
            font-size: 27px;
            font-weight: 800;
            margin-top: 8px;
        }}

        .dc-kpi-note {{
            color: var(--dc-muted);
            font-size: 11.5px;
            margin-top: 4px;
        }}

        /* DATASET OVERVIEW */

        .dc-dataset-card {{
            background: linear-gradient(135deg, var(--dc-soft), var(--dc-surface));
            border: 1.5px solid var(--dc-line);
            border-left: 4px solid var(--dc-teal);
            border-radius: 15px;
            padding: 15px 19px;
            min-height: 84px;
            box-shadow: 0 8px 20px rgba(4, 2, 12, {"0.28" if dark else "0.06"});
        }}

        .dc-dataset-label {{
            color: var(--dc-muted);
            font-size: 11px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: .7px;
        }}

        .dc-dataset-value {{
            color: var(--dc-ink);
            font-size: 26px;
            font-weight: 800;
            margin-top: 5px;
        }}

        /* SECTION HEADINGS */

        .dc-section-title {{
            color: var(--dc-ink);
            font-size: 19px;
            font-weight: 800;
            margin: 24px 0 3px;
            padding-left: 12px;
            border-left: 4px solid var(--dc-accent);
        }}

        .dc-section-sub {{
            color: var(--dc-muted);
            font-size: 12px;
            margin-bottom: 14px;
        }}

        /* BREAKDOWN CARDS */

        .dc-breakdown {{
            background: linear-gradient(180deg, var(--dc-surface) 0%, color-mix(in srgb, var(--dc-soft) 55%, var(--dc-surface)) 100%);
            border: 1.5px solid var(--dc-line);
            border-radius: 16px;
            padding: 18px 20px;
            margin-bottom: 12px;
            min-height: 128px;
            box-shadow: 0 8px 20px rgba(4, 2, 12, {"0.30" if dark else "0.07"});
            transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
        }}

        .dc-breakdown:hover {{
            transform: translateY(-3px);
            border-color: var(--dc-accent);
            box-shadow: 0 12px 24px color-mix(in srgb, var(--dc-accent) 22%, transparent);
        }}

        .dc-breakdown-title {{
            color: var(--dc-ink);
            font-size: 13.5px;
            font-weight: 800;
        }}

        .dc-breakdown-number {{
            color: var(--dc-accent);
            font-size: 23px;
            font-weight: 800;
            margin-top: 6px;
        }}

        .dc-breakdown-note {{
            color: var(--dc-muted);
            font-size: 11.5px;
            line-height: 1.5;
            margin-top: 5px;
        }}

        /* ACTION PANEL */

        .dc-action {{
            background: linear-gradient(
                120deg,
                {"#190C36 0%, #431887 52%, #9D1767 100%" if dark else "#261047 0%, #4D1E82 55%, #6A38D0 100%"}
            );
            border: 1.5px solid color-mix(in srgb, var(--dc-accent_alt) 45%, transparent);
            padding: 24px 26px;
            border-radius: 18px;
            margin-top: 14px;
            box-shadow: 0 14px 32px rgba(6, 3, 18, {"0.45" if dark else "0.18"});
        }}

        .dc-action h3 {{
            color: #FFFFFF !important;
            font-size: 19.5px;
            font-weight: 800;
            margin: 0 0 6px;
        }}

        .dc-action p {{
            color: #EDE7FA !important;
            font-size: 13px;
            margin: 0;
            line-height: 1.6;
        }}

        /* BUTTONS */

        .stButton > button,
        button[data-testid="stBaseButton-secondary"] {{
            background: var(--dc-button) !important;
            color: var(--dc-button_text) !important;
            border: 1.5px solid var(--dc-line) !important;
            border-radius: 12px !important;
            font-weight: 750 !important;
            min-height: 44px;
            opacity: 1 !important;
            box-shadow: 0 4px 12px rgba(4, 2, 12, {"0.25" if dark else "0.05"});
            transition: transform .18s ease, background .18s ease, border-color .18s ease, box-shadow .18s ease;
        }}

        .stButton > button p,
        button[data-testid="stBaseButton-secondary"] p {{
            color: var(--dc-button_text) !important;
        }}

        .stButton > button:hover,
        button[data-testid="stBaseButton-secondary"]:hover {{
            background: var(--dc-button_hover) !important;
            color: var(--dc-ink) !important;
            border-color: var(--dc-accent) !important;
            transform: translateY(-2px);
            box-shadow: 0 8px 18px color-mix(in srgb, var(--dc-accent) 24%, transparent);
        }}

        .stButton > button[kind="primary"],
        button[data-testid="stBaseButton-primary"] {{
            background: linear-gradient(
                95deg,
                #7C3AED,
                #EC4899
            ) !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 8px 20px rgba(236, 72, 153, {"0.30" if dark else "0.22"});
        }}

        .stButton > button[kind="primary"] p,
        button[data-testid="stBaseButton-primary"] p {{
            color: #FFFFFF !important;
        }}

        /* STREAMLIT METRICS */

        [data-testid="stMetric"] {{
            background: var(--dc-soft) !important;
            border: 1.5px solid var(--dc-line) !important;
            border-radius: 14px !important;
            padding: 13px 16px !important;
        }}

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {{
            color: var(--dc-muted) !important;
        }}

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] div {{
            color: var(--dc-ink) !important;
            font-weight: 800 !important;
        }}

        /* TABS */

        [data-baseweb="tab-list"] {{
            gap: 7px !important;
            border-bottom: 1.5px solid var(--dc-line) !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"] {{
            background: transparent !important;
            color: var(--dc-muted) !important;
            border: none !important;
            border-bottom: 3px solid transparent !important;
            padding: 12px 13px !important;
            font-weight: 750 !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"] p,
        [data-baseweb="tab-list"] button[role="tab"] div,
        [data-baseweb="tab-list"] button[role="tab"] span {{
            color: var(--dc-muted) !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"]:hover {{
            color: var(--dc-ink) !important;
            background: var(--dc-soft) !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"]:hover p,
        [data-baseweb="tab-list"] button[role="tab"]:hover div,
        [data-baseweb="tab-list"] button[role="tab"]:hover span {{
            color: var(--dc-ink) !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] {{
            color: var(--dc-accent) !important;
            border-bottom: 3px solid var(--dc-accent) !important;
            background: transparent !important;
        }}

        [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] p,
        [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] div,
        [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] span {{
            color: var(--dc-accent) !important;
            font-weight: 800 !important;
        }}

        /* ALERTS */

        [data-testid="stAlert"] {{
            background: var(--dc-alert) !important;
            border: 1.5px solid var(--dc-line) !important;
            border-left: 4px solid var(--dc-accent) !important;
            border-radius: 13px !important;
            padding: 13px 17px !important;
            margin: 10px 0 !important;
            box-shadow: 0 6px 16px rgba(4, 2, 12, {"0.25" if dark else "0.04"}) !important;
        }}

        [data-testid="stAlert"] > div {{
            background: transparent !important;
        }}

        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] div,
        [data-testid="stAlert"] label {{
            color: var(--dc-ink) !important;
        }}

        {"[data-testid='stAlert'] { background: #140E2A !important; border-color: #2E2059 !important; }" if dark else ""}

        {"[data-testid='stAlert'] p, [data-testid='stAlert'] span, [data-testid='stAlert'] div { color: #F8F6FF !important; }" if dark else ""}

        {"[data-testid='stAlert']:has(svg[aria-label='success']) { background: linear-gradient(90deg, #0D2626, #12102B) !important; border: 1.5px solid #14B8A6 !important; border-left: 4px solid #2DD4BF !important; }" if dark else ""}

        {"[data-testid='stAlert']:has(svg[aria-label='success']) p, [data-testid='stAlert']:has(svg[aria-label='success']) span, [data-testid='stAlert']:has(svg[aria-label='success']) div { color: #99F6E4 !important; }" if dark else ""}

        {"[data-testid='stAlert']:has(svg[aria-label='info']) { background: linear-gradient(90deg, #191138, #120E28) !important; border: 1.5px solid #5B3EC4 !important; border-left: 4px solid #8B5CF6 !important; }" if dark else ""}

        {"[data-testid='stAlert']:has(svg[aria-label='info']) p, [data-testid='stAlert']:has(svg[aria-label='info']) span, [data-testid='stAlert']:has(svg[aria-label='info']) div { color: #DDD6FE !important; }" if dark else ""}

        {"[data-testid='stAlert']:has(svg[aria-label='warning']) { background: linear-gradient(90deg, #291B12, #150E26) !important; border: 1.5px solid #8A4F1D !important; border-left: 4px solid #FBBF24 !important; }" if dark else ""}

        {"[data-testid='stAlert']:has(svg[aria-label='warning']) p, [data-testid='stAlert']:has(svg[aria-label='warning']) span, [data-testid='stAlert']:has(svg[aria-label='warning']) div { color: #FDE68A !important; }" if dark else ""}

        /* TAB PANEL */

        [data-baseweb="tab-panel"] {{
            background: transparent !important;
            border: 1.5px solid var(--dc-line) !important;
            border-radius: 14px !important;
            padding: 18px !important;
            margin-top: 10px !important;
            box-shadow: none !important;
        }}

        [data-baseweb="tab-panel"] > div {{
            background: transparent !important;
        }}

        /* DATAFRAME */

        [data-testid="stDataFrame"] {{
            background: var(--dc-surface) !important;
            border: 1.5px solid var(--dc-line) !important;
            border-radius: 14px !important;
            overflow: hidden !important;
        }}

        [data-testid="stDataFrame"] iframe {{
            border-radius: 12px !important;
        }}

        /* EXPANDERS */

        [data-testid="stExpander"] {{
            background: var(--dc-surface) !important;
            border: 1.5px solid var(--dc-line) !important;
            border-radius: 12px !important;
        }}

        [data-testid="stExpander"] summary {{
            color: var(--dc-ink) !important;
        }}

        /* CAPTIONS AND DIVIDERS */

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {{
            color: var(--dc-muted) !important;
        }}

        hr {{
            border-color: var(--dc-line) !important;
        }}

        @media (max-width: 700px) {{
            [data-testid="stMainBlockContainer"] {{
                padding: 1rem !important;
                border-radius: 16px !important;
            }}

            .dc-hero {{
                padding: 22px 20px;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# UI HELPERS
# =========================================================

def _section(title, subtitle=""):

    st.markdown(
        f'<div class="dc-section-title">{html.escape(str(title))}</div>',
        unsafe_allow_html=True
    )

    if subtitle:
        st.caption(subtitle)


def _kpi(label, value, note):

    st.markdown(
        f"""
        <div class="dc-kpi">
            <div class="dc-kpi-label">{html.escape(str(label))}</div>
            <div class="dc-kpi-value">{value:,}</div>
            <div class="dc-kpi-note">{html.escape(str(note))}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def _breakdown_card(title, count, note):

    st.markdown(
        f"""
        <div class="dc-breakdown">
            <div class="dc-breakdown-title">{html.escape(str(title))}</div>
            <div class="dc-breakdown-number">{count:,}</div>
            <div class="dc-breakdown-note">{html.escape(str(note))}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def _find_column(df, names):

    lookup = {
        str(column).strip().lower(): column
        for column in df.columns
    }

    for name in names:

        if name.lower() in lookup:
            return lookup[name.lower()]

    return None


# =========================================================
# DATASET SIGNATURE
# =========================================================

def _get_dataset_signature(df):
    """
    Generate a content-based signature.
    This detects changes even when the DataFrame object
    and its dimensions remain the same.
    """

    try:
        hashed_values = pd.util.hash_pandas_object(
            df,
            index=True,
        ).values.tobytes()

        digest = hashlib.sha256(hashed_values).hexdigest()

    except Exception:
        digest = hashlib.sha256(
            df.to_csv(index=True).encode("utf-8")
        ).hexdigest()

    return (
        "cleaning_v5",
        digest,
        len(df),
        tuple(str(column) for column in df.columns),
    )


# =========================================================
# CLEANING LOGIC
# =========================================================

def _prepare_cleaning(df):

    working = df.copy()

    original_count = len(working)

    duplicate_count = int(working.duplicated().sum())

    working = working.drop_duplicates().copy()

    invoice_col = _find_column(
        working,
        ["InvoiceNo", "Invoice", "Order ID", "OrderID"]
    )

    quantity_col = _find_column(
        working,
        ["Quantity", "Units Sold", "Units"]
    )

    price_col = _find_column(
        working,
        ["UnitPrice", "Unit Price", "Price", "Selling Price"]
    )

    date_col = _find_column(
        working,
        ["InvoiceDate", "OrderDate", "Order Date", "Date"]
    )

    missing_required_columns = []

    if quantity_col is None:
        missing_required_columns.append("Quantity")

    if price_col is None:
        missing_required_columns.append("Price")

    cancelled_mask = pd.Series(
        False,
        index=working.index,
    )

    returns_mask = pd.Series(
        False,
        index=working.index,
    )

    invalid_mask = pd.Series(
        False,
        index=working.index,
    )

    # Cancelled orders.
    if invoice_col is not None:

        cancelled_mask = (
            working[invoice_col]
            .astype("string")
            .str.strip()
            .str.upper()
            .str.startswith("C", na=False)
        )

    # Quantity validation.
    if quantity_col is not None:

        quantity = pd.to_numeric(
            working[quantity_col],
            errors="coerce",
        )

        returns_mask = quantity < 0

        invalid_mask = (
            quantity.isna()
            | (quantity == 0)
        )

    # Separate returns from cancelled orders.
    returns_mask = returns_mask & ~cancelled_mask

    # Price validation.
    if price_col is not None:

        price = pd.to_numeric(
            working[price_col],
            errors="coerce",
        )

        invalid_mask = (
            invalid_mask
            | price.isna()
            | (price <= 0)
        )

    # Exclude categories already classified.
    invalid_mask = (
        invalid_mask
        & ~cancelled_mask
        & ~returns_mask
    )

    cancelled = working[cancelled_mask].copy()
    returns = working[returns_mask].copy()
    invalid = working[invalid_mask].copy()

    excluded_mask = (
        cancelled_mask
        | returns_mask
        | invalid_mask
    )

    eligible_mask = ~excluded_mask

    # Date validation.
    missing_date_records = working.iloc[0:0].copy()
    missing_dates = 0

    if date_col is not None:

        parsed_dates = pd.to_datetime(
            working[date_col],
            errors="coerce",
        )

        missing_date_mask = (
            parsed_dates.isna()
            & eligible_mask
        )

        missing_date_records = working[
            missing_date_mask
        ].copy()

        missing_dates = len(missing_date_records)

        clean_mask = (
            eligible_mask
            & parsed_dates.notna()
        )

    else:

        clean_mask = eligible_mask

    # Do not classify every record as clean if
    # essential sales columns are unavailable.
    if missing_required_columns:
        clean_mask = pd.Series(
            False,
            index=working.index,
        )

    clean_sales = working[clean_mask].copy()

    return {
        "original_count": original_count,
        "duplicate_count": duplicate_count,
        "cancelled": cancelled,
        "returns": returns,
        "invalid": invalid,
        "missing_date_records": missing_date_records,
        "missing_dates": missing_dates,
        "date_column": date_col,
        "quantity_column": quantity_col,
        "price_column": price_col,
        "missing_required_columns": missing_required_columns,
        "clean_sales": clean_sales,
        "clean_count": len(clean_sales),
    }


# =========================================================
# CACHED REPORT
# =========================================================

def _get_cleaning_report(df):

    dataset_key = _get_dataset_signature(df)

    if (
        st.session_state.get("cleaning_dataset_key")
        != dataset_key
    ):

        with st.spinner("Reviewing your business records..."):

            with timed_operation("data_cleaning"):
                report = _prepare_cleaning(df)

        st.session_state["cached_cleaning_report"] = report
        st.session_state["cleaning_dataset_key"] = dataset_key

        st.session_state["cleaning_completed"] = False
        st.session_state["cleaned_dataset_saved"] = False

        for key in [
            "cleaned_sales_dataset",
            "returns_dataset",
            "cancelled_dataset",
            "invalid_records_dataset",
            "missing_date_records_dataset",
            "cleaning_report",
        ]:
            st.session_state.pop(key, None)

    return st.session_state["cached_cleaning_report"]


# =========================================================
# RECORD INSPECTION
# =========================================================

def _show_record_tab(title, description, df, remarks):

    st.markdown(f"### {title}")
    st.caption(description)

    if df.empty:
        st.success("No records found in this category.")
        return

    st.info(f"{len(df):,} records identified.")

    st.markdown(f"**Business remark:** {remarks}")

    display_df = df.head(100).copy()

    for column in display_df.columns:

        if display_df[column].dtype == "object":

            non_null_types = (
                display_df[column]
                .dropna()
                .map(lambda value: type(value).__name__)
                .nunique()
            )

            if non_null_types > 1:
                display_df[column] = (
                    display_df[column].astype("string")
                )

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
    )

    if len(df) > 100:

        st.caption(
            "Showing the first 100 records. "
            "All records in this category are retained in the current session."
        )


# =========================================================
# CLEANING COMPLETION PANEL
# =========================================================

def _show_cleaning_completion():

    if not st.session_state.get("cleaning_completed", False):
        return

    saved_dataset = st.session_state.get(
        "cleaned_sales_dataset"
    )

    if saved_dataset is None:
        return

    st.markdown(
        """
        <div class="dc-action">
            <h3>Your business data is ready!</h3>
            <p>
                Your cleaned sales records have been prepared.
                You can now explore revenue, products, customers
                and business performance in Sales Analytics.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("cleaned_dataset_saved", False):

        st.success(
            "Your cleaned sales dataset has been saved to Supabase Storage."
        )

    else:

        storage_message = st.session_state.get(
            "cleaned_dataset_storage_message",
            "The cleaned sales dataset is available in this session but has not been saved to cloud storage.",
        )

        st.warning(storage_message)

    st.write("")

    result_col, button_col = st.columns([2.5, 1.5], vertical_alignment="center")

    with result_col:

        st.markdown(
            f"""
            <div class="dc-dataset-card">
                <div class="dc-dataset-label">
                    CLEAN SALES RECORDS
                </div>
                <div class="dc-dataset-value">
                    {len(saved_dataset):,}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with button_col:

        if st.button(
            "Continue to Sales Analytics →",
            type="primary",
            width="stretch",
            key="continue_to_sales_analytics",
        ):

            st.session_state["page"] = "Sales Analytics"
            st.rerun()

    st.caption(
        "Your original dataset is preserved. Cancelled orders, "
        "returns, invalid records and missing-date records are "
        "separately available in this session. Only cleaned sales "
        "records are currently saved to Supabase Storage."
    )


# =========================================================
# MAIN PAGE
# =========================================================

def show_data_cleaning_page():

    _apply_design()

    # Navigation & brand.
    back_col, brand_col = st.columns([1.8, 3.7], vertical_alignment="center")

    with back_col:

        if st.button(
            "← Back to Dashboard",
            key="cleaning_back_dashboard",
            width="stretch",
        ):

            st.session_state["page"] = "Dashboard"
            st.rerun()

    with brand_col:

        st.markdown(
            '<div style="display:flex;justify-content:flex-end;">'
            '<div class="dc-brand">'
            f'{_datavision_logo(28)}'
            '<span>DataVision AI</span>'
            '</div></div>',
            unsafe_allow_html=True,
        )

    # Hero.
    st.markdown(
        """
        <div class="dc-hero">
            <div class="dc-eyebrow">DATAVISION AI / DATA MANAGEMENT</div>
            <h1>Data Cleaning & Preparation</h1>
            <p>
                Turn raw business records into reliable information.
                Review data quality, identify problematic entries and
                prepare your sales data for analytics and forecasting.
            </p>
            <div class="dc-status">● DATA QUALITY WORKSPACE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Dataset.
    original_df = st.session_state.get("uploaded_dataset")

    if original_df is None:

        st.warning(
            "No business dataset found. Please upload your data first."
        )

        if st.button(
            "Go to Data Upload",
            type="primary",
            width="stretch",
        ):
            st.session_state["page"] = "Data Upload"
            st.rerun()

        return

    if not isinstance(original_df, pd.DataFrame) or original_df.empty:

        st.warning(
            "Your uploaded dataset is empty or invalid. Please upload it again."
        )

        return

    # Dataset overview.
    _section(
        "Dataset Overview",
        "Your uploaded business dataset.",
    )

    info_col, count_col = st.columns([3, 1], vertical_alignment="center")

    with info_col:

        st.markdown("**Uploaded dataset**")

        st.caption(
            "Original file is preserved. Cleaning is performed on a separate copy."
        )

    with count_col:

        st.markdown(
            f"""
            <div class="dc-dataset-card">
                <div class="dc-dataset-label">TOTAL RECORDS</div>
                <div class="dc-dataset-value">{len(original_df):,}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    report = _get_cleaning_report(original_df)

    # Required columns validation.
    if report["missing_required_columns"]:

        missing = ", ".join(
            report["missing_required_columns"]
        )

        st.error(
            f"Required sales columns not found: {missing}. "
            "Please upload a dataset containing recognizable Quantity "
            "and Price columns before preparing sales analytics."
        )

    # KPI overview.
    _section(
        "Data Quality Overview",
        "A quick summary of the current dataset condition.",
    )

    issue_count = (
        report["duplicate_count"]
        + len(report["cancelled"])
        + len(report["returns"])
        + len(report["invalid"])
        + report["missing_dates"]
    )

    kpi_columns = st.columns(4)

    kpis = [
        (
            "TOTAL RECORDS",
            report["original_count"],
            "Uploaded business records",
        ),
        (
            "ISSUES IDENTIFIED",
            issue_count,
            "Across the cleaning checks",
        ),
        (
            "DUPLICATES",
            report["duplicate_count"],
            "Repeated entries",
        ),
        (
            "CLEAN SALES",
            report["clean_count"],
            "Ready for analysis",
        ),
    ]

    for column, (label, value, note) in zip(kpi_columns, kpis):

        with column:
            _kpi(label, value, note)

    # Quality breakdown.
    _section(
        "Data Quality Breakdown",
        "Explore the types of records identified during the review.",
    )

    breakdown_columns = st.columns(3)

    breakdown = [
        (
            "Cancelled Orders",
            len(report["cancelled"]),
            "Excluded from completed sales reporting.",
        ),
        (
            "Customer Returns",
            len(report["returns"]),
            "Separated for independent return analysis.",
        ),
        (
            "Invalid Records",
            len(report["invalid"]),
            "Entries with unreliable quantity or price information.",
        ),
        (
            "Missing Dates",
            report["missing_dates"],
            "Kept separately for date review.",
        ),
        (
            "Exact Duplicates",
            report["duplicate_count"],
            "Repeated entries removed from the clean dataset.",
        ),
        (
            "Clean Sales",
            report["clean_count"],
            "Eligible records retained for business analysis.",
        ),
    ]

    for index, (title, count, note) in enumerate(breakdown):

        with breakdown_columns[index % 3]:
            _breakdown_card(title, count, note)

    # Date status.
    if report["date_column"] is None:

        st.warning(
            "No recognized date column was found. "
            "Date-based analytics and forecasting may require a date column."
        )

    elif report["missing_dates"] > 0:

        st.warning(
            f'{report["missing_dates"]:,} otherwise-valid records '
            "have missing or invalid dates. They are kept separately "
            "and excluded from clean sales."
        )

    else:

        st.success(
            "All otherwise-valid sales records have usable dates."
        )

    # Record inspection.
    _section(
        "Record Inspection",
        "Inspect individual records and understand why they were classified.",
    )

    tabs = st.tabs([
        f"Clean Sales ({len(report['clean_sales']):,})",
        f"Cancelled ({len(report['cancelled']):,})",
        f"Returns ({len(report['returns']):,})",
        f"Invalid ({len(report['invalid']):,})",
        f"Missing Dates ({report['missing_dates']:,})",
    ])

    with tabs[0]:

        _show_record_tab(
            "Clean Sales Records",
            "These records passed the current cleaning checks.",
            report["clean_sales"],
            "These records are eligible for sales analytics and forecasting, subject to any further checks required by those modules.",
        )

    with tabs[1]:

        _show_record_tab(
            "Cancelled Orders",
            "Orders identified as cancelled.",
            report["cancelled"],
            "Cancelled orders should not be counted as completed sales. They are retained separately for review.",
        )

    with tabs[2]:

        _show_record_tab(
            "Customer Returns",
            "Records containing negative quantities.",
            report["returns"],
            "Returns should be analyzed separately because they can affect net sales and product performance.",
        )

    with tabs[3]:

        _show_record_tab(
            "Invalid Records",
            "Records with missing or invalid quantities or prices.",
            report["invalid"],
            "These entries may distort sales calculations and are excluded from the clean sales dataset.",
        )

    with tabs[4]:

        _show_record_tab(
            "Missing or Invalid Dates",
            "Otherwise-valid records that cannot be assigned a reliable date.",
            report["missing_date_records"],
            "These records are preserved for review but excluded from clean sales and date-based forecasting.",
        )

    # Cleaning action panel.
    st.markdown(
        """
        <div class="dc-action">
            <h3>Prepare Your Business Data</h3>
            <p>
                Apply the cleaning process to prepare reliable sales
                records for business analytics. Your original uploaded
                dataset will remain unchanged.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    left, right = st.columns([3, 1], vertical_alignment="center")

    with left:

        st.caption(
            f'{report["clean_count"]:,} clean sales records will be prepared.'
        )

    with right:

        if st.button(
            "Apply Cleaning →",
            type="primary",
            width="stretch",
            key="apply_data_cleaning",
            disabled=bool(report["missing_required_columns"]),
        ):

            cleaned_df = report["clean_sales"].copy()

            # Save cleaned dataset in the current session.
            st.session_state["cleaned_sales_dataset"] = cleaned_df

            st.session_state["returns_dataset"] = (
                report["returns"].copy()
            )

            st.session_state["cancelled_dataset"] = (
                report["cancelled"].copy()
            )

            st.session_state["invalid_records_dataset"] = (
                report["invalid"].copy()
            )

            st.session_state["missing_date_records_dataset"] = (
                report["missing_date_records"].copy()
            )

            st.session_state["cleaning_report"] = {
                "original_records": report["original_count"],
                "duplicates_removed": report["duplicate_count"],
                "cancelled_orders": len(report["cancelled"]),
                "returns": len(report["returns"]),
                "invalid_records": len(report["invalid"]),
                "missing_date_records": report["missing_dates"],
                "clean_sales_records": report["clean_count"],
                "date_column": report["date_column"],
            }

            st.session_state["cleaning_completed"] = True

            # Reset previous save status.
            st.session_state["cleaned_dataset_saved"] = False

            user_id = get_current_user_id()

            if not user_id:

                st.session_state[
                    "cleaned_dataset_storage_message"
                ] = (
                    "Your cleaned data is available in this session, "
                    "but you must log in again to save it to Supabase."
                )

            else:

                with st.spinner(
                    "Saving your cleaned dataset securely..."
                ):

                    save_success = save_cleaned_dataset(
                        user_id,
                        cleaned_df,
                    )

                st.session_state[
                    "cleaned_dataset_saved"
                ] = bool(save_success)

            st.rerun()

    # Completion panel.
    _show_cleaning_completion()