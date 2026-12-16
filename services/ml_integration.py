"""Data loading and trained ML model integration for Shopper Spectrum."""

from __future__ import annotations

import difflib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent / "Shopper_Spectrum"
DATA_DIR = BASE_DIR / "outputs"
MODEL_DIR = BASE_DIR / "models"

SEGMENT_ORDER = ["High-Value", "Regular", "Occasional", "At-Risk"]
RFM_FEATURES = ["Recency", "Frequency", "Monetary"]

SEGMENT_SUMMARIES = {
    "High-Value": "Recent, frequent customers with high spending.",
    "Regular": "Customers with relatively recent purchase activity.",
    "Occasional": "Customers who purchase periodically.",
    "At-Risk": "Customers with low recent engagement.",
}


def _load_model(filename: str):
    path = MODEL_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {path}")
    return joblib.load(path)


def _load_json(directory: Path, filename: str) -> dict:
    path = directory / filename
    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {path}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def _load_csv(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    return pd.read_csv(path)


def _normalize_text(value: str) -> str:
    return " ".join(str(value).strip().casefold().split())


def _normalize_segment_mapping(mapping: dict) -> dict[int, str]:
    normalized: dict[int, str] = {}
    for cluster, segment in mapping.items():
        if isinstance(segment, dict):
            segment = segment.get("Segment", segment.get("segment"))
        if segment is not None:
            try:
                normalized[int(cluster)] = str(segment)
            except (TypeError, ValueError):
                continue
    return normalized


@st.cache_resource(show_spinner=False)
def _load_segmentation_models():
    scaler = _load_model("rfm_scaler.pkl")
    kmeans = _load_model("kmeans_model.pkl")
    mapping = _normalize_segment_mapping(_load_json(MODEL_DIR, "segment_mapping.json"))
    config = _load_json(MODEL_DIR, "rfm_config.json")
    return scaler, kmeans, mapping, config


@st.cache_data(show_spinner=False)
def _load_product_catalog() -> pd.DataFrame:
    catalog = _load_csv("product_catalog.csv")
    catalog.columns = [str(col).strip() for col in catalog.columns]
    required = {"StockCode", "Description"}
    missing = required - set(catalog.columns)
    if missing:
        raise ValueError(f"product_catalog.csv missing columns: {sorted(missing)}")

    catalog = (
        catalog[["StockCode", "Description"]]
        .dropna()
        .assign(
            StockCode=lambda df: df["StockCode"].astype(str).str.strip(),
            Description=lambda df: df["Description"].astype(str).str.strip(),
        )
    )
    catalog = catalog[(catalog["StockCode"] != "") & (catalog["Description"] != "")]
    return catalog.drop_duplicates(subset="StockCode").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def get_dashboard_data() -> dict:
    """Load privacy-safe aggregate datasets and dashboard summary metrics."""
    summary = _load_json(DATA_DIR, "dashboard_summary.json")
    required_summary = {
        "total_customers",
        "total_orders",
        "total_revenue",
        "total_products",
        "avg_order_value",
    }
    missing_summary = required_summary - set(summary.keys())
    if missing_summary:
        raise ValueError(f"dashboard_summary.json missing keys: {sorted(missing_summary)}")

    monthly_sales = _load_csv("dashboard_monthly_sales.csv")
    monthly_sales.columns = [str(col).strip() for col in monthly_sales.columns]
    if not {"Month", "Revenue", "Orders"}.issubset(monthly_sales.columns):
        raise ValueError("dashboard_monthly_sales.csv must contain Month, Revenue, and Orders.")
    monthly_sales["Revenue"] = pd.to_numeric(monthly_sales["Revenue"], errors="coerce")
    monthly_sales["Orders"] = pd.to_numeric(monthly_sales["Orders"], errors="coerce")
    monthly_sales = monthly_sales.dropna(subset=["Month", "Revenue", "Orders"]).reset_index(drop=True)

    top_products = _load_csv("dashboard_top_products.csv")
    top_products.columns = [str(col).strip() for col in top_products.columns]
    if not {"StockCode", "Product", "QuantitySold", "Revenue"}.issubset(top_products.columns):
        raise ValueError(
            "dashboard_top_products.csv must contain StockCode, Product, QuantitySold, and Revenue."
        )
    top_products["StockCode"] = top_products["StockCode"].astype(str).str.strip()
    top_products["Product"] = top_products["Product"].astype(str).str.strip()
    top_products["QuantitySold"] = pd.to_numeric(top_products["QuantitySold"], errors="coerce")
    top_products["Revenue"] = pd.to_numeric(top_products["Revenue"], errors="coerce")
    top_products = top_products.dropna(subset=["Product", "QuantitySold", "Revenue"]).reset_index(drop=True)

    country_sales = _load_csv("dashboard_country_sales.csv")
    country_sales.columns = [str(col).strip() for col in country_sales.columns]
    if not {"Country", "Transactions", "Revenue"}.issubset(country_sales.columns):
        raise ValueError("dashboard_country_sales.csv must contain Country, Transactions, and Revenue.")
    country_sales["Country"] = country_sales["Country"].astype(str).str.strip()
    country_sales["Transactions"] = pd.to_numeric(country_sales["Transactions"], errors="coerce")
    country_sales["Revenue"] = pd.to_numeric(country_sales["Revenue"], errors="coerce")
    country_sales = country_sales.dropna(subset=["Country", "Transactions", "Revenue"]).reset_index(drop=True)

    order_dist = _load_csv("dashboard_order_value_distribution.csv")
    order_dist.columns = [str(col).strip() for col in order_dist.columns]
    if not {"OrderValueRange", "OrderCount"}.issubset(order_dist.columns):
        raise ValueError(
            "dashboard_order_value_distribution.csv must contain OrderValueRange and OrderCount."
        )
    order_dist["OrderValueRange"] = (
        order_dist["OrderValueRange"].astype(str).str.replace("$", "£", regex=False)
    )
    order_dist["OrderCount"] = pd.to_numeric(order_dist["OrderCount"], errors="coerce")
    order_dist = order_dist.dropna(subset=["OrderValueRange", "OrderCount"]).reset_index(drop=True)

    catalog = _load_product_catalog()

    return {
        "is_placeholder": False,
        "kpis": {
            "total_customers": int(summary["total_customers"]),
            "total_orders": int(summary["total_orders"]),
            "total_revenue": float(summary["total_revenue"]),
            "total_products": int(summary["total_products"]),
            "avg_order_value": float(summary["avg_order_value"]),
        },
        "monthly_sales": monthly_sales,
        "top_products": top_products,
        "country_sales": country_sales,
        "order_value_distribution": order_dist,
        "product_catalog": catalog,
        "available_products": sorted(catalog["Description"].unique().tolist()),
    }


def predict_customer_segment(
    recency: float,
    frequency: int,
    monetary: float,
) -> dict:
    """Predict customer segment using trained KMeans and scaler."""
    values = np.asarray([recency, frequency, monetary], dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("All RFM values must be finite numbers.")

    if recency < 0 or frequency < 1 or monetary < 0:
        raise ValueError(
            "Recency and monetary must be non-negative, "
            "and frequency must be at least 1."
        )

    scaler, kmeans, mapping, config = _load_segmentation_models()
    features = config.get("features", RFM_FEATURES)
    if set(features) != set(RFM_FEATURES):
        raise ValueError(f"Unexpected RFM features in configuration: {features}")

    input_data = pd.DataFrame([[recency, frequency, monetary]], columns=RFM_FEATURES)[features]
    transform = config.get("transform", config.get("transformation", "log1p"))

    if transform in ("log1p", "log"):
        if (input_data < 0).any().any():
            raise ValueError("RFM values cannot be negative.")
        input_data = np.log1p(input_data)
    elif transform not in ("none", None, False):
        raise ValueError(f"Unsupported RFM transformation: {transform}")

    scaled_data = scaler.transform(input_data)
    cluster = int(kmeans.predict(scaled_data)[0])
    segment = mapping.get(cluster)
    if segment is None:
        raise ValueError(f"Segment mapping not found for cluster {cluster}.")

    return {
        "cluster": cluster,
        "segment": segment,
        "summary": SEGMENT_SUMMARIES.get(segment, "Predicted customer segment."),
        "is_placeholder": False,
        "inputs": {
            "recency": int(recency),
            "frequency": int(frequency),
            "monetary": float(monetary),
        },
    }


@st.cache_data(show_spinner=False)
def _load_recommendation_pairs() -> pd.DataFrame:
    recs = _load_csv("product_recommendations.csv")
    recs.columns = [str(col).strip() for col in recs.columns]
    required = {"Product", "Similar_Product", "Similarity"}
    missing = required - set(recs.columns)
    if missing:
        raise ValueError(f"product_recommendations.csv missing columns: {sorted(missing)}")

    recs = recs[["Product", "Similar_Product", "Similarity"]].dropna().copy()
    recs["Product"] = recs["Product"].astype(str).str.strip()
    recs["Similar_Product"] = recs["Similar_Product"].astype(str).str.strip()
    recs["Similarity"] = pd.to_numeric(recs["Similarity"], errors="coerce")
    return recs.dropna(subset=["Similarity"]).reset_index(drop=True)


def get_product_recommendations(product_name: str) -> list[dict]:
    """Return up to five similar products from precomputed public recommendation pairs."""
    cleaned_name = str(product_name).strip()
    if not cleaned_name:
        raise ValueError("Please enter a product code or description.")

    catalog = _load_product_catalog()
    recs_df = _load_recommendation_pairs()
    available_rec_codes = set(recs_df["Product"].unique())

    catalog = catalog.assign(
        NormalizedDescription=lambda df: df["Description"].map(_normalize_text),
        NormalizedCode=lambda df: df["StockCode"].str.casefold(),
    )
    rec_catalog = catalog[catalog["StockCode"].isin(available_rec_codes)].copy()

    code_to_description = catalog.set_index("StockCode")["Description"].to_dict()
    description_to_codes = (
        rec_catalog.groupby("NormalizedDescription")["StockCode"].agg(list).to_dict()
    )
    code_lookup = rec_catalog.groupby("NormalizedCode")["StockCode"].agg(list).to_dict()

    normalized_query = _normalize_text(cleaned_name)
    selected_codes = code_lookup.get(normalized_query, [])

    if not selected_codes:
        selected_codes = description_to_codes.get(normalized_query, [])

    if not selected_codes:
        query_tokens = normalized_query.split()
        matching_descs = [
            desc
            for desc in description_to_codes
            if all(token in desc for token in query_tokens)
        ]
        if matching_descs:
            best_desc = min(matching_descs, key=len)
            selected_codes = description_to_codes[best_desc]

    if not selected_codes:
        close_matches = difflib.get_close_matches(
            normalized_query,
            list(description_to_codes.keys()),
            n=1,
            cutoff=0.55,
        )
        if close_matches:
            selected_codes = description_to_codes[close_matches[0]]

    if not selected_codes:
        return []

    matched = recs_df[
        recs_df["Product"].isin(selected_codes)
        & ~recs_df["Similar_Product"].isin(selected_codes)
    ].sort_values("Similarity", ascending=False)

    seen_codes: set[str] = set()
    results: list[dict] = []
    for _, row in matched.iterrows():
        sim_code = str(row["Similar_Product"])
        if sim_code in seen_codes:
            continue
        seen_codes.add(sim_code)
        results.append(
            {
                "product_code": sim_code,
                "product_name": code_to_description.get(sim_code, sim_code),
                "similarity_score": round(float(np.clip(row["Similarity"], 0.0, 1.0)), 4),
                "is_placeholder": False,
            }
        )
        if len(results) >= 5:
            break

    return results


@st.cache_data(show_spinner=False)
def get_model_evaluation_data() -> dict:
    """Load actual clustering and product similarity evaluation data."""
    evaluation = _load_csv("cluster_evaluation.csv")
    profiles = _load_csv("cluster_profiles.csv")
    similarity = _load_csv("product_similarity.csv")

    evaluation.columns = [str(column).strip() for column in evaluation.columns]
    column_lookup = {
        column.casefold().replace("_", "").replace(" ", ""): column
        for column in evaluation.columns
    }

    k_column = column_lookup.get("k")
    inertia_column = column_lookup.get("inertia")
    silhouette_column = column_lookup.get("silhouette") or column_lookup.get("silhouettescore")

    if not all([k_column, inertia_column, silhouette_column]):
        raise ValueError(
            "cluster_evaluation.csv must contain K, Inertia and Silhouette Score columns."
        )

    evaluation = evaluation.rename(
        columns={
            k_column: "k",
            inertia_column: "Inertia",
            silhouette_column: "SilhouetteScore",
        }
    )
    for col in ["k", "Inertia", "SilhouetteScore"]:
        evaluation[col] = pd.to_numeric(evaluation[col], errors="coerce")
    evaluation = evaluation.dropna(subset=["k", "Inertia", "SilhouetteScore"]).reset_index(drop=True)
    if evaluation.empty:
        raise ValueError("No valid clustering evaluation records found.")

    profiles = profiles.copy()
    profiles.columns = [str(column).strip() for column in profiles.columns]

    if "Segment" not in profiles.columns:
        if "Cluster" not in profiles.columns:
            raise ValueError("cluster_profiles.csv must contain a Segment or Cluster column.")
        mapping = _normalize_segment_mapping(_load_json(MODEL_DIR, "segment_mapping.json"))
        cluster_ids = pd.to_numeric(profiles["Cluster"], errors="coerce")
        if cluster_ids.isna().any():
            raise ValueError("cluster_profiles.csv contains invalid Cluster IDs.")
        profiles["Segment"] = cluster_ids.astype(int).map(mapping)
        if profiles["Segment"].isna().any():
            missing_clusters = sorted(
                cluster_ids[profiles["Segment"].isna()].astype(int).unique().tolist()
            )
            raise ValueError(f"Segment mapping not found for clusters: {missing_clusters}")

    profiles = profiles.rename(
        columns={
            "Recency": "Recency (Days)",
            "Frequency": "Frequency (Orders)",
            "Monetary": "Monetary (£)",
            "Monetary ($)": "Monetary (£)",
        }
    )
    required_profile_cols = ["Segment", "Recency (Days)", "Frequency (Orders)", "Monetary (£)"]
    missing_profile_cols = [col for col in required_profile_cols if col not in profiles.columns]
    if missing_profile_cols:
        raise ValueError(f"cluster_profiles.csv missing columns: {missing_profile_cols}")

    for col in ["Recency (Days)", "Frequency (Orders)", "Monetary (£)"]:
        profiles[col] = pd.to_numeric(profiles[col], errors="coerce")
    profiles = profiles.dropna(subset=required_profile_cols)
    if profiles.empty:
        raise ValueError("No valid cluster profile records found.")

    segment_rank = {seg: idx for idx, seg in enumerate(SEGMENT_ORDER)}
    profiles = (
        profiles.assign(_order=profiles["Segment"].map(lambda s: segment_rank.get(s, 99)))
        .sort_values("_order")
        .drop(columns="_order")
        .reset_index(drop=True)
    )

    similarity = similarity.copy()
    similarity.columns = [str(column).strip() for column in similarity.columns]
    if {"Product", "Similar_Product", "Similarity"}.issubset(similarity.columns):
        pairs = similarity[["Product", "Similar_Product", "Similarity"]].dropna().copy()
        pairs["Product"] = pairs["Product"].astype(str).str.strip()
        pairs["Similar_Product"] = pairs["Similar_Product"].astype(str).str.strip()
        pairs["Similarity"] = pd.to_numeric(pairs["Similarity"], errors="coerce")
        pairs = pairs.dropna(subset=["Similarity"])
        if pairs.empty:
            raise ValueError("product_similarity.csv contains no valid similarity pairs.")

        anchor = pairs.groupby("Product")["Similarity"].mean().sort_values(ascending=False).index[0]
        top_related = (
            pairs[pairs["Product"] == anchor]
            .sort_values("Similarity", ascending=False)["Similar_Product"]
            .head(5)
            .tolist()
        )
        selected_codes = [anchor] + [code for code in top_related if code != anchor]

        subset = pairs[
            pairs["Product"].isin(selected_codes) & pairs["Similar_Product"].isin(selected_codes)
        ]
        pivot = subset.pivot_table(
            index="Product",
            columns="Similar_Product",
            values="Similarity",
            aggfunc="max",
        ).reindex(index=selected_codes, columns=selected_codes, fill_value=0.0)

        matrix_vals = np.nan_to_num(pivot.to_numpy(dtype=float), nan=0.0)
        matrix_vals = np.maximum(matrix_vals, matrix_vals.T)
        np.fill_diagonal(matrix_vals, 1.0)
        similarity_matrix = matrix_vals

        catalog_map = _load_product_catalog().set_index("StockCode")["Description"].to_dict()
        similarity_labels = [
            (catalog_map.get(code, code)[:24] + "...")
            if len(catalog_map.get(code, code)) > 27
            else catalog_map.get(code, code)
            for code in selected_codes
        ]
    else:
        if similarity.shape[1] < 2:
            raise ValueError("product_similarity.csv does not contain a similarity matrix.")
        similarity_labels = similarity.iloc[:, 0].astype(str).tolist()
        similarity_matrix = np.nan_to_num(
            similarity.iloc[:, 1:].apply(pd.to_numeric, errors="coerce").to_numpy(),
            nan=0.0,
        )
        if similarity_matrix.shape[0] != similarity_matrix.shape[1]:
            raise ValueError("Product similarity data must be a square matrix.")

    rfm_config = _load_json(MODEL_DIR, "rfm_config.json")
    final_k = int(rfm_config.get("final_k", rfm_config.get("n_clusters", 4)))
    selected_score = evaluation.loc[evaluation["k"] == final_k, "SilhouetteScore"]
    if selected_score.empty:
        raise ValueError(f"Evaluation results do not contain final K={final_k}.")

    best_idx = evaluation["SilhouetteScore"].idxmax()
    best_silhouette_k = int(evaluation.loc[best_idx, "k"])
    best_silhouette_score = float(evaluation.loc[best_idx, "SilhouetteScore"])

    return {
        "is_placeholder": False,
        "optimal_k": final_k,
        "silhouette_score": float(selected_score.iloc[0]),
        "best_silhouette_k": best_silhouette_k,
        "best_silhouette_score": best_silhouette_score,
        "elbow": evaluation[["k", "Inertia"]].copy(),
        "silhouette": evaluation[["k", "SilhouetteScore"]].copy(),
        "cluster_profiles": profiles,
        "similarity_labels": similarity_labels,
        "similarity_matrix": similarity_matrix,
    }
