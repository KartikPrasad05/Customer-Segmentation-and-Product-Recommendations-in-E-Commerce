
"""Build privacy-safe aggregate reports for the public dashboard."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "Shopper_Spectrum" / "outputs"
SOURCE_FILE = OUTPUT_DIR / "cleaned_data.csv"

REQUIRED_COLUMNS = {
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "Country",
    "Revenue",
}

ORDER_VALUE_BINS = [
    -np.inf, 0, 25, 50, 100, 250, 500, 1000, np.inf
]

ORDER_VALUE_LABELS = [
    "Zero or less",
    "£0-£25",
    "£25-£50",
    "£50-£100",
    "£100-£250",
    "£250-£500",
    "£500-£1,000",
    "Above £1,000",
]


def main() -> None:
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source dataset not found: {SOURCE_FILE}"
        )

    data = pd.read_csv(
        SOURCE_FILE,
        dtype={
            "InvoiceNo": "string",
            "StockCode": "string",
            "CustomerID": "string",
        },
    )

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        raise ValueError(
            f"cleaned_data.csv is missing columns: {sorted(missing)}"
        )

    data["InvoiceDate"] = pd.to_datetime(
        data["InvoiceDate"],
        errors="coerce",
    )

    for column in ["Quantity", "Revenue", "UnitPrice"]:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce",
        )

    data["InvoiceNo"] = data["InvoiceNo"].str.strip()
    data["StockCode"] = data["StockCode"].str.strip()
    data["Description"] = data["Description"].fillna(
        "Unknown Product"
    ).astype(str).str.strip()
    data["Country"] = data["Country"].fillna(
        "Unknown"
    ).astype(str).str.strip()

    data = data.dropna(
        subset=[
            "InvoiceNo",
            "StockCode",
            "InvoiceDate",
            "Quantity",
            "Revenue",
        ]
    )

    data = data[
        (data["InvoiceNo"] != "")
        & (data["StockCode"] != "")
    ].copy()

    if data.empty:
        raise ValueError("No valid transaction records found.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    monthly = (
        data.assign(
            Month=data["InvoiceDate"].dt.to_period("M")
        )
        .groupby("Month", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
        )
        .sort_values("Month")
    )

    monthly["Month"] = monthly["Month"].dt.strftime("%b %Y")
    monthly.to_csv(
        OUTPUT_DIR / "dashboard_monthly_sales.csv",
        index=False,
    )

    product_groups = (
        data.groupby(
            ["StockCode", "Description"],
            as_index=False,
        )
        .agg(
            QuantitySold=("Quantity", "sum"),
            Revenue=("Revenue", "sum"),
        )
    )

    top_revenue = set(
        product_groups.nlargest(10, "Revenue").index
    )
    top_quantity = set(
        product_groups.nlargest(10, "QuantitySold").index
    )

    top_products = (
        product_groups.loc[
            sorted(top_revenue | top_quantity)
        ]
        .rename(columns={"Description": "Product"})
        .sort_values("Revenue", ascending=False)
        .reset_index(drop=True)
    )

    top_products.to_csv(
        OUTPUT_DIR / "dashboard_top_products.csv",
        index=False,
    )

    country_sales = (
        data.groupby("Country", as_index=False)
        .agg(
            Transactions=("InvoiceNo", "nunique"),
            Revenue=("Revenue", "sum"),
        )
        .sort_values("Revenue", ascending=False)
        .head(15)
    )

    country_sales.to_csv(
        OUTPUT_DIR / "dashboard_country_sales.csv",
        index=False,
    )

    order_values = (
        data.groupby("InvoiceNo")["Revenue"]
        .sum()
        .rename("OrderValue")
        .reset_index()
    )

    order_values["OrderValueRange"] = pd.cut(
        order_values["OrderValue"],
        bins=ORDER_VALUE_BINS,
        labels=ORDER_VALUE_LABELS,
        include_lowest=True,
    )

    order_distribution = (
        order_values.groupby(
            "OrderValueRange",
            observed=False,
        )
        .size()
        .rename("OrderCount")
        .reset_index()
    )

    order_distribution["OrderValueRange"] = (
        order_distribution["OrderValueRange"].astype(str)
    )

    order_distribution.to_csv(
        OUTPUT_DIR / "dashboard_order_value_distribution.csv",
        index=False,
    )

    product_catalog = (
        data[["StockCode", "Description"]]
        .dropna()
        .groupby("StockCode")["Description"]
        .agg(lambda values: values.value_counts().index[0])
        .reset_index()
        .sort_values("StockCode")
    )

    product_catalog.to_csv(
        OUTPUT_DIR / "product_catalog.csv",
        index=False,
    )

    total_revenue = float(data["Revenue"].sum())
    total_orders = int(data["InvoiceNo"].nunique())

    customer_count = (
        int(data["CustomerID"].nunique())
        if "CustomerID" in data.columns
        else 0
    )

    summary = {
        "total_customers": customer_count,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_products": int(data["StockCode"].nunique()),
        "avg_order_value": (
            total_revenue / total_orders
            if total_orders else 0.0
        ),
    }

    with (
        OUTPUT_DIR / "dashboard_summary.json"
    ).open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("Public dashboard reports generated successfully.")

    for filename in [
        "dashboard_monthly_sales.csv",
        "dashboard_top_products.csv",
        "dashboard_country_sales.csv",
        "dashboard_order_value_distribution.csv",
        "product_catalog.csv",
        "dashboard_summary.json",
    ]:
        path = OUTPUT_DIR / filename
        print(f"{filename}: {path.stat().st_size:,} bytes")

    print("\nNo customer IDs or invoice IDs were exported.")


if __name__ == "__main__":
    main()
