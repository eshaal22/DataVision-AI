import base64
import html

import numpy as np
import pandas as pd
import streamlit as st

from frontend.components.data_cache import dataset_key, to_csv_bytes
from frontend.components.ui import (
    MONEY,
    apply_polish,
    build_chart,
    chart_colors,
    render_footer,
    show_chart,
    show_markers,
)


# Import project functions
try:
    from backend.forecasting import (
        prepare_daily_sales,
        create_forecasting_features,
    )
except Exception:
    prepare_daily_sales = None
    create_forecasting_features = None

try:
    from models.model_training import train_and_evaluate_models
except Exception:
    train_and_evaluate_models = None


# =====================================================
# COLOURS
# =====================================================

def get_theme():
    if st.session_state.get("dashboard_dark_mode", False):
        return {
            "bg": "#070510",
            "frame": "#0F0A1F",
            "card": "#150E2B",
            "soft": "#1E153B",
            "text": "#F7F4FF",
            "muted": "#C4B9E3",
            "border": "#32235C",
            "purple": "#A78BFA",
            "pink": "#FF69A8",
            "teal": "#2DD4BF",
            "grid": "#2A1D4F",
        }

    return {
        "bg": "#F2EFFA",
        "frame": "#F8F6FD",
        "card": "#FFFFFF",
        "soft": "#EFEAFB",
        "text": "#18122B",
        "muted": "#5E5675",
        "border": "#D8CEF0",
        "purple": "#6A38D0",
        "pink": "#E63E8A",
        "teal": "#12A898",
        "grid": "#ECE6F7",
    }


def safe(value):
    return html.escape(str(value))


def navigate(page):
    st.session_state["page"] = page
    st.rerun()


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
            <linearGradient id="dvSfFooterLogo" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#4F46E5"/>
                <stop offset="52%" stop-color="#8B5CF6"/>
                <stop offset="100%" stop-color="#EC4899"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvSfFooterLogo)"/>
        <rect x="11" y="26" width="5" height="11" rx="2.2" fill="#FFFFFF"/>
        <rect x="20.5" y="21" width="5" height="16" rx="2.2" fill="#2DD4BF"/>
        <rect x="30" y="16" width="5" height="21" rx="2.2" fill="#FBBF24"/>
        <path d="M12.5 22L22.5 16.5L34.5 10.5" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        <polyline points="29.5,10 35,10.2 33.2,15.5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """
    return _svg_img(svg, size, size)


# =====================================================
# PAGE DESIGN
# =====================================================

