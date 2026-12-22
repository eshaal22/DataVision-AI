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
)
from models.customer_clustering import (
    prepare_customer_data,
    cluster_customers,
)


# ============================================================
# THEME
# ============================================================

def _theme():
    if st.session_state.get("dashboard_dark_mode", False):
        return {
            "bg": "#0A0712",
            "frame": "#151026",
            "card": "#1B142E",
            "text": "#F5F0FF",
            "muted": "#C7BBE0",
            "border": "#493765",
            "purple": "#B995FF",
            "pink": "#FF78B7",
            "teal": "#42D8C5",
            "orange": "#FFAD42",
            "grid": "#34274A",
        }

    return {
        "bg": "#ECE7F8",
        "frame": "#F7F5FC",
        "card": "#FFFFFF",
        "text": "#211638",
        "muted": "#716982",
        "border": "#DED4EF",
        "purple": "#713BDB",
        "pink": "#F04491",
        "teal": "#18B8A6",
        "orange": "#FFAD42",
        "grid": "#EEE9F5",
    }


# ============================================================
# NAVIGATION
# ============================================================

def _go_to(page):
    st.session_state["page"] = page
    st.rerun()


def _bottom_navigation():
    st.markdown("---")

    left, right = st.columns(2)

    with left:
        if st.button(
            "← Back to Sales Forecasting",
            key="seg_back_forecasting",
            width="stretch",
        ):
            _go_to("Sales Forecasting")

    with right:
        if st.button(
            "Continue to Business Insights →",
            key="seg_continue_insights",
            type="primary",
            width="stretch",
        ):
            _go_to("Business Insights")


# ============================================================
# PAGE STYLING
# ============================================================

