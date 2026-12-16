import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


# ---------------------------------------------------------
# Find columns even when names are slightly different
# ---------------------------------------------------------

def _find_column(df, names):
    columns = {
        str(col).strip().lower().replace(" ", "").replace("_", ""): col
        for col in df.columns
    }

    for name in names:
        key = name.strip().lower().replace(" ", "").replace("_", "")
        if key in columns:
            return columns[key]

    return None


# ---------------------------------------------------------
# Prepare customer purchase data
# ---------------------------------------------------------

def prepare_customer_data(df):
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        return None, "No sales data was found."

    customer_col = _find_column(
        df, ["CustomerID", "Customer ID", "customer_id", "client_id"]
    )
    order_col = _find_column(
        df, ["InvoiceNo", "Invoice No", "OrderID", "Order ID", "order_id"]
    )
    date_col = _find_column(
        df, ["InvoiceDate", "Invoice Date", "OrderDate", "Order Date", "date"]
    )
    quantity_col = _find_column(
        df, ["Quantity", "Qty", "Items"]
    )
    price_col = _find_column(
        df, ["UnitPrice", "Unit Price", "Price", "Selling Price"]
    )
    revenue_col = _find_column(
        df, ["Revenue", "Sales", "Total Sales", "Amount", "Total Amount"]
    )

    if customer_col is None:
        return None, "Your dataset needs a Customer ID column."

    if revenue_col is None and (quantity_col is None or price_col is None):
        return None, (
            "Your dataset needs a Sales column, or both Quantity and Price columns."
        )

    data = df.copy()
    data = data.dropna(subset=[customer_col])

    if data.empty:
        return None, "No customer records were found."

    # Remove cancelled invoices when an invoice number is available.
    if order_col is not None:
        data = data[
            ~data[order_col].astype(str).str.upper().str.startswith("C")
        ]

    # Convert sales values to numbers.
    if revenue_col is not None:
        data["_sales"] = pd.to_numeric(
            data[revenue_col], errors="coerce"
        )
    else:
        quantity = pd.to_numeric(data[quantity_col], errors="coerce")
        price = pd.to_numeric(data[price_col], errors="coerce")
        data["_sales"] = quantity * price

    if quantity_col is not None:
        data["_quantity"] = pd.to_numeric(
            data[quantity_col], errors="coerce"
        )
    else:
        data["_quantity"] = 1

    # Remove invalid and return rows from purchase behaviour.
    data = data[
        (data["_quantity"] > 0)
        & (data["_sales"] > 0)
    ].copy()

    if data.empty:
        return None, "No valid customer purchases were found."

    # Use invoice/order number to count purchases.
    if order_col is not None:
        data["_order"] = data[order_col].astype(str)
    else:
        # Without an order ID, each row is treated as a separate purchase.
        data["_order"] = data.index.astype(str)

    # Parse purchase dates if available.
    has_dates = False

    if date_col is not None:
        data["_date"] = pd.to_datetime(
            data[date_col], errors="coerce", dayfirst=True
        )
        has_dates = data["_date"].notna().any()

    # Build customer-level purchase summary.
    customers = data.groupby(customer_col).agg(
        total_spent=("_sales", "sum"),
        total_orders=("_order", "nunique"),
        total_items=("_quantity", "sum"),
    ).reset_index()

    customers = customers.rename(columns={customer_col: "Customer"})

    customers["average_order_value"] = (
        customers["total_spent"]
        / customers["total_orders"].replace(0, 1)
    )

    if has_dates:
        latest_date = data["_date"].max()

        last_purchase = (
            data.groupby(customer_col)["_date"]
            .max()
            .reset_index()
            .rename(columns={
                customer_col: "Customer",
                "_date": "last_purchase_date",
            })
        )

        customers = customers.merge(
            last_purchase, on="Customer", how="left"
        )

        customers["recency"] = (
            latest_date - customers["last_purchase_date"]
        ).dt.days

        customers["recency"] = customers["recency"].fillna(0)
        customers = customers.drop(columns=["last_purchase_date"])

    else:
        customers["recency"] = 0

    customers["recency"] = customers["recency"].clip(lower=0)

    customers = customers.replace([np.inf, -np.inf], 0)
    customers = customers.fillna(0)

    customers.attrs["has_dates"] = has_dates
    customers.attrs["date_column"] = date_col

    return customers, None


