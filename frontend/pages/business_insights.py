import base64
import html
import pandas as pd
import plotly.express as px
import streamlit as st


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


def _svg_img(svg_code: str, width: int, height: int) -> str:
    b64 = base64.b64encode(svg_code.strip().encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" '
        f'style="display:inline-block;vertical-align:middle;flex-shrink:0;" alt="" />'
    )


def _datavision_logo(size: int = 22) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">
        <defs>
            <linearGradient id="dvBiFooterLogo" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#4F46E5"/>
                <stop offset="52%" stop-color="#8B5CF6"/>
                <stop offset="100%" stop-color="#EC4899"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvBiFooterLogo)"/>
        <rect x="11" y="26" width="5" height="11" rx="2.2" fill="#FFFFFF"/>
        <rect x="20.5" y="21" width="5" height="16" rx="2.2" fill="#2DD4BF"/>
        <rect x="30" y="16" width="5" height="21" rx="2.2" fill="#FBBF24"/>
        <path d="M12.5 22L22.5 16.5L34.5 10.5" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <polyline points="29.5,10 35,10.2 33.2,15.5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """
    return _svg_img(svg, size, size)


def _users_icon(color: str, size: int = 14) -> str:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="1.9" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>'
        f'<circle cx="9" cy="7" r="4"/>'
        f'<path d="M23 21v-2a4 4 0 0 0-3-3.87"/>'
        f'<path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
    )
    return _svg_img(svg, size, size)


# =========================================================
# PROFESSIONAL DESIGN
# =========================================================

