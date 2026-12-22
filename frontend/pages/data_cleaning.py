import html

import pandas as pd
import streamlit as st

from backend.dates import parse_dates
from backend.performance import timed_operation
from backend.authentication import (
    get_current_user_id,
    save_cleaned_dataset,
)
from frontend.components.data_cache import dataset_key
from frontend.components.dataset_session import get_uploaded_dataset
from frontend.components.shell import (
    apply_shell,
    render_hero,
    render_section,
    render_top_bar,
)
from frontend.components.ui import (
    number_columns,
    render_footer,
    render_html,
)


# =========================================================
# THEME
# =========================================================

def _get_theme():

    dark = st.session_state.get("dashboard_dark_mode", False)

    if dark:
        return {
            "bg": "#090612",
            "surface": "#140E27",
            "soft": "#1F153B",
            "ink": "#F6F3FF",
            "muted": "#A99EC9",
            "accent": "#9D7BFF",
            "accent_alt": "#FF6BA6",
            "teal": "#2DD4BF",
            "line": "#2E2252",
            "frame_line": "#2E2059",
            "button": "#181030",
            "button_text": "#F8F6FF",
            "button_hover": "#26194A",
            "alert": "#160F2E",
        }

    return {
        "bg": "#F4F3F9",
        "surface": "#FFFFFF",
        "soft": "#F2EEFC",
        "ink": "#18132B",
        "muted": "#5E5775",
        "accent": "#6A38D0",
        "accent_alt": "#D63A7A",
        "teal": "#0D9488",
        "line": "#E1DCF0",
        "frame_line": "#D6CCE9",
        "button": "#FFFFFF",
        "button_text": "#17112B",
        "button_hover": "#ECE5FA",
        "alert": "#EFEAFB",
    }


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

    render_html(
        f"""
        <style>

        :root {{
            {tokens}
        }}

        .stApp,
        .stApp :is(h1, h2, h3, p, label, small, button, input, strong, b),
        .stApp div[class^="dc-"] {{
            font-family: 'Manrope', sans-serif !important;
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
            min-height: 104px;
            box-sizing: border-box;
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

        /* TAB PANEL */

        .stApp [data-testid="stTabPanel"] {{
            margin-top: 18px;
            padding: 24px;
            border: 1.5px solid var(--dvx-edge);
            border-radius: 18px;
            background: var(--dvx-surface);
        }}

        .stApp [data-testid="stTabPanel"] h3 {{ padding: 0; font-size: 18px; }}
        .stApp [data-testid="stTabPanel"] [data-testid="stDataFrame"] {{ margin: 6px 0; }}

        .dc-dataset-card p {{
            margin: 7px 0 0;
            color: var(--dvx-ink) !important;
            font-size: 14px;
            line-height: 1.55;
        }}

        /* APPLY CLEANING */

        .stApp [data-testid="stMain"] .st-key-dc_apply.st-key-dc_apply {{
            gap: 24px;
            padding: 28px;
            border: 1.5px solid var(--dvx-edge);
            border-radius: 18px;
            background: var(--dvx-top), var(--dvx-surface);
        }}

        .dc-group h3 {{
            margin: 0;
            padding: 0;
            color: var(--dvx-ink) !important;
            font-size: 16px;
            font-weight: 800;
        }}

        .dc-group p {{
            margin: 4px 0 0;
            color: var(--dvx-muted) !important;
            font-size: 13px;
            line-height: 1.55;
        }}

        .dc-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 20px;
        }}

        .stApp .dc-grid .dc-step {{ padding: 22px 24px !important; }}

        .dc-step-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
        }}

        .dc-step h4 {{
            margin: 0;
            padding: 0;
            color: var(--dvx-ink) !important;
            font-size: 15px;
            font-weight: 800;
        }}

        .dc-step-count {{
            flex: none;
            padding: 3px 12px;
            border: 1.5px solid var(--dvx-edge);
            border-radius: 999px;
            background: var(--dvx-soft);
            color: var(--dvx-accent);
            font-size: 13px;
            font-weight: 800;
        }}

        .dc-step p, .dc-total small {{
            display: block;
            margin: 8px 0 0;
            color: var(--dvx-muted) !important;
            font-size: 13px;
            line-height: 1.55;
        }}

        .stApp .dc-grid .dc-total {{ padding: 24px !important; }}

        .dc-total span {{
            color: var(--dvx-muted);
            font-size: 13px;
            font-weight: 700;
        }}

        .dc-total b {{
            display: block;
            margin-top: 8px;
            color: var(--dvx-ink);
            font-size: 32px;
            font-weight: 800;
            line-height: 1.2;
        }}

        .dc-total.after b {{ color: var(--dc-teal); }}

        .stApp .st-key-dc_apply_action {{
            gap: 12px;
            padding-top: 24px;
            border-top: 1.5px solid var(--dvx-edge);
        }}

        .stApp .st-key-apply_data_cleaning [data-testid="stButton"] button {{
            min-height: 54px;
            padding: 14px 24px;
            border-radius: 14px !important;
        }}

        .stApp .st-key-apply_data_cleaning button p {{ font-size: 16px; font-weight: 800; }}

        /* AFTER CLEANING: 18px between blocks, 12px above the caption */

        .stApp [data-testid="stMain"] .st-key-dc_done.st-key-dc_done {{ gap: 18px; }}
        .stApp .st-key-dc_done .dc-action {{ margin: 0; }}
        .stApp .st-key-dc_done [data-testid="stAlert"] {{ margin: 0; }}

        .stApp .st-key-dc_done .dc-dataset-card {{
            display: flex;
            flex-direction: column;
            justify-content: center;
            min-height: 96px;
            padding: 14px 22px !important;
        }}

        .stApp .st-key-continue_to_sales_analytics [data-testid="stButton"] button {{
            min-height: 96px;
            padding: 14px 22px;
            border-radius: 16px !important;
        }}

        .stApp .st-key-continue_to_sales_analytics button p {{
            font-size: 16px;
            font-weight: 800;
        }}

        .stApp .st-key-dc_done_note {{ margin-top: -6px; }}
        .stApp .st-key-dc_done_note p {{ margin: 0; line-height: 1.6; }}
        .stApp .dvx-footer {{ margin-top: 18px; }}

        @media (max-width: 700px) {{
            .dc-grid {{ grid-template-columns: minmax(0, 1fr); gap: 18px; }}
            .stApp [data-testid="stMain"] .st-key-dc_apply.st-key-dc_apply {{ padding: 20px 16px; }}
            .stApp [data-testid="stTabPanel"] {{ padding: 16px; }}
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


        </style>
        """
    )