# ---------------------------------------------------------
# Create RFM scores
# ---------------------------------------------------------

def add_rfm_scores(customers):
    result = customers.copy()

    # Recency: fewer days since purchase is better.
    result["R_Score"] = (
        pd.qcut(
            result["recency"].rank(method="first"),
            q=min(5, len(result)),
            labels=False,
            duplicates="drop",
        )
        .astype(int)
    )

    result["R_Score"] = result["R_Score"].max() - result["R_Score"] + 1

    # Frequency and Monetary: higher is better.
    for column, score_column in [
        ("total_orders", "F_Score"),
        ("total_spent", "M_Score"),
    ]:
        result[score_column] = (
            pd.qcut(
                result[column].rank(method="first"),
                q=min(5, len(result)),
                labels=False,
                duplicates="drop",
            ).astype(int) + 1
        )

    result["RFM_Score"] = (
        result["R_Score"].astype(str)
        + result["F_Score"].astype(str)
        + result["M_Score"].astype(str)
    )

    result["RFM_Total"] = (
        result["R_Score"]
        + result["F_Score"]
        + result["M_Score"]
    )

    return result


# ---------------------------------------------------------
# K-Means customer grouping
# ---------------------------------------------------------

def cluster_customers(customers, number_of_groups=4):
    if customers is None or len(customers) < 2:
        return None, "At least two customers are needed."

    result = add_rfm_scores(customers)

    features = [
        "recency",
        "total_orders",
        "total_spent",
        "total_items",
    ]

    features = [
        col for col in features
        if result[col].nunique() > 1
    ]

    if len(features) < 2:
        return None, "There is not enough different customer activity."

    values = result[features].copy()

    # Reduce the effect of unusually large values.
    for column in features:
        values[column] = np.log1p(values[column].clip(lower=0))

    distinct_count = len(values.drop_duplicates())

    group_count = min(
        int(number_of_groups),
        len(result),
        distinct_count,
    )

    if group_count < 2:
        return None, "There is not enough data to create customer groups."

    scaler = StandardScaler()
    scaled_values = scaler.fit_transform(values)

    model = KMeans(
        n_clusters=group_count,
        random_state=42,
        n_init=10,
    )

    result["Cluster"] = model.fit_predict(scaled_values)

    # Understand each cluster before giving it a name.
    stats = result.groupby("Cluster").agg(
        spending=("total_spent", "mean"),
        frequency=("total_orders", "mean"),
        recency=("recency", "mean"),
        rfm=("RFM_Total", "mean"),
    )

    # Highest overall customer value.
    value_score = (
        stats["spending"].rank(pct=True) * 0.5
        + stats["frequency"].rank(pct=True) * 0.3
        + stats["rfm"].rank(pct=True) * 0.2
    )

    high_value_cluster = value_score.idxmax()

    labels = {
        high_value_cluster: "High-Value Customers"
    }

    remaining = [
        cluster for cluster in stats.index
        if cluster != high_value_cluster
    ]

    # Customers who have not purchased for the longest time.
    if remaining and result["recency"].nunique() > 1:
        at_risk_cluster = stats.loc[remaining, "recency"].idxmax()
        labels[at_risk_cluster] = "At-Risk Customers"
        remaining.remove(at_risk_cluster)

    # Customers who purchase most frequently.
    if remaining:
        frequent_cluster = stats.loc[remaining, "frequency"].idxmax()
        labels[frequent_cluster] = "Frequent Customers"
        remaining.remove(frequent_cluster)

    # Give any remaining clusters a simple name.
    for index, cluster in enumerate(remaining):
        if index == 0:
            labels[cluster] = "Occasional Customers"
        else:
            labels[cluster] = f"Customer Group {index + 1}"

    result["Customer Group"] = result["Cluster"].map(labels)

    return result, None