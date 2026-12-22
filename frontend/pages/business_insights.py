import html

import pandas as pd
import streamlit as st

from frontend.components.data_cache import dataset_key, to_csv_bytes
from frontend.components.ui import (
    MONEY,
    PERCENT,
    apply_polish,
    build_chart,
    chart_colors,
    render_footer,
    show_chart,
    show_markers,
)


# =========================================================
# COLUMN DETECTION
# =========================================================

DATE_COLUMNS = [
    "InvoiceDate", "OrderDate", "Order Date",
    "TransactionDate", "Date", "Datetime", "timestamp",
]

QUANTITY_COLUMNS = [
    "Quantity", "Qty", "Units", "Units Sold",
]

PRICE_COLUMNS = [
    "UnitPrice", "Unit Price", "Price",
    "SellingPrice", "Selling Price",
]

REVENUE_COLUMNS = [
    "Revenue", "Sales", "TotalSales",
    "TotalAmount", "Amount",
]

PRODUCT_COLUMNS = [
    "Description", "Product", "ProductName",
    "Product Name", "Item",
]

CUSTOMER_COLUMNS = [
    "CustomerID", "Customer ID",
    "Customer", "CustomerName",
]

COUNTRY_COLUMNS = [
    "Country", "Region", "Market",
]


def _find_column(df, candidates):
    lookup = {
        str(col).strip().lower().replace("_", "").replace(" ", ""): col
        for col in df.columns
    }

    for candidate in candidates:
        key = candidate.strip().lower().replace("_", "").replace(" ", "")

        if key in lookup:
            return lookup[key]

    return None


def _prepare_business_data(df):

    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("No valid cleaned sales data is available.")

    data = df.copy()

    date_col = _find_column(data, DATE_COLUMNS)
    quantity_col = _find_column(data, QUANTITY_COLUMNS)
    price_col = _find_column(data, PRICE_COLUMNS)
    revenue_col = _find_column(data, REVENUE_COLUMNS)
    product_col = _find_column(data, PRODUCT_COLUMNS)
    customer_col = _find_column(data, CUSTOMER_COLUMNS)
    country_col = _find_column(data, COUNTRY_COLUMNS)

    if revenue_col is not None:

        data["_sales"] = pd.to_numeric(
            data[revenue_col], errors="coerce"
        )

    elif quantity_col is not None and price_col is not None:

        quantity = pd.to_numeric(
            data[quantity_col], errors="coerce"
        )

        price = pd.to_numeric(
            data[price_col], errors="coerce"
        )

        data["_sales"] = quantity * price

    else:
        raise ValueError(
            "Revenue, or both Quantity and Unit Price, are required."
        )

    data["_sales"] = data["_sales"].replace(
        [float("inf"), float("-inf")], pd.NA
    )

    data = data.dropna(subset=["_sales"])
    data = data[data["_sales"] > 0].copy()

    if data.empty:
        raise ValueError("No positive sales records were found.")

    if date_col is not None:
        data["_date"] = pd.to_datetime(
            data[date_col],
            errors="coerce",
            format="mixed",
            dayfirst=True,
        )
    else:
        data["_date"] = pd.NaT

    return {
        "data": data,
        "date": date_col,
        "product": product_col,
        "customer": customer_col,
        "country": country_col,
        "quantity": quantity_col,
    }


# =========================================================
# CACHED ANALYSIS
# =========================================================

@st.cache_data(scope="session", max_entries=2, show_spinner=False)
def _cached_business_data(key, _df):
    return _prepare_business_data(_df)


@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_options(key, column, _df):
    return sorted(_df[column].dropna().astype(str).unique().tolist())


@st.cache_data(scope="session", max_entries=4, show_spinner=False)
def _cached_filter(key, dates, product, market, _df, _product_col, _country_col):
    """Apply the selected filters. ``None`` means the filter is not in use."""

    mask = pd.Series(True, index=_df.index)

    if dates:
        days = _df["_date"].dt.date
        mask &= (days >= dates[0]) & (days <= dates[-1])

    if product is not None:
        mask &= _df[_product_col].astype(str) == product

    if market is not None:
        mask &= _df[_country_col].astype(str) == market

    return _df[mask]


