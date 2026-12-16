import html

import pandas as pd
import plotly.express as px
import streamlit as st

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
            use_container_width=True,
        ):
            _go_to("Sales Forecasting")

    with right:
        if st.button(
            "Continue to Business Insights →",
            key="seg_continue_insights",
            type="primary",
            use_container_width=True,
        ):
            _go_to("Business Insights")


# ============================================================
# FOOTER
# ============================================================

def _footer(t):
    st.html(f"""
    <div class="seg-footer">
        <div class="seg-footer-brand">DataVision AI</div>
        <div class="seg-footer-tagline">Smarter Data, Sharper Decisions.</div>
        <div class="seg-footer-line"></div>
        <div>© 2026 DataVision AI</div>
        <div>Developed by <strong>Hareem &amp; Eshaal</strong></div>
    </div>
    """)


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

    .seg-footer {{
        margin-top: 42px;
        padding: 25px 10px 5px;
        border-top: 1px solid {t["border"]};
        text-align: center;
        color: {t["muted"]};
        font-size: 11px;
        line-height: 2;
    }}

    .seg-footer-brand {{
        color: {t["purple"]};
        font-size: 17px;
        font-weight: 900;
        letter-spacing: 0.5px;
    }}

    .seg-footer-tagline {{
        color: {t["muted"]};
        font-size: 11px;
    }}

    .seg-footer-line {{
        width: 65px;
        height: 3px;
        margin: 12px auto;
        border-radius: 5px;
        background: linear-gradient(90deg, #713BDB, #F04491, #18B8A6);
    }}

    .seg-footer strong {{
        color: {t["pink"]};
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


def _style_chart(fig, t, height=380):
    fig.update_layout(
        height=height,
        paper_bgcolor=t["card"],
        plot_bgcolor=t["card"],
        font=dict(color=t["text"], family="Manrope, sans-serif"),
        margin=dict(l=15, r=25, t=35, b=35),
        legend_title_text="",
    )
    fig.update_xaxes(gridcolor=t["grid"], zerolinecolor=t["grid"])
    fig.update_yaxes(gridcolor=t["grid"], zerolinecolor=t["grid"])
    return fig


# ============================================================
# MAIN PAGE
# ============================================================

def show_customer_segmentation_page():
    t = _theme()
    _apply_styles(t)

    # Top navigation
    left, right = st.columns([5, 2])

    with left:
        st.caption("DATAVISION AI  /  CUSTOMER ANALYSIS")

    with right:
        if st.button(
            "← Back to Dashboard",
            key="seg_back_dashboard",
            use_container_width=True,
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
        _footer(t)
        return

    # Prepare customers
    customers, error = prepare_customer_data(df)

    if error:
        st.warning(error)
        _bottom_navigation()
        _footer(t)
        return

    if customers is None or len(customers) < 2:
        st.warning("At least two customers are needed for customer segmentation.")
        _bottom_navigation()
        _footer(t)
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
        customers, error = cluster_customers(
            customers,
            number_of_groups=number_of_groups,
        )

    if error:
        st.warning(error)
        _bottom_navigation()
        _footer(t)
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
        "sales", ascending=False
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
        st.markdown("**Customer RFM Score Distribution**")

        rfm_chart = px.histogram(
            customers,
            x="RFM_Total",
            nbins=10,
            color_discrete_sequence=[t["purple"]],
            labels={"RFM_Total": "RFM Score"},
        )

        rfm_chart = _style_chart(rfm_chart, t, 330)
        st.plotly_chart(rfm_chart, width="stretch", theme=None)

    with rfm_right:
        st.markdown("**Average Spending by Customer Group**")

        spend_chart = px.bar(
            group_summary,
            x="Customer Group",
            y="average_spend",
            color="Customer Group",
            color_discrete_map=group_colors,
            labels={
                "Customer Group": "Customer Group",
                "average_spend": "Average Spend",
            },
        )

        spend_chart.update_layout(xaxis_tickangle=-20)
        spend_chart = _style_chart(spend_chart, t, 330)
        st.plotly_chart(spend_chart, width="stretch", theme=None)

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
        st.markdown("**Customers in Each Group**")

        count_chart = px.bar(
            group_summary,
            x="customers",
            y="Customer Group",
            orientation="h",
            color="Customer Group",
            color_discrete_map=group_colors,
            text="customers",
        )

        count_chart.update_traces(
            textposition="outside",
            cliponaxis=False,
        )

        count_chart = _style_chart(count_chart, t, 380)
        count_chart.update_layout(showlegend=False)
        st.plotly_chart(count_chart, width="stretch", theme=None)

    with chart_right:
        st.markdown("**Sales Contribution**")

        sales_chart = px.pie(
            group_summary,
            names="Customer Group",
            values="sales",
            hole=0.55,
            color="Customer Group",
            color_discrete_map=group_colors,
        )

        sales_chart = _style_chart(sales_chart, t, 380)
        st.plotly_chart(sales_chart, width="stretch", theme=None)

    # --------------------------------------------------------
    # CUSTOMER SPENDING PATTERNS
    # --------------------------------------------------------

    st.markdown("---")

    _heading(
        "Customer Spending Patterns",
        "See how purchase frequency and spending differ between customers.",
    )

    scatter = px.scatter(
        customers,
        x="total_orders",
        y="total_spent",
        color="Customer Group",
        color_discrete_map=group_colors,
        hover_data=["Customer", "total_items", "recency"],
        labels={
            "total_orders": "Number of Orders",
            "total_spent": "Total Customer Spend",
        },
    )

    scatter = _style_chart(scatter, t, 430)
    st.plotly_chart(scatter, width="stretch", theme=None)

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

    display_data = customers.copy()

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
            "Total Spend": st.column_config.NumberColumn(format="%.2f"),
            "Total Orders": st.column_config.NumberColumn(format="%d"),
            "Total Items": st.column_config.NumberColumn(format="%.0f"),
            "Days Since Last Purchase": st.column_config.NumberColumn(format="%d"),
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

    csv_data = customers.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "⬇ Download Complete Customer Report",
        data=csv_data,
        file_name="DataVision_AI_Customer_Segmentation.csv",
        mime="text/csv",
        use_container_width=True,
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
    _footer(t)