# =========================================================
# UI HELPERS
# =========================================================

def _kpi(label, value, note):

    render_html(
        f"""
        <div class="dc-kpi">
            <div class="dc-kpi-label">{html.escape(str(label))}</div>
            <div class="dc-kpi-value">{value:,}</div>
            <div class="dc-kpi-note">{html.escape(str(note))}</div>
        </div>
        """
    )


def _breakdown_card(title, count, note):

    render_html(
        f"""
        <div class="dc-breakdown">
            <div class="dc-breakdown-title">{html.escape(str(title))}</div>
            <div class="dc-breakdown-number">{count:,}</div>
            <div class="dc-breakdown-note">{html.escape(str(note))}</div>
        </div>
        """
    )


def _group_heading(title, caption):

    render_html(
        f"""
        <div class="dc-group">
            <h3>{html.escape(title)}</h3>
            <p>{html.escape(caption)}</p>
        </div>
        """
    )


def _render_cleaning_plan(report):
    """Show what Apply Cleaning does with each kind of record."""

    if report["date_column"] is None:
        date_note = "No date column was found, so dates are not checked."
    else:
        date_note = "Kept separately for you to review."

    steps = [
        (
            "Repeated rows",
            report["duplicate_count"],
            "Removed, keeping one copy of each.",
        ),
        (
            "Cancelled orders and returns",
            len(report["cancelled"]) + len(report["returns"]),
            "Set aside so they do not count as sales.",
        ),
        (
            "Wrong quantity or price",
            len(report["invalid"]),
            "Left out because they would distort your totals.",
        ),
        (
            "Missing dates",
            report["missing_dates"],
            date_note,
        ),
    ]

    cards = "".join(
        '<div class="dc-step"><div class="dc-step-top">'
        f"<h4>{html.escape(title)}</h4>"
        f'<span class="dc-step-count">{count:,}</span></div>'
        f"<p>{html.escape(note)}</p></div>"
        for title, count, note in steps
    )

    _group_heading(
        "What will be cleaned",
        "The number shows how many records each step affects.",
    )
    render_html(f'<div class="dc-grid">{cards}</div>')

    _group_heading(
        "Before and after",
        "Your original file stays unchanged.",
    )
    render_html(
        '<div class="dc-grid">'
        '<div class="dc-total"><span>Before cleaning</span>'
        f'<b>{report["original_count"]:,}</b>'
        "<small>Records in your file</small></div>"
        '<div class="dc-total after"><span>After cleaning</span>'
        f'<b>{report["clean_count"]:,}</b>'
        "<small>Clean sales records, ready for analysis</small></div>"
        "</div>"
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

    return (
        "cleaning_v5",
        dataset_key(df),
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

        parsed_dates = parse_dates(working[date_col])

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

        # After login the saved cleaned data is restored without a report.
        # Keep it when it matches what cleaning this file produces.
        saved = st.session_state.get("cleaned_sales_dataset")
        keep_saved = (
            st.session_state.get("cleaning_dataset_key") is None
            and isinstance(saved, pd.DataFrame)
            and len(saved) == len(report["clean_sales"])
            and list(saved.columns) == list(report["clean_sales"].columns)
        )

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
            if key != "cleaned_sales_dataset" or not keep_saved:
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
        column_config=number_columns(display_df),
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

    with st.container(key="dc_done"):

        render_html(
            """
            <div class="dc-action">
                <h3>Your business data is ready!</h3>
                <p>
                    Your cleaned sales records have been prepared.
                    You can now explore revenue, products, customers
                    and business performance in Sales Analytics.
                </p>
            </div>
            """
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

        result_col, button_col = st.columns([1.2, 1], vertical_alignment="center")

        with result_col:

            render_html(
                f"""
                <div class="dc-dataset-card">
                    <div class="dc-dataset-label">
                        CLEAN SALES RECORDS
                    </div>
                    <div class="dc-dataset-value">
                        {len(saved_dataset):,}
                    </div>
                </div>
                """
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

        with st.container(key="dc_done_note"):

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
    apply_shell()
    _show_cleaning_content()
    render_footer()


def _show_cleaning_content():

    render_top_bar("cleaning_back_dashboard")
    render_hero(
        "Data Management",
        "Data Cleaning & Preparation",
        "Review data quality, fix problem entries and prepare your sales for reporting.",
    )

    # Dataset.
    original_df = get_uploaded_dataset()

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
    render_section(
        "Dataset Overview",
        "Your uploaded business dataset.",
    )

    info_col, count_col = st.columns([3, 1], vertical_alignment="center")

    with info_col:

        render_html(
            """
            <div class="dc-dataset-card">
                <div class="dc-dataset-label">UPLOADED DATASET</div>
                <p>Original file is preserved. Cleaning is performed on a separate copy.</p>
            </div>
            """
        )

    with count_col:

        render_html(
            f"""
            <div class="dc-dataset-card">
                <div class="dc-dataset-label">TOTAL RECORDS</div>
                <div class="dc-dataset-value">{len(original_df):,}</div>
            </div>
            """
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
    render_section(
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
    render_section(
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
    render_section(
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
    render_section(
        "Apply Cleaning",
        "Check what will change, then prepare your sales records.",
    )

    with st.container(key="dc_apply"):

        _render_cleaning_plan(report)

        apply_area = st.container(key="dc_apply_action")

    with apply_area:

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