def apply_design():
    t = get_theme()
    st.html(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

    .stApp {{
        background: {t["bg"]};
        color: {t["text"]};
        font-family: 'Manrope', sans-serif;
    }}

    [data-testid="stMainBlockContainer"] {{
        max-width: 1240px;
        margin: 28px auto 46px;
        padding: 36px;
        background: {t["frame"]};
        border: 1.5px solid {t["border"]};
        border-top: 4px solid {t["purple"]};
        border-radius: 24px;
        box-shadow: 0 18px 45px rgba(30, 18, 59, 0.10);
    }}

    .sf-brand {{
        display: inline-flex;
        align-items: center;
        gap: 10px;
        background: {t["soft"]};
        border: 1px solid {t["border"]};
        border-radius: 13px;
        padding: 8px 15px;
        font-weight: 800;
        color: {t["text"]};
    }}

    .sf-hero {{
        background: linear-gradient(125deg, #1E123B, #441E7E, #6A38D0);
        border: 1px solid {t["purple"]};
        border-radius: 20px;
        padding: 34px;
        margin: 20px 0 28px;
        color: white;
    }}

    .sf-hero small {{
        color: #F7B2CE;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.8px;
    }}

    .sf-hero h1 {{
        color: white !important;
        font-size: 32px !important;
        font-weight: 800 !important;
        margin: 12px 0 !important;
    }}

    .sf-hero p {{
        color: #EDE7FA !important;
        font-size: 14px !important;
        line-height: 1.8;
    }}

    .sf-heading {{
        color: {t["text"]};
        font-size: 20px;
        font-weight: 800;
        margin: 30px 0 5px;
        padding-left: 12px;
        border-left: 4px solid {t["purple"]};
    }}

    .sf-subheading {{
        color: {t["muted"]};
        font-size: 13px;
        margin: 8px 0 18px 16px;
    }}

    .sf-card {{
        background: {t["card"]};
        border: 1px solid {t["border"]};
        border-top: 4px solid {t["purple"]};
        border-radius: 16px;
        padding: 20px;
        min-height: 130px;
        box-shadow: 0 6px 18px rgba(30, 18, 59, 0.06);
    }}

    .sf-card.pink {{
        border-top-color: {t["pink"]};
    }}

    .sf-card.teal {{
        border-top-color: {t["teal"]};
    }}

    .sf-card-label {{
        color: {t["muted"]};
        font-size: 11px;
        font-weight: 800;
        text-transform: uppercase;
    }}

    .sf-card-value {{
        color: {t["purple"]};
        font-size: 25px;
        font-weight: 800;
        margin-top: 12px;
    }}

    .sf-card.pink .sf-card-value {{
        color: {t["pink"]};
    }}

    .sf-card.teal .sf-card-value {{
        color: {t["teal"]};
    }}

    .sf-card-note {{
        color: {t["muted"]};
        font-size: 11px;
        margin-top: 7px;
    }}

    .sf-note {{
        background: {t["card"]};
        border: 1px solid {t["border"]};
        border-left: 4px solid {t["purple"]};
        border-radius: 14px;
        padding: 17px 20px;
        margin: 18px 0;
        color: {t["text"]};
        font-size: 13px;
        line-height: 1.8;
    }}

    .sf-note strong {{
        color: {t["purple"]};
        font-size: 11px;
        letter-spacing: 0.6px;
    }}

    .stApp [data-testid="stButton"] button,
    .stApp [data-testid="stDownloadButton"] button {{
        background: {t["soft"]};
        color: {t["text"]};
        border: 1px solid {t["border"]};
        border-radius: 11px;
        min-height: 42px;
        font-weight: 700;
    }}

    .stApp [data-testid="stButton"] button:hover,
    .stApp [data-testid="stDownloadButton"] button:hover {{
        border-color: {t["purple"]};
        color: {t["purple"]};
    }}

    [data-testid="stPlotlyChart"],
    [data-testid="stDataFrame"] {{
        background: {t["card"]};
        border: 1px solid {t["border"]};
        border-radius: 15px;
        padding: 10px;
    }}

    </style>
    """)


# =====================================================
# PAGE PARTS
# =====================================================

def heading(title, subtitle):
    st.html(f"""
    <div class="sf-heading">{safe(title)}</div>
    <div class="sf-subheading">{safe(subtitle)}</div>
    """)


def note_box(title, message):
    st.html(f"""
    <div class="sf-note">
        <strong>✦ {safe(title)}</strong><br>
        {safe(message).replace(chr(10), "<br>")}
    </div>
    """)


def summary_card(title, value, description, color=""):
    st.html(f"""
    <div class="sf-card {color}">
        <div class="sf-card-label">{safe(title)}</div>
        <div class="sf-card-value">{safe(value)}</div>
        <div class="sf-card-note">{safe(description)}</div>
    </div>
    """)


def bottom_navigation():
    st.markdown("---")

    back, next_page = st.columns(2)

    with back:
        if st.button("← Back to Sales Analytics", width="stretch"):
            navigate("Sales Analytics")

    with next_page:
        if st.button("Continue to Customer Segmentation →", width="stretch"):
            navigate("Customer Segmentation")


def show_explainer():
    note_box(
        "HOW SALES FORECASTING HELPS YOU",
        "This page gives you a helpful estimate of how much you might sell "
        "in the coming days. It looks at your past sales and busy/quiet "
        "days so you can plan stock, budgets, and sales targets with more confidence."
    )


# =====================================================
# PREPARE SALES DATA
# =====================================================

def find_column(df, possible_names):
    columns = {
        str(col).strip().lower().replace(" ", "").replace("_", ""): col
        for col in df.columns
    }

    for name in possible_names:
        key = name.lower().replace(" ", "").replace("_", "")

        if key in columns:
            return columns[key]

    return None


def fallback_daily_sales(df):
    date_col = find_column(
        df,
        ["InvoiceDate", "Date", "OrderDate", "TransactionDate"],
    )

    revenue_col = find_column(
        df,
        ["Revenue", "Sales", "Total", "Amount"],
    )

    quantity_col = find_column(df, ["Quantity", "Qty", "Units"])

    price_col = find_column(
        df,
        ["UnitPrice", "Price", "Unit Price", "SellingPrice"],
    )

    if date_col is None:
        raise ValueError("No date column found in your file.")

    dates = pd.to_datetime(
        df[date_col],
        errors="coerce",
        dayfirst=True,
    )

    if revenue_col is not None:
        sales = pd.to_numeric(df[revenue_col], errors="coerce")

    elif quantity_col is not None and price_col is not None:
        sales = (
            pd.to_numeric(df[quantity_col], errors="coerce")
            * pd.to_numeric(df[price_col], errors="coerce")
        )

    else:
        raise ValueError("Sales or Quantity and Price columns are required.")

    data = pd.DataFrame({
        "Date": dates,
        "Sales": sales,
    }).dropna()

    data = data[data["Sales"] > 0]

    if data.empty:
        return pd.Series(dtype=float)

    daily = (
        data.groupby(data["Date"].dt.normalize())["Sales"]
        .sum()
        .sort_index()
    )

    all_dates = pd.date_range(
        daily.index.min(),
        daily.index.max(),
        freq="D",
    )

    return daily.reindex(all_dates, fill_value=0.0)


# =====================================================
# PREPARE DAILY PATTERNS FOR FORECASTING
# =====================================================

def fallback_features(daily_sales):
    rows = []
    targets = []

    for i in range(14, len(daily_sales)):
        date = daily_sales.index[i]
        history = daily_sales.iloc[:i]

        rows.append({
            "day_of_week": date.dayofweek,
            "day_of_month": date.day,
            "month": date.month,
            "quarter": date.quarter,
            "day_of_year": date.dayofyear,
            "is_weekend": int(date.dayofweek >= 5),
            "lag_1": history.iloc[-1],
            "lag_7": history.iloc[-7],
            "lag_14": history.iloc[-14],
            "rolling_mean_7": history.tail(7).mean(),
            "rolling_mean_14": history.tail(14).mean(),
        })

        targets.append(daily_sales.iloc[i])

    return pd.DataFrame(rows), pd.Series(targets)


class MeanFallbackModel:
    def __init__(self, average):
        self.average = average

    def predict(self, data):
        if "rolling_mean_7" in data.columns:
            value = float(data["rolling_mean_7"].iloc[0])
            return np.array([max(value, 0)])

        return np.array([self.average])


def fallback_train(X, y):
    try:
        from sklearn.ensemble import RandomForestRegressor

        if len(X) >= 5:
            model = RandomForestRegressor(
                n_estimators=80,
                random_state=42,
            )
            model.fit(X, y)

            return {"best_model": model}

    except Exception:
        pass

    return {
        "best_model": MeanFallbackModel(
            float(y.mean()) if len(y) else 0
        )
    }


# =====================================================
# CHARTS AND CACHED RESULTS
# =====================================================

def _chart(t, kind, data, height, **options):
    colors = chart_colors(
        t["card"], t["text"], t["muted"], t["grid"], t["purple"]
    )
    show_chart(build_chart(kind, data, colors, height=height, **options))


@st.cache_data(scope="session", max_entries=2, show_spinner=False)
def _cached_daily_sales(key, _df):
    if callable(prepare_daily_sales):
        return prepare_daily_sales(_df)

    return fallback_daily_sales(_df)


@st.cache_data(scope="session", max_entries=2, show_spinner=False)
def _cached_training(key, _daily_sales):
    """Train once per dataset and keep only what the page displays."""

    if callable(create_forecasting_features):
        X, y = create_forecasting_features(_daily_sales)
    else:
        X, y = fallback_features(_daily_sales)

    if callable(train_and_evaluate_models):
        result = train_and_evaluate_models(X, y)
    else:
        result = fallback_train(X, y)

    kept = {
        name: result[name]
        for name in (
            "best_model", "best_model_name", "comparison", "validation",
        )
        if name in result
    }

    return kept, X.columns.tolist()


@st.cache_data(scope="session", max_entries=6, show_spinner=False)
def _cached_forecast(key, days, _model, _daily_sales, _columns):
    # Days are predicted one row at a time, where starting parallel workers
    # for every row costs far more than the prediction itself.
    if hasattr(_model, "n_jobs"):
        _model.n_jobs = 1

    return create_forecast(_model, _daily_sales, days, _columns)


# =====================================================
# PAST ACCURACY CHECK (PLAIN LANGUAGE)
# =====================================================

def show_model_comparison(result):
    t = get_theme()

    heading(
        "How Close Were Our Past Estimates?",
        "We tested our forecasting methods on your past sales to see which one came closest to real results.",
    )

    comparison = result.get("comparison")

    if isinstance(comparison, pd.DataFrame) and not comparison.empty:
        display = comparison.rename_axis("Forecasting Method").reset_index()

        # Friendly column names for non-technical users
        rename_map = {
            "MAE": "Average Miss (Per Day)",
            "RMSE": "Bigger Misses Penalty",
            "R2": "Pattern Match Score",
        }
        display = display.rename(columns=rename_map)

        method_labels = {
            "Random Forest": "Weekly & Seasonal Pattern Method",
            "Gradient Boosting": "Step-by-Step Trend Method",
            "Weekly Baseline": "Same Day Last Week",
        }
        display["Forecasting Method"] = display["Forecasting Method"].replace(method_labels)

        col_cfg = {}
        if "Average Miss (Per Day)" in display.columns:
            col_cfg["Average Miss (Per Day)"] = st.column_config.NumberColumn(
                "Average Miss (Per Day)",
                format=MONEY,
                help="How far the estimate was from real sales on a typical day. Smaller is better.",
            )
        if "Bigger Misses Penalty" in display.columns:
            col_cfg["Bigger Misses Penalty"] = st.column_config.NumberColumn(
                "Bigger Misses Penalty",
                format=MONEY,
                help="Highlights larger jumps or drops in sales. Smaller is better.",
            )
        if "Pattern Match Score" in display.columns:
            col_cfg["Pattern Match Score"] = st.column_config.NumberColumn(
                "Pattern Match Score",
                format="%.2f",
                help="Shows how well the method followed ups and downs in your sales.",
            )

        st.dataframe(
            display,
            width="stretch",
            hide_index=True,
            column_config=col_cfg,
        )
    else:
        st.warning("Past accuracy comparison is not available for this dataset.")

    best_model = result.get("best_model_name", "Best method")
    friendly_best = {
        "Random Forest": "Weekly & Seasonal Pattern Method",
        "Gradient Boosting": "Step-by-Step Trend Method",
    }.get(best_model, best_model)

    note_box(
        "BEST METHOD CHOSEN FOR YOU",
        f"We picked the {friendly_best} because it had the smallest "
        "average difference from your real past sales."
    )

    validation = result.get("validation")

    if isinstance(validation, pd.DataFrame) and not validation.empty:
        required = {"Actual Sales", "Predicted Sales"}

        if required.issubset(validation.columns):
            chart_data = validation[
                ["Actual Sales", "Predicted Sales"]
            ].copy()

            chart_data["Day #"] = range(1, len(chart_data) + 1)

            chart_data = chart_data.rename(
                columns={
                    "Actual Sales": "Real Sales",
                    "Predicted Sales": "Estimated Sales",
                }
            )

            chart_data = chart_data.melt(
                id_vars="Day #",
                var_name="Line",
                value_name="Sales",
            )

            heading(
                "Real Sales vs. Estimated Sales",
                "See how closely our estimates tracked your actual sales during testing.",
            )

            _chart(
                t, "line", chart_data, 380,
                px_args={
                    "x": "Day #",
                    "y": "Sales",
                    "color": "Line",
                    "markers": len(validation) <= 60,
                    "color_discrete_map": {
                        "Real Sales": t["purple"],
                        "Estimated Sales": t["pink"],
                    },
                },
                trace={
                    "line_width": 2.5,
                    "hovertemplate": (
                        "Test day %{x}<br>Sales: %{y:,.2f}"
                        "<extra>%{fullData.name}</extra>"
                    ),
                },
                layout={"xaxis_title": "Test Days"},
            )

    note_box(
        "HOW TO READ THESE NUMBERS",
        "• Average Miss (Per Day): Shows how close the daily estimate was to real sales — lower means closer.\n"
        "• Bigger Misses Penalty: Flags sudden spikes or slow days — lower is better.\n"
        "• Pattern Match Score: Shows how well the estimate followed your sales rhythm."
    )


# =====================================================
# CREATE FUTURE SALES ESTIMATES
# =====================================================

def make_future_features(history, date):
    values = list(history)

    last_1 = values[-1]
    last_7 = values[-7] if len(values) >= 7 else last_1
    last_14 = values[-14] if len(values) >= 14 else last_7

    return {
        "day_of_week": date.dayofweek,
        "day_of_month": date.day,
        "month": date.month,
        "quarter": date.quarter,
        "day_of_year": date.dayofyear,
        "is_weekend": int(date.dayofweek >= 5),
        "lag_1": last_1,
        "lag_7": last_7,
        "lag_14": last_14,
        "rolling_mean_7": np.mean(values[-7:]),
        "rolling_mean_14": np.mean(values[-14:]),
    }


def create_forecast(model, daily_sales, days, columns):
    history = daily_sales.astype(float).tolist()
    last_date = daily_sales.index.max()

    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=days,
        freq="D",
    )

    predictions = []

    for date in future_dates:
        features = make_future_features(history, date)
        row = pd.DataFrame([features])

        if columns:
            row = row.reindex(columns=columns, fill_value=0)

        prediction = max(0, float(model.predict(row)[0]))

        predictions.append(prediction)
        history.append(prediction)

    return pd.DataFrame({
        "Date": future_dates,
        "Expected Sales": predictions,
    })


# =====================================================
# MAIN SALES FORECASTING PAGE
# =====================================================

def show_sales_forecasting_page():

    apply_design()
    apply_polish()
    t = get_theme()

    # Top navigation
    nav, brand = st.columns([2, 3])

    with nav:
        if st.button("← Back to Dashboard"):
            navigate("Dashboard")

    with brand:
        st.html(f"""
        <div style="display:flex;justify-content:flex-end;">
            <div class="sf-brand">
                {_datavision_logo(24)}
                DataVision AI
            </div>
        </div>
        """)

    # 1. Page introduction
    st.html("""
    <div class="sf-hero">
        <small>DATAVISION AI / BUSINESS PLANNING</small>
        <h1>Sales Forecasting</h1>
        <p>
            See how much your business might sell in the coming days.
            Use these estimates to plan your stock, sales and business goals.
        </p>
        <div style="
            display:inline-block;
            background:rgba(255,255,255,0.13);
            border:1px solid rgba(255,255,255,0.25);
            border-radius:30px;
            padding:8px 15px;
            font-size:11px;
            font-weight:800;
        ">
            ✦ SALES FORECASTING WORKSPACE
        </div>
    </div>
    """)

    show_explainer()

    # Get cleaned sales data
    source_df = st.session_state.get("cleaned_sales_dataset")

    if source_df is None:
        st.warning("Your cleaned sales data is not available.")

        if st.button("Go to Data Cleaning"):
            navigate("Data Cleaning")

        bottom_navigation()
        render_footer()
        return

    if not isinstance(source_df, pd.DataFrame) or source_df.empty:
        st.warning("Your sales file is empty.")
        bottom_navigation()
        render_footer()
        return

    # Prepare daily sales
    try:
        data_key = dataset_key(source_df)
        daily_sales = _cached_daily_sales(data_key, source_df)

        if daily_sales is None or daily_sales.empty:
            st.warning("Not enough sales information for forecasting.")
            bottom_navigation()
            render_footer()
            return

    except Exception as error:
        st.error(f"Could not prepare sales data: {error}")
        bottom_navigation()
        render_footer()
        return

    note_box(
        "YOUR DATA IS READY",
        f"We found {len(daily_sales):,} days of sales, from "
        f"{daily_sales.index.min():%d %b %Y} to "
        f"{daily_sales.index.max():%d %b %Y}."
    )

    # 2. Choose time period
    heading(
        "Choose Your Time Period",
        "Choose how many future days you want to see.",
    )

    days = st.selectbox(
        "Forecast period",
        [7, 30, 90],
        index=1,
        format_func=lambda value: f"Next {value} days",
        key="sf_forecast_days",
    )

    # Prepare information and create estimates
    try:
        with st.spinner("Preparing your sales estimates..."):

            result, columns = _cached_training(data_key, daily_sales)

            forecast = _cached_forecast(
                data_key,
                days,
                result["best_model"],
                daily_sales,
                columns,
            )

    except Exception as error:
        st.error(f"Could not create sales estimates: {error}")
        bottom_navigation()
        render_footer()
        return

    if forecast.empty:
        st.warning("No sales estimates could be created.")
        bottom_navigation()
        render_footer()
        return

    # 3. Sales summary
    total_sales = forecast["Expected Sales"].sum()
    daily_average = forecast["Expected Sales"].mean()
    recent_average = daily_sales.tail(30).mean()

    if recent_average > 0:
        change = (
            (daily_average - recent_average) / recent_average
        ) * 100
    else:
        change = 0

    heading(
        "Your Sales Summary",
        "See your expected sales in these three boxes.",
    )

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        summary_card(
            "Expected Total Sales",
            f"{total_sales:,.2f}",
            f"Expected sales over the next {days} days",
        )

    with col2:
        summary_card(
            "Average Daily Sales",
            f"{daily_average:,.2f}",
            "Expected sales per day",
            "pink",
        )

    with col3:
        summary_card(
            "Recent Daily Sales",
            f"{recent_average:,.2f}",
            "Average sales over the last 30 days",
            "teal",
        )

    # 4 and 5. Past accuracy check & real vs estimated comparison
    if "comparison" in result:
        show_model_comparison(result)
    else:
        note_box(
            "HOW WE MADE THIS ESTIMATE",
            "We calculated your estimates using your recent sales average "
            "and daily sales rhythm."
        )

    # Business advice
    if change > 0:
        message = (
            f"Expected daily sales are about {change:.1f}% higher "
            "than your recent average. You may need more stock."
        )

    elif change < 0:
        message = (
            f"Expected daily sales are about {abs(change):.1f}% lower "
            "than your recent average. Review your stock and sales plans."
        )

    else:
        message = (
            "Expected daily sales are close to your recent average."
        )

    note_box("WHAT THIS MEANS FOR YOUR BUSINESS", message)

    note_box(
        "HOW TO USE THESE RESULTS",
        "Use expected total sales to set sales goals. "
        "Use average daily sales to plan your daily work. "
        "Remember that discounts, holidays and customer demand "
        "can change your actual sales."
    )

    # 6. Future sales graph
    heading(
        "Your Upcoming Sales",
        "See how much you may sell each day.",
    )

    _chart(
        t, "line", forecast, 400,
        px_args={
            "x": "Date",
            "y": "Expected Sales",
            "markers": show_markers(forecast),
        },
        trace={
            "line": {"color": t["purple"], "width": 3},
            "marker": {"color": t["pink"], "size": 6},
            "hovertemplate": (
                "%{x|%d %b %Y}<br>"
                "Expected Sales: %{y:,.2f}<extra></extra>"
            ),
        },
    )

    # 7. Daily sales table
    heading(
        "Daily Sales Estimates",
        "See the expected sales for every day.",
    )

    display_data = forecast.assign(
        Date=forecast["Date"].dt.strftime("%d %b %Y")
    )

    st.dataframe(
        display_data,
        width="stretch",
        hide_index=True,
        column_config={
            "Date": "Date",
            "Expected Sales": st.column_config.NumberColumn(
                "Expected Sales",
                format=MONEY,
            ),
        },
    )

    # 8. Download sales estimates
    st.download_button(
        "⬇ Download Sales Estimates",
        data=to_csv_bytes(("forecast", data_key, days), forecast),
        file_name="DataVision_AI_Sales_Forecast.csv",
        mime="text/csv",
        width="stretch",
    )

    # Important note
    note_box(
        "IMPORTANT TO REMEMBER",
        "These numbers are estimates based on your old sales. "
        "They are not guaranteed results. Actual sales can change "
        "because of customer demand, prices, discounts and competition."
    )

    bottom_navigation()
    render_footer()