def _apply_design(t):

    _render_html(
        f"""
        <style>

        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

        html, body, .stApp,
        [data-testid="stAppViewContainer"] {{
            background: {t["bg"]} !important;
            color: {t["text"]} !important;
            font-family: 'Inter', sans-serif !important;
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
            font-family: 'Inter', sans-serif !important;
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

        /* SINGLE-LINE FOOTER */

        .bi-footer {{
            border-top: 1px solid {t["border"]};
            margin-top: 32px;
            padding: 20px 12px 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-wrap: wrap;
            gap: 8px;
            text-align: center;
            color: {t["muted"]} !important;
            font-size: 12.5px;
            font-weight: 500;
        }}

        .bi-footer strong {{
            color: {t["text"]} !important;
            font-weight: 800;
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
# CHART DESIGN - DARK AND LIGHT MODE
# =========================================================

def _chart_layout(fig, t, height=390):

    text_color = "#F5F1FF" if t["dark"] else "#211638"
    muted_color = "#D0C5E5" if t["dark"] else "#625B78"

    background = "#171029" if t["dark"] else "#FFFFFF"
    grid_color = "#49395F" if t["dark"] else "#E8E1F2"

    fig.update_layout(
        template="plotly_dark" if t["dark"] else "plotly_white",
        paper_bgcolor=background,
        plot_bgcolor=background,
        font=dict(
            family="Inter, Arial, sans-serif",
            size=12,
            color=text_color,
        ),
        title=dict(
            font=dict(
                size=19,
                color=text_color,
                family="Inter, Arial, sans-serif",
            ),
            x=0.02,
            xanchor="left",
        ),
        height=height,
        margin=dict(
            l=35,
            r=45,
            t=75,
            b=55,
        ),
        legend=dict(
            font=dict(
                color=text_color,
                size=12,
            ),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor="#30234D" if t["dark"] else "#211638",
            bordercolor="#B293FF",
            font=dict(
                color="#FFFFFF",
                size=13,
                family="Inter, Arial, sans-serif",
            ),
        ),
        hovermode="closest",
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor=grid_color,
        linecolor=muted_color,
        tickfont=dict(
            color=muted_color,
            size=11,
        ),
        title_font=dict(
            color=text_color,
            size=13,
        ),
        zerolinecolor=grid_color,
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=grid_color,
        linecolor=muted_color,
        tickfont=dict(
            color=muted_color,
            size=11,
        ),
        title_font=dict(
            color=text_color,
            size=13,
        ),
        zerolinecolor=grid_color,
    )

    return fig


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
            use_container_width=True,
        ):
            _navigate("Sales Forecasting")

    with right:
        if st.button(
            "← Back to Dashboard",
            key="bi_back_dashboard",
            use_container_width=True,
        ):
            _navigate("Dashboard")


# =========================================================
# SINGLE-LINE FOOTER
# =========================================================

def _footer():

    users_color = "#FF78B7" if _theme()["dark"] else "#EC4899"

    _render_html(
        f"""
        <div class="bi-footer">
            {_datavision_logo(22)}
            <span>&copy; 2026 DataVision AI</span>
            <span>&bull;</span>
            {_users_icon(users_color, 14)}
            <span>Developed by <strong>Hareem &amp; Eshaal</strong></span>
        </div>
        """
    )


# =========================================================
# MAIN BUSINESS INSIGHTS PAGE
# =========================================================

def show_business_insights_page():

    t = _theme()
    _apply_design(t)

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
            use_container_width=True,
        ):
            _navigate("Data Cleaning")

        _bottom_navigation()
        _footer()
        return

    try:
        prepared = _prepare_business_data(cleaned_df)
        df = prepared["data"].copy()

    except (ValueError, TypeError) as exc:

        st.error(str(exc))

        _bottom_navigation()
        _footer()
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

    filtered_df = df.copy()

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

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start_date, end_date = date_range
            filtered_df = filtered_df[
                (filtered_df["_date"].dt.date >= start_date)
                & (filtered_df["_date"].dt.date <= end_date)
            ]
        elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
            filtered_df = filtered_df[
                filtered_df["_date"].dt.date == date_range[0]
            ]

    filter_cols = st.columns(2)

    if product_col is not None:

        with filter_cols[0]:

            products = sorted(
                df[product_col].dropna().astype(str).unique().tolist()
            )

            selected_product = st.selectbox(
                "Product filter",
                ["All Products"] + products,
                key="bi_product_filter",
            )

            if selected_product != "All Products":

                filtered_df = filtered_df[
                    filtered_df[product_col].astype(str) == selected_product
                ]

    if country_col is not None:

        with filter_cols[1]:

            markets = sorted(
                df[country_col].dropna().astype(str).unique().tolist()
            )

            selected_market = st.selectbox(
                "Market filter",
                ["All Markets"] + markets,
                key="bi_market_filter",
            )

            if selected_market != "All Markets":

                filtered_df = filtered_df[
                    filtered_df[country_col].astype(str) == selected_market
                ]

    if filtered_df.empty:

        st.warning("No sales records match your selected filters.")

        _bottom_navigation()
        _footer()
        return

    # -----------------------------------------------------
    # BUSINESS OVERVIEW
    # -----------------------------------------------------

    total_revenue = float(filtered_df["_sales"].sum())
    total_records = len(filtered_df)
    average_sale = float(filtered_df["_sales"].mean())

    total_customers = (
        int(filtered_df[customer_col].nunique())
        if customer_col is not None
        else None
    )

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

        daily = (
            filtered_df.dropna(subset=["_date"])
            .groupby(filtered_df["_date"].dt.date)["_sales"]
            .sum()
            .reset_index()
        )

        daily.columns = ["Date", "Revenue"]

        monthly = (
            filtered_df.dropna(subset=["_date"])
            .assign(
                Month=filtered_df["_date"].dt.to_period("M").astype(str)
            )
            .groupby("Month", as_index=False)["_sales"]
            .sum()
            .sort_values("Month")
        )

        monthly.columns = ["Month", "Revenue"]

        tab1, tab2 = st.tabs([
            "Daily Revenue",
            "Monthly Revenue",
        ])

        with tab1:

            fig = px.line(
                daily,
                x="Date",
                y="Revenue",
                markers=True,
                title="Daily Revenue Trend",
            )

            fig.update_traces(
                line=dict(color=t["purple"], width=3),
                marker=dict(
                    size=7,
                    color=t["pink"],
                    line=dict(width=1, color="#FFFFFF"),
                ),
            )

            fig.update_traces(
                hovertemplate=(
                    "<b>Date:</b> %{x}<br>"
                    "<b>Revenue:</b> %{y:,.2f}"
                    "<extra></extra>"
                )
            )

            st.plotly_chart(
                _chart_layout(fig, t),
                width="stretch",
                key="bi_daily_chart",
            )

        with tab2:

            fig = px.bar(
                monthly,
                x="Month",
                y="Revenue",
                title="Monthly Revenue Comparison",
                text="Revenue",
            )

            fig.update_traces(
                marker_color=t["pink"],
                texttemplate="%{y:,.0f}",
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "<b>Month:</b> %{x}<br>"
                    "<b>Revenue:</b> %{y:,.2f}"
                    "<extra></extra>"
                ),
            )

            st.plotly_chart(
                _chart_layout(fig, t),
                width="stretch",
                key="bi_monthly_chart",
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

        product_sales = (
            filtered_df.groupby(product_col, dropna=True)["_sales"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        product_sales.columns = ["Product", "Revenue"]

        if not product_sales.empty and total_revenue > 0:

            product_sales["Revenue Share %"] = (
                product_sales["Revenue"] / total_revenue * 100
            )

            fig = px.bar(
                product_sales.sort_values("Revenue"),
                x="Revenue",
                y="Product",
                orientation="h",
                title="Top 10 Products by Revenue",
                text="Revenue",
            )

            fig.update_traces(
                marker_color=t["pink"],
                texttemplate="%{x:,.0f}",
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "<b>Product:</b> %{y}<br>"
                    "<b>Revenue:</b> %{x:,.2f}"
                    "<extra></extra>"
                ),
            )

            st.plotly_chart(
                _chart_layout(fig, t, 430),
                width="stretch",
                key="bi_product_chart",
            )

            st.dataframe(
                product_sales,
                width="stretch",
                hide_index=True,
                column_config={
                    "Revenue": st.column_config.NumberColumn(
                        format="%.2f"
                    ),
                    "Revenue Share %": st.column_config.NumberColumn(
                        format="%.2f%%"
                    ),
                },
            )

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

        customer_sales = (
            filtered_df.groupby(customer_col, dropna=True)["_sales"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        customer_sales.columns = ["Customer", "Revenue"]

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

            fig = px.bar(
                customer_sales.sort_values("Revenue"),
                x="Revenue",
                y="Customer",
                orientation="h",
                title="Top 10 Customers by Revenue",
            )

            fig.update_traces(
                marker_color=t["purple"],
                hovertemplate=(
                    "<b>Customer:</b> %{y}<br>"
                    "<b>Revenue:</b> %{x:,.2f}"
                    "<extra></extra>"
                ),
            )

            st.plotly_chart(
                _chart_layout(fig, t, 420),
                width="stretch",
                key="bi_customer_chart",
            )

            st.dataframe(
                customer_sales,
                width="stretch",
                hide_index=True,
                column_config={
                    "Revenue": st.column_config.NumberColumn(
                        format="%.2f"
                    ),
                    "Revenue Share %": st.column_config.NumberColumn(
                        format="%.2f%%"
                    ),
                },
            )

    # -----------------------------------------------------
    # MARKET PERFORMANCE
    # -----------------------------------------------------

    if country_col is not None:

        st.markdown("---")

        _section(
            "Market Performance",
            "Compare revenue across countries, regions or markets.",
        )

        market_sales = (
            filtered_df.groupby(country_col, dropna=True)["_sales"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        market_sales.columns = ["Market", "Revenue"]

        if not market_sales.empty and total_revenue > 0:

            market_sales["Revenue Share %"] = (
                market_sales["Revenue"] / total_revenue * 100
            )

            fig = px.bar(
                market_sales.sort_values("Revenue"),
                x="Revenue",
                y="Market",
                orientation="h",
                title="Top 10 Markets by Revenue",
            )

            fig.update_traces(
                marker_color=t["teal"],
                hovertemplate=(
                    "<b>Market:</b> %{y}<br>"
                    "<b>Revenue:</b> %{x:,.2f}"
                    "<extra></extra>"
                ),
            )

            st.plotly_chart(
                _chart_layout(fig, t, 420),
                width="stretch",
                key="bi_market_chart",
            )

            st.dataframe(
                market_sales,
                width="stretch",
                hide_index=True,
                column_config={
                    "Revenue": st.column_config.NumberColumn(
                        format="%.2f"
                    ),
                    "Revenue Share %": st.column_config.NumberColumn(
                        format="%.2f%%"
                    ),
                },
            )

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

    csv_data = export_data.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "⬇ Download Business Analysis Report",
        data=csv_data,
        file_name="DataVision_AI_Business_Insights.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # -----------------------------------------------------
    # NAVIGATION AND FOOTER
    # -----------------------------------------------------

    _bottom_navigation()
    _footer()