def _apply_styles(t):
    st.html(f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        background: {t["bg"]} !important;
    }}

    [data-testid="stMain"] {{
        background: transparent !important;
    }}

    [data-testid="stHeader"] {{
        background: transparent !important;
    }}

    [data-testid="stMainBlockContainer"] {{
        max-width: 1300px !important;
        margin: 22px auto 45px !important;
        padding: 34px !important;
        background: {t["frame"]} !important;
        border: 2px solid {t["border"]} !important;
        border-radius: 25px !important;
        box-shadow: 0 15px 45px rgba(80,45,140,0.12);
    }}

    .seg-hero {{
        background: linear-gradient(125deg, #21183F, #713BDB 60%, #F04491);
        padding: 42px;
        border-radius: 22px;
        color: white;
        margin: 18px 0 30px;
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.25);
    }}

    .seg-hero:after {{
        content: "";
        position: absolute;
        width: 190px;
        height: 190px;
        border-radius: 50%;
        right: -45px;
        top: -65px;
        background: rgba(255,255,255,0.10);
    }}

    .seg-hero-label {{
        color: #E9DFFF;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
    }}

    .seg-hero h1 {{
        color: white !important;
        font-size: 35px !important;
        font-weight: 850 !important;
        margin: 12px 0 !important;
    }}

    .seg-hero p {{
        color: #F4EFFF !important;
        font-size: 14px;
        line-height: 1.8;
        max-width: 760px;
        margin: 0;
    }}

    .seg-heading {{
        color: {t["text"]};
        font-size: 21px;
        font-weight: 850;
        margin-top: 30px;
        margin-bottom: 5px;
    }}

    .seg-subheading {{
        color: {t["muted"]};
        font-size: 12px;
        margin-bottom: 18px;
    }}

    .seg-card {{
        background: {t["card"]};
        border: 1.5px solid {t["border"]};
        border-radius: 18px;
        padding: 22px;
        min-height: 145px;
        margin-bottom: 15px;
        box-shadow: 0 5px 15px rgba(30,15,60,0.05);
        transition: all 0.25s ease;
    }}

    .seg-card:hover {{
        transform: translateY(-5px);
        border-color: {t["pink"]};
        box-shadow: 0 10px 28px rgba(113,59,219,0.16);
    }}

    .seg-card-title {{
        color: {t["text"]};
        font-size: 13px;
        font-weight: 800;
        margin-bottom: 12px;
    }}

    .seg-card-value {{
        font-size: 27px;
        font-weight: 850;
    }}

    .seg-card-note {{
        color: {t["muted"]};
        font-size: 11px;
        margin-top: 7px;
    }}

    [data-testid="stMetric"] {{
        background: {t["card"]};
        border: 1.5px solid {t["border"]};
        border-radius: 16px;
        padding: 17px;
        transition: all 0.2s ease;
    }}

    [data-testid="stMetric"]:hover {{
        transform: translateY(-3px);
        border-color: {t["purple"]};
        box-shadow: 0 8px 22px rgba(113,59,219,0.13);
    }}

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p {{
        color: {t["muted"]} !important;
        font-weight: 650 !important;
    }}

    [data-testid="stMetricValue"] {{
        color: {t["text"]} !important;
        font-weight: 850 !important;
    }}

    div[data-testid="stPlotlyChart"] {{
        background: {t["card"]};
        border: 1.5px solid {t["border"]};
        border-radius: 18px;
        padding: 10px;
    }}

    [data-testid="stDataFrame"] {{
        border: 1.5px solid {t["border"]};
        border-radius: 15px;
        overflow: hidden;
    }}

    [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
        background: {t["card"]} !important;
        border: 1.5px solid {t["border"]} !important;
        border-radius: 11px !important;
    }}

    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p {{
        color: {t["text"]} !important;
        font-weight: 700 !important;
    }}

    [data-testid="stButton"] button,
    [data-testid="stDownloadButton"] button {{
        border-radius: 12px !important;
        min-height: 43px !important;
        font-weight: 750 !important;
        transition: all 0.2s ease !important;
    }}

    [data-testid="stButton"] button:hover,
    [data-testid="stDownloadButton"] button:hover {{
        transform: translateY(-2px);
        border-color: {t["pink"]} !important;
        box-shadow: 0 7px 18px rgba(240,68,145,0.15);
    }}

    .seg-insight {{
        background: {t["card"]};
        border: 1.5px solid {t["border"]};
        border-left: 5px solid {t["purple"]};
        border-radius: 15px;
        padding: 20px;
        color: {t["text"]};
        font-size: 13px;
        line-height: 1.9;
    }}

    .seg-insight strong {{
        color: {t["purple"]};
    }}

    @media(max-width: 768px) {{
        [data-testid="stMainBlockContainer"] {{
            padding: 17px !important;
            margin: 8px !important;
        }}

        .seg-hero {{
            padding: 25px;
        }}

        .seg-hero h1 {{
            font-size: 27px !important;
        }}
    }}
    </style>
    """)


# ============================================================
# PAGE COMPONENTS
# ============================================================

def _heading(title, subtitle):
    st.html(f"""
    <div class="seg-heading">{html.escape(title)}</div>
    <div class="seg-subheading">{html.escape(subtitle)}</div>
    """)


def _group_card(title, count, sales, percentage, color):
    st.html(f"""
    <div class="seg-card">
        <div class="seg-card-title">{html.escape(str(title))}</div>
        <div class="seg-card-value" style="color:{color}">{count:,}</div>
        <div class="seg-card-note">Customers in this group</div>
        <div class="seg-card-note">
            Sales: {sales:,.2f} &nbsp; | &nbsp; {percentage:.1f}% of customers
        </div>
    </div>
    """)


def _chart(t, kind, data, title, height=380, **options):
    colors = chart_colors(
        t["card"], t["text"], t["muted"], t["grid"], t["purple"]
    )
    show_chart(build_chart(kind, data, colors, title, height, **options))


# ============================================================
# CACHED ANALYSIS
# ============================================================

@st.cache_data(scope="session", max_entries=2, show_spinner=False)
def _cached_customer_data(key, _df):
    return prepare_customer_data(_df)


@st.cache_data(scope="session", max_entries=8, show_spinner=False)
def _cached_clusters(key, number_of_groups, _customers):
    return cluster_customers(_customers, number_of_groups=number_of_groups)


# ============================================================
# MAIN PAGE
# ============================================================

def show_customer_segmentation_page():
    t = _theme()
    _apply_styles(t)
    apply_polish()

    # Top navigation
    left, right = st.columns([5, 2])

    with left:
        st.caption("DATAVISION AI  /  CUSTOMER ANALYSIS")

    with right:
        if st.button(
            "← Back to Dashboard",
            key="seg_back_dashboard",
            width="stretch",
        ):
            _go_to("Dashboard")

    # Hero
    st.html("""
    <div class="seg-hero">
        <div class="seg-hero-label">UNDERSTAND YOUR CUSTOMERS</div>
        <h1>Customer Segmentation</h1>
        <p>
            Discover your most valuable customers, understand buying habits,
            identify customers who may stop purchasing, and make better business decisions.
        </p>
    </div>
    """)

    # Get uploaded and cleaned data
    df = st.session_state.get("cleaned_sales_dataset")

    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        st.warning("No cleaned sales data found. Please upload and clean your data first.")
        _bottom_navigation()
        render_footer()
        return

    # Prepare customers
    data_key = dataset_key(df)
    customers, error = _cached_customer_data(data_key, df)

    if error:
        st.warning(error)
        _bottom_navigation()
        render_footer()
        return

    if customers is None or len(customers) < 2:
        st.warning("At least two customers are needed for customer segmentation.")
        _bottom_navigation()
        render_footer()
        return

    # Algorithm settings
    _heading(
        "Segmentation Settings",
        "Choose how many customer groups the K-Means algorithm should find.",
    )

    setting_col, info_col = st.columns([1, 2])

    with setting_col:
        number_of_groups = st.select_slider(
            "Number of customer groups",
            options=[2, 3, 4, 5],
            value=4,
            key="seg_number_of_groups",
        )

    with info_col:
        st.info(
            "K-Means compares customer purchase patterns and places similar "
            "customers into the same group. The final number may be lower "
            "if your dataset does not contain enough different customers."
        )

    with st.spinner("Analyzing customer purchase behaviour..."):
        customers, error = _cached_clusters(
            data_key,
            number_of_groups,
            customers,
        )

    if error:
        st.warning(error)
        _bottom_navigation()
        render_footer()
        return

    # --------------------------------------------------------
    # CUSTOMER OVERVIEW
    # --------------------------------------------------------

    _heading(
        "Your Customer Overview",
        "A summary of your customers and their purchase activity.",
    )

    total_customers = len(customers)
    total_sales = customers["total_spent"].sum()
    total_orders = customers["total_orders"].sum()
    average_spend = customers["total_spent"].mean()
    average_orders = customers["total_orders"].mean()

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.metric("Total Customers", f"{total_customers:,}")

    with k2:
        st.metric("Total Sales", f"{total_sales:,.2f}")

    with k3:
        st.metric("Total Orders", f"{total_orders:,.0f}")

    with k4:
        st.metric("Average Customer Spend", f"{average_spend:,.2f}")

    # --------------------------------------------------------
    # CUSTOMER GROUP SUMMARY
    # --------------------------------------------------------

    st.markdown("---")

    _heading(
        "Your Customer Groups",
        "The algorithm has grouped customers according to their buying behaviour.",
    )

    group_summary = customers.groupby("Customer Group").agg(
        customers=("Customer", "count"),
        sales=("total_spent", "sum"),
        average_spend=("total_spent", "mean"),
        average_orders=("total_orders", "mean"),
        average_recency=("recency", "mean"),
    ).reset_index()

    group_summary["percentage"] = (
        group_summary["customers"] / total_customers * 100
    )

    group_summary = group_summary.sort_values(
        "sales", ascending=False, ignore_index=True
    )

    group_colors = {
        "High-Value Customers": t["purple"],
        "Frequent Customers": t["pink"],
        "At-Risk Customers": t["orange"],
        "Occasional Customers": t["teal"],
    }

    card_columns = st.columns(2)

    for index, row in group_summary.iterrows():
        title = row["Customer Group"]
        color = group_colors.get(title, t["purple"])

        with card_columns[index % 2]:
            _group_card(
                title,
                int(row["customers"]),
                float(row["sales"]),
                float(row["percentage"]),
                color,
            )

    # --------------------------------------------------------
    # RFM ANALYSIS
    # --------------------------------------------------------

    st.markdown("---")

    _heading(
        "RFM Customer Analysis",
        "RFM looks at how recently, how often, and how much each customer buys.",
    )

    r1, r2, r3 = st.columns(3)

    with r1:
        st.metric("Average Recency", f"{customers['recency'].mean():.1f} days")

    with r2:
        st.metric("Average Purchase Frequency", f"{average_orders:.1f} orders")

    with r3:
        st.metric("Average Monetary Value", f"{average_spend:,.2f}")

    st.markdown("""
    - **Recency:** How many days since the customer's last purchase. Lower is better.
    - **Frequency:** How many different orders the customer placed. Higher is better.
    - **Monetary:** How much the customer spent. Higher is better.
    """)

    rfm_left, rfm_right = st.columns(2)

    with rfm_left:
        score_counts = (
            customers["RFM_Total"]
            .value_counts()
            .sort_index()
            .rename_axis("RFM Score")
            .reset_index(name="Customers")
        )

        _chart(
            t, "bar", score_counts, "Customer RFM Score Distribution", 340,
            px_args={"x": "RFM Score", "y": "Customers"},
            trace={
                "marker_color": t["purple"],
                "hovertemplate": (
                    "RFM score %{x}<br>Customers: %{y:,}<extra></extra>"
                ),
            },
            layout={"xaxis_dtick": 1},
        )

    with rfm_right:
        _chart(
            t, "bar", group_summary, "Average Spending by Customer Group", 340,
            px_args={
                "x": "Customer Group",
                "y": "average_spend",
                "color": "Customer Group",
                "color_discrete_map": group_colors,
                "labels": {"average_spend": "Average Spend"},
            },
            trace={
                "hovertemplate": (
                    "%{x}<br>Average spend: %{y:,.2f}<extra></extra>"
                ),
            },
            layout={"showlegend": False, "xaxis_title": None},
        )

    # --------------------------------------------------------
    # CUSTOMER GROUP COMPARISON
    # --------------------------------------------------------

    st.markdown("---")

    _heading(
        "Customer Group Comparison",
        "Compare the number of customers and sales contribution of each group.",
    )

    chart_left, chart_right = st.columns(2)

    with chart_left:
        _chart(
            t, "bar", group_summary, "Customers in Each Group",
            px_args={
                "x": "customers",
                "y": "Customer Group",
                "orientation": "h",
                "color": "Customer Group",
                "color_discrete_map": group_colors,
                "text": "customers",
                "labels": {"customers": "Customers"},
            },
            trace={
                "texttemplate": "%{x:,}",
                "textposition": "outside",
                "cliponaxis": False,
                "hovertemplate": "%{y}<br>Customers: %{x:,}<extra></extra>",
            },
            layout={"showlegend": False, "yaxis_title": None},
        )

    with chart_right:
        _chart(
            t, "pie", group_summary, "Sales Contribution",
            px_args={
                "names": "Customer Group",
                "values": "sales",
                "hole": 0.55,
                "color": "Customer Group",
                "color_discrete_map": group_colors,
            },
            trace={
                "texttemplate": "%{percent:.1%}",
                "hovertemplate": (
                    "%{label}<br>Sales: %{value:,.2f}"
                    "<br>Share: %{percent:.1%}<extra></extra>"
                ),
            },
        )

    # --------------------------------------------------------
    # CUSTOMER SPENDING PATTERNS
    # --------------------------------------------------------

    st.markdown("---")

    _heading(
        "Customer Spending Patterns",
        "See how purchase frequency and spending differ between customers.",
    )

    _chart(
        t, "scatter", customers, "Orders and Spend per Customer", 450,
        px_args={
            "x": "total_orders",
            "y": "total_spent",
            "color": "Customer Group",
            "color_discrete_map": group_colors,
            "hover_data": {
                "Customer": True,
                "total_spent": ":,.2f",
                "total_items": ":,.0f",
                "recency": ":,.0f",
            },
            "labels": {
                "total_orders": "Number of Orders",
                "total_spent": "Total Customer Spend",
                "total_items": "Total Items",
                "recency": "Days Since Last Purchase",
            },
        },
        trace={"marker": {"size": 8, "opacity": 0.8}},
    )

    # --------------------------------------------------------
    # CUSTOMER DETAILS
    # --------------------------------------------------------

    st.markdown("---")

    _heading(
        "Customer Details",
        "Search and filter your customers to explore their purchase behaviour.",
    )

    group_options = ["All Customers"] + group_summary["Customer Group"].tolist()

    selected_group = st.selectbox(
        "Filter by customer group",
        group_options,
        key="seg_customer_filter",
    )

    search_text = st.text_input(
        "Search customer ID",
        placeholder="Enter a customer ID...",
        key="seg_customer_search",
    )

    display_data = customers

    if selected_group != "All Customers":
        display_data = display_data[
            display_data["Customer Group"] == selected_group
        ]

    if search_text.strip():
        display_data = display_data[
            display_data["Customer"].astype(str).str.contains(
                search_text.strip(), case=False, na=False
            )
        ]

    display_columns = [
        "Customer",
        "Customer Group",
        "total_spent",
        "total_orders",
        "total_items",
        "recency",
        "RFM_Total",
    ]

    display_data = display_data[display_columns].rename(
        columns={
            "total_spent": "Total Spend",
            "total_orders": "Total Orders",
            "total_items": "Total Items",
            "recency": "Days Since Last Purchase",
            "RFM_Total": "RFM Score",
        }
    )

    st.dataframe(
        display_data,
        width="stretch",
        hide_index=True,
        column_config={
            "Total Spend": st.column_config.NumberColumn(format=MONEY),
            "Total Orders": st.column_config.NumberColumn(format=WHOLE),
            "Total Items": st.column_config.NumberColumn(format=WHOLE),
            "Days Since Last Purchase": st.column_config.NumberColumn(format=WHOLE),
            "RFM Score": st.column_config.NumberColumn(format="%d"),
        },
    )

    st.caption(f"Showing {len(display_data):,} customers.")

    # --------------------------------------------------------
    # DOWNLOAD REPORT
    # --------------------------------------------------------

    st.markdown("---")

    _heading(
        "Download Customer Report",
        "Save your customer groups and RFM results as a CSV file.",
    )

    csv_data = to_csv_bytes(
        ("segments", data_key, number_of_groups), customers
    )

    st.download_button(
        "⬇ Download Complete Customer Report",
        data=csv_data,
        file_name="DataVision_AI_Customer_Segmentation.csv",
        mime="text/csv",
        width="stretch",
    )

    # --------------------------------------------------------
    # BUSINESS INSIGHT
    # --------------------------------------------------------

    best_group = group_summary.sort_values(
        "sales", ascending=False
    ).iloc[0]

    st.markdown("---")

    _heading(
        "What Your Business Should Notice",
        "A quick finding from your customer data.",
    )

    st.html(f"""
    <div class="seg-insight">
        <strong>{html.escape(str(best_group["Customer Group"]))}</strong>
        contribute the highest total sales, bringing in
        <strong>{best_group["sales"]:,.2f}</strong>.

        This group may be important to your business.
        Consider keeping these customers engaged with useful offers,
        good service, and relevant recommendations.
    </div>
    """)

    # --------------------------------------------------------
    # FOOTER AND NAVIGATION
    # --------------------------------------------------------

    _bottom_navigation()
    render_footer()