import base64
import gzip
import hashlib
import html
import io
import re

import pandas as pd
import streamlit as st

from backend.dates import parse_dates
from backend.authentication import restore_user_dataset
from backend.performance import timed_operation
from database.connection_errors import connection_message
from database.supabase_client import get_supabase
from frontend.components.data_cache import dataset_key
from frontend.components.dataset_session import (
    clear_dataset,
    is_current_upload,
    set_uploaded_dataset,
)
from frontend.components.shell import (
    apply_shell,
    render_hero,
    render_section,
    render_top_bar,
)
from frontend.components.ui import (
    number_columns,
    render_footer,
)


# ==================================================
# THEME
# ==================================================

_KEYS = (
    "bg", "glow", "dot", "frame", "frame_line", "surface", "soft",
    "ink", "muted", "accent", "accent_alt", "side", "line", "button_hover",
    "hero_grad", "hero_sub", "pill_bg", "pill_fg", "shadow", "card_shadow"
)

THEMES = {
    False: dict(zip(_KEYS, (
        "#F4F3F9", "rgba(106,56,208,.13)", "rgba(106,56,208,.09)",
        "rgba(255,255,255,.97)", "#DDD5F0", "#FFFFFF", "#F2EEFC",
        "#18132B", "#5E5775", "#6A38D0", "#D63A7A", "#1B1133", "#E1DCF0",
        "#EAE3FA", "linear-gradient(125deg, #1E123B 0%, #441E7E 58%, #6A38D0 100%)",
        "#E2D9F8", "rgba(255,255,255,.12)", "#F7B2CE",
        "0 18px 44px rgba(24,12,58,.12)", "0 6px 18px rgba(24,12,58,.06)"
    ))),

    True: dict(zip(_KEYS, (
        "#090612", "rgba(157,123,255,.16)", "rgba(56,232,209,.08)",
        "rgba(19,13,36,.97)", "#2F2352", "#140E27", "#1F153B",
        "#F6F3FF", "#A99EC9", "#9D7BFF", "#FF6BA6", "#07040E", "#2E2252",
        "#291D4B", "linear-gradient(125deg, #140B29 0%, #2D145C 52%, #5A238F 100%)",
        "#D7CEEF", "rgba(56,232,209,.14)", "#5EF2DF",
        "0 20px 48px rgba(5,3,12,.50)", "0 8px 20px rgba(4,2,10,.36)"
    ))),
}


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

.stApp,
.stApp :is(h1, h2, h3, p, label, small, button, input, strong, b),
.stApp div[class^="up-"] {
  font-family: 'Manrope', sans-serif !important;
}

section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {
  background: var(--side) !important;
}

.up-metric {
  position: relative;
  overflow: hidden;
  background: linear-gradient(180deg, var(--surface) 0%, color-mix(in srgb, var(--soft) 45%, var(--surface)) 100%);
  border: 1.5px solid var(--line);
  border-top: 3.5px solid var(--accent);
  border-radius: 16px;
  padding: 18px 20px;
  min-height: 118px;
  box-shadow: var(--card_shadow);
  transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}

.up-metric:hover {
  transform: translateY(-4px);
  border-color: var(--accent);
  border-top-color: var(--accent_alt);
  box-shadow: 0 12px 26px color-mix(in srgb, var(--accent) 24%, transparent);
}

.up-metric-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.up-metric-top span {
  color: var(--muted);
  font-size: 12.5px;
  font-weight: 700;
  letter-spacing: .01em;
}

.up-metric-badge {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--soft);
  border: 1px solid var(--line);
  color: var(--accent);
  display: grid;
  place-items: center;
  flex: none;
}

.up-metric b {
  display: block;
  color: var(--ink);
  font-size: 23px;
  font-weight: 800;
  margin-top: 10px;
  letter-spacing: -.01em;
  overflow-wrap: anywhere;
}

.up-info {
  display: flex;
  align-items: center;
  gap: 15px;
  background: linear-gradient(95deg, var(--soft), var(--surface) 75%);
  border: 1.5px solid var(--line);
  border-left: 5px solid var(--accent_alt);
  border-radius: 16px;
  padding: 18px 22px;
  box-shadow: var(--card_shadow);
}

.up-info strong {
  color: var(--ink);
  font-size: 14.5px;
  font-weight: 800;
}

.stApp .up-info p {
  color: var(--muted);
  font-size: 13px;
  margin: 3px 0 0;
  line-height: 1.55;
}

/* File uploader box */

