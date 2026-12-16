
import pandas as pd


DATE_COLUMNS = [
    "InvoiceDate",
    "OrderDate",
    "order_date",
    "TransactionDate",
    "Date",
    "date",
    "Datetime",
    "timestamp",
]

REVENUE_COLUMNS = [
    "Revenue",
    "revenue",
    "Sales",
    "sales",
    "TotalSales",
    "TotalAmount",
    "total_amount",
    "Amount",
]

QUANTITY_COLUMNS = [
    "Quantity",
    "quantity",
    "Qty",
    "Units",
]

PRICE_COLUMNS = [
    "UnitPrice",
    "unit_price",
    "Unit Price",
    "Price",
    "price",
    "SellingPrice",
]

INVOICE_COLUMNS = [
    "InvoiceNo",
    "Invoice",
    "OrderID",
    "OrderNumber",
]


def _find_column(df, candidates):
    """Find a column regardless of case, spaces or underscores."""

    lookup = {
        str(col).strip().lower().replace("_", "").replace(" ", ""): col
        for col in df.columns
    }

    for candidate in candidates:
        key = candidate.strip().lower().replace("_", "").replace(" ", "")

        if key in lookup:
            return lookup[key]

    return None


def prepare_daily_sales(data: pd.DataFrame):
    """
    Convert retail transaction data into daily sales.

    Supports:
    - Date + Revenue/Sales
    - Date + Quantity + UnitPrice
    - Common retail dataset column variations

    Returns:
        A daily pandas Series with a DatetimeIndex.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Dataset is empty.")

    df = data.copy()

    date_column = _find_column(df, DATE_COLUMNS)
    revenue_column = _find_column(df, REVENUE_COLUMNS)
    quantity_column = _find_column(df, QUANTITY_COLUMNS)
    price_column = _find_column(df, PRICE_COLUMNS)
    invoice_column = _find_column(df, INVOICE_COLUMNS)

    if date_column is None:
        raise ValueError("A valid date column is required.")

    if revenue_column is None and (
        quantity_column is None or price_column is None
    ):
        raise ValueError(
            "Dataset needs a Revenue/Sales column or both Quantity and UnitPrice."
        )

    # Parse dates.
    # UCI Online Retail uses month-first dates.
    df[date_column] = pd.to_datetime(
        df[date_column],
        errors="coerce",
        format="mixed",
    )

    df = df.dropna(subset=[date_column]).copy()

    # Remove cancelled invoices.
    if invoice_column is not None:
        cancelled = (
            df[invoice_column]
            .astype("string")
            .str.strip()
            .str.upper()
            .str.startswith("C", na=False)
        )
        df = df.loc[~cancelled].copy()

    # Calculate sales.
    if revenue_column is not None:
        df["Sales"] = pd.to_numeric(
            df[revenue_column],
            errors="coerce",
        )

    else:
        quantity = pd.to_numeric(
            df[quantity_column],
            errors="coerce",
        )

        price = pd.to_numeric(
            df[price_column],
            errors="coerce",
        )

        df["Sales"] = quantity * price

    # Exclude invalid and non-positive sales.
    df = df.dropna(subset=["Sales"])
    df = df[df["Sales"] > 0].copy()

    if df.empty:
        raise ValueError("No valid positive sales records were found.")

    # Aggregate transaction sales into daily sales.
    df["_date"] = df[date_column].dt.normalize()

    daily_sales = (
        df.groupby("_date")["Sales"]
        .sum()
        .sort_index()
    )

    # Include days without transactions.
    all_days = pd.date_range(
        daily_sales.index.min(),
        daily_sales.index.max(),
        freq="D",
    )

    daily_sales = daily_sales.reindex(
        all_days,
        fill_value=0,
    )

    daily_sales.index.name = "Date"
    daily_sales.name = "Sales"

    if len(daily_sales) < 35:
        raise ValueError(
            f"Only {len(daily_sales)} calendar days are available. "
            "At least 35 days are required."
        )

    return daily_sales.astype(float)


def create_forecasting_features(daily_sales: pd.Series):
    """
    Generate calendar, lag and rolling features
    for time-series forecasting.
    """

    if not isinstance(daily_sales, pd.Series):
        raise TypeError("daily_sales must be a pandas Series.")

    if len(daily_sales) < 15:
        raise ValueError("At least 15 days of sales history are required.")

    if not isinstance(daily_sales.index, pd.DatetimeIndex):
        raise TypeError("Sales index must be a DatetimeIndex.")

    if daily_sales.isna().any():
        raise ValueError("Daily sales contain missing values.")

    df = pd.DataFrame({
        "Sales": daily_sales.astype(float)
    })

    # Calendar features.
    df["day_of_week"] = df.index.dayofweek
    df["day_of_month"] = df.index.day
    df["month"] = df.index.month
    df["quarter"] = df.index.quarter
    df["day_of_year"] = df.index.dayofyear
    df["is_weekend"] = (
        df.index.dayofweek >= 5
    ).astype(int)

    # Historical sales features.
    df["lag_1"] = df["Sales"].shift(1)
    df["lag_7"] = df["Sales"].shift(7)
    df["lag_14"] = df["Sales"].shift(14)

    df["rolling_mean_7"] = (
        df["Sales"].shift(1).rolling(window=7).mean()
    )

    df["rolling_mean_14"] = (
        df["Sales"].shift(1).rolling(window=14).mean()
    )

    df = df.dropna()

    X = df.drop(columns=["Sales"])
    y = df["Sales"]

    if X.empty:
        raise ValueError("Not enough data to generate forecasting features.")

    return X, y
