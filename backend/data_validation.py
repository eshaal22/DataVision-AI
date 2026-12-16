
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

REVENUE_COLUMNS = [
    "Revenue",
    "revenue",
    "Sales",
    "sales",
    "TotalSales",
    "TotalAmount",
    "Amount",
]


def _find_column(df, candidates):
    """Find a column without depending on letter case or spaces."""

    lookup = {
        str(column).strip().lower().replace("_", "").replace(" ", ""): column
        for column in df.columns
    }

    for candidate in candidates:
        key = candidate.strip().lower().replace("_", "").replace(" ", "")

        if key in lookup:
            return lookup[key]

    return None


def validate_dataset(data):
    """
    Validate a retail sales dataset.

    Returns a dictionary containing:
    - valid: whether the dataset can be processed
    - errors: critical validation errors
    - warnings: non-critical data quality issues
    - statistics: basic dataset statistics
    - columns: detected column names
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    errors = []
    warnings = []

    if data.empty:
        return {
            "valid": False,
            "errors": ["Dataset is empty."],
            "warnings": [],
            "statistics": {},
            "columns": {},
        }

    df = data.copy()

    # Check duplicate column names
    if df.columns.duplicated().any():
        errors.append("Dataset contains duplicate column names.")

    # Detect required columns
    date_column = _find_column(df, DATE_COLUMNS)
    quantity_column = _find_column(df, QUANTITY_COLUMNS)
    price_column = _find_column(df, PRICE_COLUMNS)
    revenue_column = _find_column(df, REVENUE_COLUMNS)

    if date_column is None:
        errors.append("A valid date column is required.")

    if revenue_column is None:
        if quantity_column is None:
            errors.append("A quantity or revenue column is required.")

        if price_column is None:
            errors.append("A unit price or revenue column is required.")

    # Missing-value analysis
    missing_values = int(df.isna().sum().sum())

    if missing_values > 0:
        warnings.append(
            f"{missing_values:,} missing cell values were detected."
        )

    # Duplicate row analysis
    duplicate_rows = int(df.duplicated().sum())

    if duplicate_rows > 0:
        warnings.append(
            f"{duplicate_rows:,} duplicate rows were detected."
        )

    # Date validation
    valid_dates = 0

    if date_column is not None:
        parsed_dates = pd.to_datetime(
            df[date_column],
            errors="coerce",
        )

        valid_dates = int(parsed_dates.notna().sum())

        invalid_dates = int(parsed_dates.isna().sum())

        if invalid_dates > 0:
            warnings.append(
                f"{invalid_dates:,} records contain invalid dates."
            )

        if valid_dates == 0:
            errors.append("No valid dates were found.")

    # Numeric validation
    valid_sales = 0

    if revenue_column is not None:
        sales = pd.to_numeric(
            df[revenue_column],
            errors="coerce",
        )

    elif quantity_column is not None and price_column is not None:
        quantity = pd.to_numeric(
            df[quantity_column],
            errors="coerce",
        )

        price = pd.to_numeric(
            df[price_column],
            errors="coerce",
        )

        sales = quantity * price

    else:
        sales = None

    if sales is not None:
        valid_sales = int(
            (sales.notna() & (sales > 0)).sum()
        )

        invalid_sales = int(
            (sales.isna() | (sales <= 0)).sum()
        )

        if invalid_sales > 0:
            warnings.append(
                f"{invalid_sales:,} records have invalid or non-positive sales."
            )

        if valid_sales == 0:
            errors.append("No valid positive sales records were found.")

    statistics = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "valid_dates": valid_dates,
        "valid_sales_records": valid_sales,
    }

    columns = {
        "date": date_column,
        "quantity": quantity_column,
        "price": price_column,
        "revenue": revenue_column,
    }

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "statistics": statistics,
        "columns": columns,
    }