[data-testid="stFileUploader"] {
  background: var(--surface);
  border: 1.5px solid var(--line);
  border-radius: 18px;
  padding: 18px 20px;
  box-shadow: var(--card_shadow);
}

[data-testid="stFileUploader"] label p {
  color: var(--ink) !important;
  font-weight: 800;
  font-size: 14px;
}

[data-testid="stFileUploaderDropzone"] {
  background: linear-gradient(135deg, var(--soft), var(--surface)) !important;
  border: 2px dashed var(--accent) !important;
  border-radius: 14px !important;
  padding: 26px !important;
  gap: 18px;
  flex-wrap: wrap;
  transition: border-color .18s ease, background .18s ease;
}

[data-testid="stFileUploaderDropzone"]:hover {
  border-color: var(--accent_alt) !important;
}

[data-testid="stFileUploaderDropzone"] :is(span, small, p) {
  color: var(--muted);
}

/* Browse button */

.stApp [data-testid="stFileUploaderDropzone"]
button[data-testid="stBaseButton-secondary"] {
  font-size: 0 !important;
  background: linear-gradient(95deg, #6A38D0, #D63A7A) !important;
  border: none !important;
  border-radius: 11px !important;
  padding: 0 22px !important;
  min-height: 44px;
  width: auto;
  white-space: nowrap;
  box-shadow: 0 6px 16px rgba(106, 56, 208, 0.25);
}

.stApp [data-testid="stFileUploaderDropzone"]
button[data-testid="stBaseButton-secondary"] > * {
  display: none !important;
}

.stApp [data-testid="stFileUploaderDropzone"]
button[data-testid="stBaseButton-secondary"]::after {
  content: "Browse files";
  font-size: 14px;
  font-weight: 800;
  color: #FFF;
  -webkit-text-fill-color: #FFF;
}

.stApp [data-testid="stFileUploaderDropzone"]
button[data-testid="stBaseButton-secondary"]:hover {
  background: linear-gradient(95deg, #5A2BC0, #C22F6C) !important;
}

[data-testid="stFileUploaderFile"] {
  background: var(--soft);
  border: 1.5px solid var(--line);
  border-radius: 12px;
  padding: 8px 12px;
  margin-top: 8px;
}

[data-testid="stFileUploaderFile"] :is(div, span, small) {
  color: var(--ink);
}

[data-testid="stDataFrame"] {
  background: var(--surface);
  border: 1.5px solid var(--line);
  border-radius: 16px;
  padding: 6px;
  box-shadow: var(--card_shadow);
  overflow: hidden;
}

hr {
  border-color: var(--line) !important;
}

</style>
"""


CSV_EXTENSIONS = (
    ".csv", ".tsv", ".txt", ".data", ".csv.gz", ".gz"
)

EXCEL_EXTENSIONS = (
    ".xlsx", ".xls", ".xlsm", ".xlsb"
)

METRIC_ICONS = {
    "Sales Transactions": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h6"/>',
    "Total Recorded Revenue": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/>',
    "Products": '<path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "Customers": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>',
    "Markets Served": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "Sales Period": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
}


# ==================================================
# DISPLAY HELPERS
# ==================================================

def _render(markup):
    st.markdown(markup, unsafe_allow_html=True)


def _svg_img(svg_code: str, width: int, height: int) -> str:
    b64 = base64.b64encode(svg_code.strip().encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" '
        f'style="display:block;flex-shrink:0;" alt="" />'
    )


def _datavision_logo(size: int = 32) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">
        <defs>
            <linearGradient id="dvUpBg" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#24113D"/>
                <stop offset="52%" stop-color="#713BDB"/>
                <stop offset="100%" stop-color="#F04491"/>
            </linearGradient>
            <linearGradient id="dvUpLine" x1="11" y1="28" x2="36" y2="12" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#42D8C5"/>
                <stop offset="100%" stop-color="#FFAD42"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvUpBg)"/>
        <rect x="2.8" y="2.8" width="42.4" height="42.4" rx="12.2" stroke="rgba(255,255,255,0.3)" stroke-width="1.3"/>
        <path d="M9.5 19.5C13.6 13.4 18.7 10.8 24 10.8C29.3 10.8 34.4 13.4 38.5 19.5"
              stroke="rgba(255,255,255,0.42)" stroke-width="1.8" stroke-linecap="round"/>
        <rect x="12" y="26" width="5" height="11" rx="2.5" fill="#FFFFFF"/>
        <rect x="21.5" y="20.5" width="5" height="16.5" rx="2.5" fill="#42D8C5"/>
        <rect x="31" y="15.5" width="5" height="21.5" rx="2.5" fill="#FFAD42"/>
        <path d="M14.5 23.5L24 18L33.5 13" stroke="url(#dvUpLine)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="14.5" cy="23.5" r="2.2" fill="#FFFFFF"/>
        <circle cx="24" cy="18" r="2.2" fill="#42D8C5"/>
        <circle cx="33.5" cy="13" r="2.4" fill="#FFAD42"/>
        <path d="M36.5 6.8L37.3 9L39.5 9.8L37.3 10.6L36.5 12.8L35.7 10.6L33.5 9.8L35.7 9L36.5 6.8Z" fill="#FFFFFF"/>
    </svg>
    """
    return _svg_img(svg, size, size)


def _metric_icon(label: str) -> str:
    path = METRIC_ICONS.get(label, '<path d="M18 20V10M12 20V4M6 20v-6"/>')
    return (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.1" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{path}</svg>'
    )


def _inject_upload_css():
    theme = THEMES[
        st.session_state.get("dashboard_dark_mode", False)
    ]

    tokens = "".join(
        f"--{key}:{value};"
        for key, value in theme.items()
    )

    _render(f"<style>:root{{{tokens}}}</style>{CSS}")
    apply_shell()


def _metric(label, value):
    _render(
        f'<div class="up-metric">'
        f'<div class="up-metric-top">'
        f'<span>{html.escape(str(label))}</span>'
        f'<span class="up-metric-badge">{_metric_icon(str(label))}</span>'
        f'</div>'
        f'<b>{html.escape(str(value))}</b>'
        f'</div>'
    )


def _format_number(value):
    return f"{value:,.0f}"


def _format_currency(value):
    return f"{value:,.2f}"


def _navigate(page):
    st.session_state["page"] = page
    st.rerun()


# ==================================================
# FILE LOADING
# ==================================================

def _load_file(uploaded_file):
    filename = uploaded_file.name.lower()
    raw_bytes = uploaded_file.getvalue()

    if not raw_bytes:
        raise ValueError("The uploaded file is empty.")

    with timed_operation(
        "dataset_reading",
        source="user_upload",
    ):
        if filename.endswith(CSV_EXTENSIONS):

            payload = (
                gzip.decompress(raw_bytes)
                if filename.endswith(".gz")
                else raw_bytes
            )

            sep = "\t" if filename.endswith(".tsv") else None

            for encoding in ("utf-8-sig", "utf-8", "latin1"):
                try:
                    return pd.read_csv(
                        io.BytesIO(payload),
                        sep=sep,
                        engine="python" if sep is None else "c",
                        encoding=encoding
                    )

                except UnicodeDecodeError:
                    continue

            raise ValueError(
                "Unable to decode delimited text file."
            )

        if filename.endswith(EXCEL_EXTENSIONS):

            engine = (
                "openpyxl"
                if filename.endswith((".xlsx", ".xlsm"))
                else None
            )

            return pd.read_excel(
                io.BytesIO(raw_bytes),
                engine=engine
            )

        raise ValueError("Unsupported file format.")


# ==================================================
# SUPABASE STORAGE
# ==================================================

def _save_dataset_to_storage(uploaded_file, user_id):
    """Save the original dataset in the user's private Storage folder."""

    raw_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(raw_bytes).hexdigest()

    safe_filename = re.sub(
        r"[^a-zA-Z0-9._-]",
        "_",
        uploaded_file.name
    )

    storage_path = (
        f"{user_id}/original/{file_hash}_{safe_filename}"
    )

    supabase = get_supabase()

    supabase.storage.from_("user-datasets").upload(
        path=storage_path,
        file=raw_bytes,
        file_options={
            "content-type": (
                uploaded_file.type
                or "application/octet-stream"
            ),
            "upsert": "true"
        }
    )

    return storage_path, file_hash


# ==================================================
# RESTORE SAVED DATASET
# ==================================================

def _restore_saved_dataset():
    """Restore the logged-in user's saved dataset when needed."""

    user = st.session_state.get("user") or {}
    user_id = user.get("id")

    if not user_id:
        return

    # Do not repeat restoration for the same user.
    if (
        st.session_state.get("dataset_restore_checked_for")
        == str(user_id)
    ):
        return

    if isinstance(
        st.session_state.get("uploaded_dataset"),
        pd.DataFrame
    ):
        st.session_state["dataset_restore_checked_for"] = str(user_id)
        return

    with st.spinner("Restoring your saved business data..."):
        try:
            restore_user_dataset(str(user_id))

            st.session_state[
                "dataset_restore_checked_for"
            ] = str(user_id)

        except Exception as exc:
            st.session_state.pop(
                "dataset_restore_checked_for",
                None
            )

            st.error(
                f"We couldn't restore your saved dataset: {connection_message(exc) or exc}"
            )


# ==================================================
# BUSINESS DATA HELPERS
# ==================================================

def _find_column(df, possible_names):
    lookup = {
        str(column).strip().lower(): column
        for column in df.columns
    }

    for name in possible_names:
        if name.lower() in lookup:
            return lookup[name.lower()]

    return None


def _business_summary(df):

    transaction_col = _find_column(
        df,
        ["InvoiceNo", "Invoice", "Order ID", "OrderID", "Transaction ID"]
    )

    product_col = _find_column(
        df,
        ["StockCode", "ProductID", "Product ID", "Product"]
    )

    customer_col = _find_column(
        df,
        ["CustomerID", "Customer ID", "Customer"]
    )

    country_col = _find_column(
        df,
        ["Country", "Market", "Region"]
    )

    quantity_col = _find_column(
        df,
        ["Quantity", "Units Sold", "Units"]
    )

    price_col = _find_column(
        df,
        ["UnitPrice", "Unit Price", "Price", "Selling Price"]
    )

    date_col = _find_column(
        df,
        ["InvoiceDate", "OrderDate", "Order Date", "Date", "Transaction Date"]
    )

    def unique(column):
        return (
            df[column].nunique()
            if column is not None
            else None
        )

    revenue = None

    if quantity_col is not None and price_col is not None:

        quantity = pd.to_numeric(
            df[quantity_col],
            errors="coerce"
        )

        price = pd.to_numeric(
            df[price_col],
            errors="coerce"
        )

        revenue = (quantity * price).sum()

    date_range = None

    if date_col is not None:

        dates = parse_dates(df[date_col]).dropna()

        if not dates.empty:
            date_range = (
                f"{dates.min():%d %b %Y} – "
                f"{dates.max():%d %b %Y}"
            )

    return {
        "transactions": (
            unique(transaction_col)
            if transaction_col is not None
            else len(df)
        ),
        "products": unique(product_col),
        "customers": unique(customer_col),
        "countries": unique(country_col),
        "revenue": revenue,
        "date_range": date_range,
    }


@st.cache_data(scope="session", max_entries=2, show_spinner=False)
def _cached_business_summary(key, _df):
    return _business_summary(_df)


def _business_preview(df):

    friendly_names = {
        "InvoiceNo": "Invoice Number",
        "StockCode": "Product Code",
        "Description": "Product Name",
        "Quantity": "Quantity Sold",
        "InvoiceDate": "Sales Date",
        "UnitPrice": "Unit Price",
        "CustomerID": "Customer Number",
        "Country": "Country",
    }

    preview = df.head(10).copy()

    preview.rename(
        columns={
            column: friendly_names.get(
                str(column),
                str(column)
            )
            for column in preview.columns
        },
        inplace=True
    )

    # Convert mixed object columns for display only.
    for column in preview.columns:

        if preview[column].dtype == "object":

            preview[column] = preview[column].map(
                lambda value: (
                    str(value)
                    if pd.notna(value)
                    else None
                )
            )

    return preview


def _remove_dataset():

    clear_dataset()

    st.session_state["uploader_version"] = (
        st.session_state.get("uploader_version", 0) + 1
    )


# ==================================================
# MAIN PAGE
# ==================================================

def show_data_upload_page():

    _show_upload_content()
    render_footer()


def _show_upload_content():

    for key in (
        "uploaded_dataset",
        "dataset_filename",
        "dataset_size",
        "dataset_storage_path",
        "dataset_storage_signature",
        "dataset_upload_signature",
    ):
        st.session_state.setdefault(key, None)

    st.session_state.setdefault("uploader_version", 0)

    # Restore saved data only when this page is opened.
    _restore_saved_dataset()

    _inject_upload_css()

    render_top_bar("upload_back_dashboard")
    render_hero(
        "Dataset Ingestion",
        "Upload Your Business Data",
        "Add your sales file to see performance, understand customers and plan ahead.",
    )

    render_section(
        "Add Your Sales Data",
        "Upload your business sales file to get started."
    )

    uploaded_file = st.file_uploader(
        "Choose your business data file",
        type=[
            "csv", "tsv", "txt", "data", "gz",
            "xlsx", "xls", "xlsm", "xlsb"
        ],
        accept_multiple_files=False,
        key=(
            f"retail_uploader_"
            f"{st.session_state['uploader_version']}"
        ),
        help="Supported formats: CSV, TSV, TXT, GZ, and Excel files.",
    )

    # --------------------------------------------------
    # PROCESS AND SAVE UPLOADED FILE
    # --------------------------------------------------

    # Reruns reuse the dataset already in the session.
    if uploaded_file is not None and is_current_upload(uploaded_file):

        st.success("Your dataset has been saved securely!")

    elif uploaded_file is not None:

        try:

            with st.spinner(
                "Preparing and saving your business data..."
            ):

                user = st.session_state.get("user") or {}
                user_id = user.get("id")

                if not user_id:
                    st.error(
                        "Please log in again before uploading your dataset."
                    )
                    return

                raw_bytes = uploaded_file.getvalue()

                file_hash = hashlib.sha256(
                    raw_bytes
                ).hexdigest()

                signature = f"{user_id}:{file_hash}"

                existing_df = st.session_state.get(
                    "uploaded_dataset"
                )

                if (
                    st.session_state.get(
                        "dataset_upload_signature"
                    ) == signature
                    and isinstance(existing_df, pd.DataFrame)
                ):
                    df = existing_df
                else:
                    df = _load_file(uploaded_file)

                    if df.empty:
                        st.error(
                            "This file does not contain any sales records."
                        )
                        return

                # Upload only if this file has not already
                # been saved during the current session.

                if (
                    st.session_state.get(
                        "dataset_storage_signature"
                    ) != signature
                ):

                    storage_path, file_hash = (
                        _save_dataset_to_storage(
                            uploaded_file,
                            user_id
                        )
                    )

                    st.session_state[
                        "dataset_storage_path"
                    ] = storage_path

                    st.session_state[
                        "dataset_storage_signature"
                    ] = signature

                set_uploaded_dataset(df, uploaded_file, signature)

            st.success(
                "Your dataset has been saved securely!"
            )

        except ImportError:

            st.error(
                "Excel support is missing. Run "
                "`py -m pip install openpyxl xlrd` "
                "in your terminal."
            )
            return

        except Exception as exc:

            st.error(
                f"We could not save your dataset: {connection_message(exc) or exc}"
            )
            return

    # --------------------------------------------------
    # DISPLAY DATASET
    # --------------------------------------------------

    df = st.session_state.get("uploaded_dataset")

    if df is None:

        render_section(
            "Your Business Data Will Appear Here",
            "Upload a file to see your business overview."
        )

        st.info(
            "Upload a CSV or Excel file to get started."
        )

        return

    if not isinstance(df, pd.DataFrame) or df.empty:

        st.warning(
            "Please upload your business data again."
        )

        return

    summary = _cached_business_summary(dataset_key(df), df)

    filename = (
        st.session_state.get("dataset_filename")
        or "Business dataset"
    )

    render_section(
        "Your Business at a Glance",
        f"{filename} • {len(df):,} sales records loaded"
    )

    def show(value, formatter=_format_number):
        return (
            formatter(value)
            if value is not None
            else "Not available"
        )

    metrics = [
        (
            "Sales Transactions",
            show(summary["transactions"])
        ),
        (
            "Total Recorded Revenue",
            show(summary["revenue"], _format_currency)
        ),
        (
            "Products",
            show(summary["products"])
        ),
        (
            "Customers",
            show(summary["customers"])
        ),
        (
            "Markets Served",
            show(summary["countries"])
        ),
        (
            "Sales Period",
            summary["date_range"] or "Not available"
        ),
    ]

    for start in (0, 3):

        for column, (label, value) in zip(
            st.columns(3, gap="medium"),
            metrics[start:start + 3]
        ):

            with column:
                _metric(label, value)

    render_section(
        "Your Sales Data Preview",
        "A sample of your uploaded business records. "
        "Your complete dataset remains available for analysis."
    )

    preview = _business_preview(df)

    st.dataframe(
        preview,
        width="stretch",
        hide_index=True,
        column_config=number_columns(preview),
    )

    _render(
        '<div class="up-info">'
        f'{_datavision_logo(32)}'
        '<div><strong>Your data is ready for the next step</strong>'
        '<p>DataVision AI will use all uploaded records for business '
        'analysis. The small preview above is only for viewing.</p></div>'
        '</div>'
    )

    st.divider()

    action_col, remove_col = st.columns(2, gap="medium")

    with action_col:

        if st.button(
            "Continue to Data Cleaning →",
            key="upload_continue_cleaning",
            type="primary",
            width="stretch"
        ):
            _navigate("Data Cleaning")

    with remove_col:

        st.button(
            "Remove Dataset",
            key="upload_remove_dataset",
            on_click=_remove_dataset,
            width="stretch"
        )