def _top_ten(df, column, label):
    top = (
        df.groupby(column, dropna=True)["_sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    top.columns = [label, "Revenue"]
    return top


@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_summary(key, _df, product_col, customer_col, country_col):
    """Aggregate everything the page shows for one set of filters."""

    dated = _df.dropna(subset=["_date"])

    daily = dated.groupby(dated["_date"].dt.date)["_sales"].sum().reset_index()
    daily.columns = ["Date", "Revenue"]

    monthly = (
        dated.groupby(dated["_date"].dt.to_period("M").astype(str))["_sales"]
        .sum()
        .sort_index()
        .reset_index()
    )
    monthly.columns = ["Month", "Revenue"]

    return {
        "revenue": float(_df["_sales"].sum()),
        "average": float(_df["_sales"].mean()),
        "customers": (
            int(_df[customer_col].nunique())
            if customer_col is not None
            else None
        ),
        "daily": daily,
        "monthly": monthly,
        "top_products": (
            _top_ten(_df, product_col, "Product")
            if product_col is not None
            else None
        ),
        "top_customers": (
            _top_ten(_df, customer_col, "Customer")
            if customer_col is not None
            else None
        ),
        "top_markets": (
            _top_ten(_df, country_col, "Market")
            if country_col is not None
            else None
        ),
    }


# =========================================================
# THEME & HTML HELPERS
# =========================================================

def _theme():

    dark = bool(st.session_state.get("dashboard_dark_mode", False))

    if dark:
        return {
            "dark": True,
            "bg": "#090612",
            "surface": "#171029",
            "soft": "#241941",
            "text": "#F5F1FF",
            "muted": "#C4B9DA",
            "border": "#49395F",
            "purple": "#B293FF",
            "pink": "#FF78B7",
            "teal": "#42D8C5",
            "orange": "#FFAD42",
            "grid": "#49395F",
            "button": "#30234D",
        }

    return {
        "dark": False,
        "bg": "#F2EEFC",
        "surface": "#FFFFFF",
        "soft": "#F3EEFC",
        "text": "#211638",
        "muted": "#625B78",
        "border": "#D6C9EC",
        "purple": "#713BDB",
        "pink": "#F04491",
        "teal": "#18B8A6",
        "orange": "#FFAD42",
        "grid": "#E8E1F2",
        "button": "#FFFFFF",
    }


def _render_html(markup: str):
    """Strip leading indentation so Markdown never treats HTML as a code block."""
    cleaned = "\n".join(line.lstrip() for line in markup.strip().splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


# =========================================================
# PROFESSIONAL DESIGN
# =========================================================

def _apply_design(t):

    _render_html(
        f"""
        <style>

        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

        html, body, .stApp,
        [data-testid="stAppViewContainer"] {{
            background: {t["bg"]} !important;
            color: {t["text"]} !important;
            font-family: 'Manrope', sans-serif !important;
        }}

        [data-testid="stMainBlockContainer"] {{
            max-width: 1350px !important;
            padding: 30px 35px 40px !important;
            background: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-top: 4px solid {t["purple"]} !important;
            border-radius: 22px !important;
            box-shadow: 0 12px 35px rgba(0,0,0,.10);
            margin: 20px auto 40px !important;
        }}

        /* GENERAL TEXT */

        .stApp, .stApp p, .stApp label,
        .stApp li, .stApp span,
        [data-testid="stMarkdownContainer"] {{
            font-family: 'Manrope', sans-serif !important;
        }}

        .stMarkdown p {{
            color: {t["text"]} !important;
            line-height: 1.75 !important;
            font-size: 13px !important;
        }}

        .stMarkdown h1,
        .stMarkdown h2,
        .stMarkdown h3,
        .stMarkdown h4 {{
            color: {t["text"]} !important;
            font-weight: 800 !important;
        }}

        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p {{
            color: {t["text"]} !important;
            font-weight: 700 !important;
        }}

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {{
            color: {t["muted"]} !important;
        }}

        /* HERO */

        .bi-hero {{
            background: linear-gradient(
                120deg,
                #211638,
                #572080,
                #713BDB,
                #D83B9B
            );
            padding: 42px;
            border-radius: 22px;
            margin: 15px 0 30px;
            border: 1px solid rgba(255,255,255,.18);
            box-shadow: 0 12px 30px rgba(113,59,219,.20);
        }}

        .bi-eyebrow {{
            color: #E8D8FF !important;
            font-size: 11px !important;
            font-weight: 800 !important;
            letter-spacing: 2px;
            margin-bottom: 13px;
        }}

        .bi-hero h1 {{
            color: #FFFFFF !important;
            font-size: 36px !important;
            font-weight: 900 !important;
            margin: 0 0 12px !important;
        }}

        .bi-hero p {{
            color: #F4ECFF !important;
            font-size: 14px !important;
            line-height: 1.9 !important;
            max-width: 750px;
        }}

        /* SECTION HEADINGS */

        .bi-section {{
            color: {t["text"]} !important;
            font-size: 21px !important;
            font-weight: 850 !important;
            margin: 30px 0 7px;
            line-height: 1.4;
        }}

        .bi-subtitle {{
            color: {t["muted"]} !important;
            font-size: 12px !important;
            line-height: 1.7;
            margin-bottom: 18px;
        }}

        /* KPI CARDS */

        .bi-card {{
            background: {t["soft"]} !important;
            border: 1px solid {t["border"]} !important;
            border-top: 4px solid {t["purple"]} !important;
            border-radius: 17px;
            padding: 20px;
            min-height: 130px;
            transition: .25s ease;
        }}

        .bi-card:hover {{
            transform: translateY(-4px);
            border-color: {t["pink"]} !important;
            box-shadow: 0 9px 24px rgba(113,59,219,.15);
        }}

        .bi-card-label {{
            color: {t["muted"]} !important;
            font-size: 10px !important;
            font-weight: 800 !important;
            letter-spacing: 1px;
        }}

        .bi-card-value {{
            color: {t["purple"]} !important;
            font-size: 24px !important;
            font-weight: 900 !important;
            margin-top: 13px;
            overflow-wrap: anywhere;
        }}

        .bi-card-note {{
            color: {t["muted"]} !important;
            font-size: 11px !important;
            margin-top: 7px;
            line-height: 1.5;
        }}

        /* INSIGHT CARDS */

        .bi-insight {{
            background: {t["soft"]} !important;
            border: 1px solid {t["border"]} !important;
            border-left: 5px solid {t["purple"]} !important;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 14px;
        }}

        .bi-insight h4 {{
            color: {t["text"]} !important;
            font-size: 14px !important;
            font-weight: 800 !important;
            margin: 0 0 9px !important;
        }}

        .bi-insight p {{
            color: {t["muted"]} !important;
            font-size: 12px !important;
            line-height: 1.8 !important;
            margin: 0 !important;
        }}

        /* METRICS */

        [data-testid="stMetric"] {{
            background: {t["soft"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 15px !important;
            padding: 18px !important;
        }}

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {{
            color: {t["muted"]} !important;
        }}

        [data-testid="stMetricValue"] {{
            color: {t["purple"]} !important;
            font-weight: 850 !important;
        }}

        /* CHART CONTAINERS */

        div[data-testid="stPlotlyChart"] {{
            background: {t["surface"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 17px !important;
            padding: 10px !important;
            overflow: hidden;
        }}

        /* TABLES */

        [data-testid="stDataFrame"] {{
            border: 1px solid {t["border"]} !important;
            border-radius: 14px !important;
            overflow: hidden !important;
        }}

        /* FILTERS */

        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stDateInput"] input {{
            background: {t["soft"]} !important;
            color: {t["text"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 11px !important;
        }}

        /* TABS */

        button[data-baseweb="tab"] {{
            color: {t["muted"]} !important;
            font-weight: 700 !important;
        }}

        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {t["purple"]} !important;
        }}

        /* BUTTONS */

        .stButton > button,
        .stDownloadButton > button {{
            background: {t["button"]} !important;
            color: {t["text"]} !important;
            border: 1px solid {t["border"]} !important;
            border-radius: 12px !important;
            min-height: 45px;
            font-weight: 750 !important;
            transition: .2s ease;
        }}

        .stButton > button:hover,
        .stDownloadButton > button:hover {{
            border-color: {t["pink"]} !important;
            color: {t["pink"]} !important;
            transform: translateY(-2px);
        }}

        hr {{
            border-color: {t["border"]} !important;
        }}

        @media(max-width: 768px) {{
            [data-testid="stMainBlockContainer"] {{
                padding: 17px !important;
                margin: 8px !important;
            }}

            .bi-hero {{
                padding: 25px;
            }}

            .bi-hero h1 {{
                font-size: 27px !important;
            }}
        }}

        </style>
        """
    )


# =========================================================
# CHART AND TABLE HELPERS
# =========================================================

def _chart(t, kind, data, title, key, height=400, **options):
    colors = chart_colors(
        t["surface"], t["text"], t["muted"], t["grid"], t["purple"]
    )
    show_chart(
        build_chart(kind, data, colors, title, height, **options),
        key=key,
    )


def _ranking_chart(t, data, label, title, color, key):
    ranked = data.sort_values("Revenue").assign(
        **{label: lambda rows: rows[label].astype(str)}
    )

    _chart(
        t, "bar", ranked, title, key, 440,
        px_args={
            "x": "Revenue",
            "y": label,
            "orientation": "h",
            "text": "Revenue",
        },
        trace={
            "marker_color": color,
            "texttemplate": "%{x:,.0f}",
            "textposition": "outside",
            "cliponaxis": False,
            "hovertemplate": (
                f"<b>{label}:</b> %{{y}}<br>"
                "<b>Revenue:</b> %{x:,.2f}<extra></extra>"
            ),
        },
        # Customer IDs are labels, not numbers to place along an axis.
        layout={"yaxis_type": "category", "yaxis_title": None,
                "margin_r": 70},
    )


def _ranking_table(data):
    st.dataframe(
        data,
        width="stretch",
        hide_index=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(format=MONEY),
            "Revenue Share %": st.column_config.ProgressColumn(
                format=PERCENT,
                min_value=0,
                max_value=100,
            ),
        },
    )


# =========================================================
# DISPLAY HELPERS
# =========================================================

def _money(value):
    return f"{float(value):,.2f}"


def _section(title, subtitle=""):

    _render_html(
        f'<div class="bi-section">{html.escape(title)}</div>'
    )

    if subtitle:
        _render_html(
            f'<div class="bi-subtitle">{html.escape(subtitle)}</div>'
        )


def _card(label, value, note):

    _render_html(
        f"""
        <div class="bi-card">
            <div class="bi-card-label">{html.escape(label)}</div>
            <div class="bi-card-value">{html.escape(str(value))}</div>
            <div class="bi-card-note">{html.escape(note)}</div>
        </div>
        """
    )


def _insight(title, description):

    _render_html(
        f"""
        <div class="bi-insight">
            <h4>{html.escape(title)}</h4>
            <p>{html.escape(description)}</p>
        </div>
        """
    )


# =========================================================
# NAVIGATION
# =========================================================

def _navigate(page):

    st.session_state["page"] = page
    st.rerun()


def _bottom_navigation():

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        if st.button(
            "← Back to Sales Forecasting",
            key="bi_back_forecasting",
            width="stretch",
        ):
            _navigate("Sales Forecasting")

    with right:
        if st.button(
            "← Back to Dashboard",
            key="bi_back_dashboard",
            width="stretch",
        ):
            _navigate("Dashboard")


# =========================================================
# MAIN BUSINESS INSIGHTS PAGE
# =========================================================

def show_business_insights_page():

    t = _theme()
    _apply_design(t)
    apply_polish()

    # -----------------------------------------------------
    # HERO
    # -----------------------------------------------------

    _render_html(
        """
        <div class="bi-hero">
            <div class="bi-eyebrow">DATAVISION AI / BUSINESS INTELLIGENCE</div>
            <h1>Business Insights</h1>
            <p>
                Turn your sales data into meaningful business decisions.
                Explore revenue trends, product performance, customer
                activity and market opportunities in one place.
            </p>
        </div>
        """
    )

    # -----------------------------------------------------
    # LOAD DATA
    # -----------------------------------------------------

    cleaned_df = st.session_state.get("cleaned_sales_dataset")

    if (
        cleaned_df is None
        or not isinstance(cleaned_df, pd.DataFrame)
        or cleaned_df.empty
    ):

        st.warning(
            "No cleaned dataset is available. Complete Data Cleaning first."
        )

        if st.button(
            "Go to Data Cleaning →",
            type="primary",
            width="stretch",
        ):
            _navigate("Data Cleaning")

        _bottom_navigation()
        render_footer()
        return

    try:
        data_key = dataset_key(cleaned_df)
        prepared = _cached_business_data(data_key, cleaned_df)
        df = prepared["data"]

    except (ValueError, TypeError) as exc:

        st.error(str(exc))

        _bottom_navigation()
        render_footer()
        return

    date_col = prepared["date"]
    product_col = prepared["product"]
    customer_col = prepared["customer"]
    country_col = prepared["country"]

    # -----------------------------------------------------
    # FILTERS
    # -----------------------------------------------------

    _section(
        "Explore Your Data",
        "Use filters to focus on a particular period or business area.",
    )

    dates = product = market = None

    if date_col is not None and df["_date"].notna().any():

        min_date = df["_date"].min().date()
        max_date = df["_date"].max().date()

        date_range = st.date_input(
            "Select sales date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="bi_date_range",
        )

        dates = (
            tuple(date_range)
            if isinstance(date_range, (tuple, list))
            else (date_range,)
        )

    filter_cols = st.columns(2)

    if product_col is not None:

        with filter_cols[0]:

            products = _cached_options(data_key, product_col, df)

            selected_product = st.selectbox(
                "Product filter",
                ["All Products"] + products,
                key="bi_product_filter",
            )

            if selected_product != "All Products":
                product = selected_product

    if country_col is not None:

        with filter_cols[1]:

            markets = _cached_options(data_key, country_col, df)

            selected_market = st.selectbox(
                "Market filter",
                ["All Markets"] + markets,
                key="bi_market_filter",
            )

            if selected_market != "All Markets":
                market = selected_market

    filtered_df = _cached_filter(
        data_key, dates, product, market, df, product_col, country_col
    )

    if filtered_df.empty:

        st.warning("No sales records match your selected filters.")

        _bottom_navigation()
        render_footer()
        return

    # -----------------------------------------------------
    # BUSINESS OVERVIEW
    # -----------------------------------------------------

    filter_key = (data_key, dates, product, market)

    summary = _cached_summary(
        filter_key, filtered_df, product_col, customer_col, country_col
    )

    total_revenue = summary["revenue"]
    average_sale = summary["average"]
    total_customers = summary["customers"]
    total_records = len(filtered_df)

    _section(
        "Business Performance Overview",
        "Your key business numbers based on the selected filters.",
    )

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        _card(
            "TOTAL REVENUE",
            _money(total_revenue),
            "Combined positive sales value",
        )

    with k2:
        _card(
            "SALES RECORDS",
            f"{total_records:,}",
            "Records included in this view",
        )

    with k3:
        _card(
            "AVERAGE SALE",
            _money(average_sale),
            "Average revenue per record",
        )

    with k4:
        _card(
            "UNIQUE CUSTOMERS",
            f"{total_customers:,}" if total_customers is not None else "N/A",
            "Distinct customer identifiers",
        )

    # -----------------------------------------------------
    # REVENUE PERFORMANCE
    # -----------------------------------------------------

    if date_col is not None and filtered_df["_date"].notna().any():

        st.markdown("---")

        _section(
            "Revenue Performance",
            "Understand how your business revenue changes over time.",
        )

        daily = summary["daily"]
        monthly = summary["monthly"]

        tab1, tab2 = st.tabs([
            "Daily Revenue",
            "Monthly Revenue",
        ])

        with tab1:

            _chart(
                t, "line", daily, "Daily Revenue Trend", "bi_daily_chart",
                px_args={
                    "x": "Date",
                    "y": "Revenue",
                    "markers": show_markers(daily),
                },
                trace={
                    "line": {"color": t["purple"], "width": 2.5},
                    "marker": {"size": 6, "color": t["pink"]},
                    "hovertemplate": (
                        "<b>Date:</b> %{x|%d %b %Y}<br>"
                        "<b>Revenue:</b> %{y:,.2f}<extra></extra>"
                    ),
                },
            )

        with tab2:

            _chart(
                t, "bar", monthly, "Monthly Revenue Comparison",
                "bi_monthly_chart",
                px_args={"x": "Month", "y": "Revenue", "text": "Revenue"},
                trace={
                    "marker_color": t["pink"],
                    "texttemplate": "%{y:,.0f}",
                    "textposition": "outside",
                    "cliponaxis": False,
                    "hovertemplate": (
                        "<b>Month:</b> %{x}<br>"
                        "<b>Revenue:</b> %{y:,.2f}<extra></extra>"
                    ),
                },
                layout={"xaxis_type": "category"},
            )

        # MONTHLY GROWTH

        if len(monthly) >= 2:

            monthly = monthly.copy()
            monthly["Previous Revenue"] = monthly["Revenue"].shift(1)

            monthly["Growth %"] = (
                (
                    monthly["Revenue"] - monthly["Previous Revenue"]
                )
                / monthly["Previous Revenue"].replace(0, pd.NA)
            ) * 100

            latest = monthly.iloc[-1]
            growth = latest["Growth %"]

            if pd.notna(growth):
                growth_text = f"{float(growth):+.2f}%"
                growth_note = "Compared with the previous month"
            else:
                growth_text = "N/A"
                growth_note = "Previous month revenue was zero"

            g1, g2, g3 = st.columns(3)

            with g1:
                _card(
                    "LATEST MONTH",
                    latest["Month"],
                    "Most recent month in the selected data",
                )

            with g2:
                _card(
                    "LATEST MONTH REVENUE",
                    _money(latest["Revenue"]),
                    "Revenue in the latest month",
                )

            with g3:
                _card(
                    "MONTHLY REVENUE GROWTH",
                    growth_text,
                    growth_note,
                )

        # REVENUE INSIGHTS

        _section(
            "Revenue Insights",
            "Important findings from your selected sales period.",
        )

        if not daily.empty:
            best_day = daily.loc[daily["Revenue"].idxmax()]
            lowest_day = daily.loc[daily["Revenue"].idxmin()]

            left, right = st.columns(2)

            with left:
                _insight(
                    "Highest Revenue Day",
                    f"{best_day['Date']} generated "
                    f"{_money(best_day['Revenue'])} in revenue.",
                )

            with right:
                _insight(
                    "Lowest Revenue Day",
                    f"{lowest_day['Date']} generated "
                    f"{_money(lowest_day['Revenue'])} in revenue.",
                )

        if len(monthly) >= 2:

            best_month = monthly.loc[monthly["Revenue"].idxmax()]

            _insight(
                "Best Performing Month",
                f"{best_month['Month']} generated the highest monthly "
                f"revenue of {_money(best_month['Revenue'])}.",
            )

    else:

        st.info(
            "A recognized date column is not available. "
            "Date-based revenue analysis cannot be displayed."
        )

    # -----------------------------------------------------
    # PRODUCT PERFORMANCE
    # -----------------------------------------------------

    if product_col is not None:

        st.markdown("---")

        _section(
            "Product Performance",
            "Discover which products contribute the most revenue.",
        )

        product_sales = summary["top_products"]

        if not product_sales.empty and total_revenue > 0:

            product_sales["Revenue Share %"] = (
                product_sales["Revenue"] / total_revenue * 100
            )

            _ranking_chart(
                t, product_sales, "Product",
                "Top 10 Products by Revenue", t["pink"], "bi_product_chart",
            )

            _ranking_table(product_sales)

            top_product = product_sales.iloc[0]

            _insight(
                "Top Revenue Product",
                f"{top_product['Product']} is the leading product, "
                f"generating {_money(top_product['Revenue'])} in revenue.",
            )

    # -----------------------------------------------------
    # CUSTOMER PERFORMANCE
    # -----------------------------------------------------

    if customer_col is not None:

        st.markdown("---")

        _section(
            "Customer Analysis",
            "Explore your highest contributing customers.",
        )

        customer_sales = summary["top_customers"]

        if not customer_sales.empty and total_revenue > 0:

            customer_sales["Revenue Share %"] = (
                customer_sales["Revenue"] / total_revenue * 100
            )

            left, right = st.columns(2)

            with left:
                _card(
                    "UNIQUE CUSTOMERS",
                    f"{total_customers:,}",
                    "Customers in the selected data",
                )

            with right:
                _card(
                    "TOP CUSTOMER REVENUE",
                    _money(customer_sales.iloc[0]["Revenue"]),
                    "Revenue from the leading customer",
                )

            _ranking_chart(
                t, customer_sales, "Customer",
                "Top 10 Customers by Revenue", t["purple"], "bi_customer_chart",
            )

            _ranking_table(customer_sales)

    # -----------------------------------------------------
    # MARKET PERFORMANCE
    # -----------------------------------------------------

    if country_col is not None:

        st.markdown("---")

        _section(
            "Market Performance",
            "Compare revenue across countries, regions or markets.",
        )

        market_sales = summary["top_markets"]

        if not market_sales.empty and total_revenue > 0:

            market_sales["Revenue Share %"] = (
                market_sales["Revenue"] / total_revenue * 100
            )

            _ranking_chart(
                t, market_sales, "Market",
                "Top 10 Markets by Revenue", t["teal"], "bi_market_chart",
            )

            _ranking_table(market_sales)

            top_market = market_sales.iloc[0]

            _insight(
                "Leading Market",
                f"{top_market['Market']} generated "
                f"{_money(top_market['Revenue'])} in revenue.",
            )

    # -----------------------------------------------------
    # BUSINESS SUMMARY
    # -----------------------------------------------------

    st.markdown("---")

    _section(
        "Business Summary",
        "A final overview of the selected sales information.",
    )

    summary_left, summary_right = st.columns(2)

    with summary_left:

        if filtered_df["_date"].notna().any():

            start_date = filtered_df["_date"].min().strftime("%d %b %Y")
            end_date = filtered_df["_date"].max().strftime("%d %b %Y")

            _insight(
                "Sales Period",
                f"Your selected data covers {start_date} to {end_date}.",
            )

        else:

            _insight(
                "Sales Period",
                "Date information is not available.",
            )

    with summary_right:

        _insight(
            "Analysis Coverage",
            f"This analysis includes {total_records:,} sales records "
            f"and total revenue of {_money(total_revenue)}.",
        )

    # -----------------------------------------------------
    # DOWNLOAD REPORT
    # -----------------------------------------------------

    st.markdown("---")

    _section(
        "Download Business Report",
        "Export the filtered sales records used in this analysis.",
    )

    export_data = filtered_df.drop(
        columns=["_date", "_sales"], errors="ignore"
    )

    csv_data = to_csv_bytes(("insights", filter_key), export_data)

    st.download_button(
        "⬇ Download Business Analysis Report",
        data=csv_data,
        file_name="DataVision_AI_Business_Insights.csv",
        mime="text/csv",
        width="stretch",
    )

    # -----------------------------------------------------
    # NAVIGATION AND FOOTER
    # -----------------------------------------------------

    _bottom_navigation()
    render_footer()