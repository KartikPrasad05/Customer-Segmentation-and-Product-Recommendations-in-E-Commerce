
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

SEGMENT_ORDER = ["High-Value", "Occasional", "Regular", "At-Risk"]

RFM_FEATURES = ["Recency", "Frequency", "Monetary"]

SEGMENT_SUMMARIES = {
    "High-Value": "Recent, frequent customers with high spending.",
    "Occasional": "Customers who purchase periodically.",
    "Regular": "Customers with relatively recent purchase activity.",
    "At-Risk": "Customers with low recent engagement.",
}


def _load_model(filename: str):
    path = MODEL_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {path}")

    return joblib.load(path)


def _load_json(filename: str) -> dict:
    path = MODEL_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def _load_csv(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    return pd.read_csv(path)


def _normalize_segment_mapping(mapping: dict) -> dict:
    normalized = {}

    for cluster, segment in mapping.items():
        if isinstance(segment, dict):
            segment = segment.get(
                "Segment",
                segment.get("segment")
            )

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

    mapping = _normalize_segment_mapping(
        _load_json("segment_mapping.json")
    )

    config = _load_json("rfm_config.json")

    return scaler, kmeans, mapping, config


@st.cache_resource(show_spinner=False)
def _load_recommendation_models():
    recommender = _load_model("product_recommender.pkl")
    item_matrix = _load_model("item_matrix.pkl")

    if not isinstance(item_matrix, pd.DataFrame):
        raise TypeError(
            "item_matrix.pkl must contain a pandas DataFrame."
        )

    return recommender, item_matrix


@st.cache_data(show_spinner=False)
def get_dashboard_data() -> dict:
    """Load actual datasets and calculate dashboard metrics."""

    cleaned = _load_csv("cleaned_data.csv")
    rfm = _load_csv("customer_segments.csv")

    required_cleaned = {
        "CustomerID",
        "InvoiceNo",
        "StockCode",
        "Description",
        "Quantity",
        "UnitPrice",
        "Country",
        "Revenue",
        "InvoiceDate",
    }

    required_rfm = {
        "CustomerID",
        "Recency",
        "Frequency",
        "Monetary",
        "Segment",
    }

    missing_cleaned = required_cleaned - set(cleaned.columns)
    missing_rfm = required_rfm - set(rfm.columns)

    if missing_cleaned:
        raise ValueError(
            f"cleaned_data.csv missing columns: {sorted(missing_cleaned)}"
        )

    if missing_rfm:
        raise ValueError(
            f"customer_segments.csv missing columns: {sorted(missing_rfm)}"
        )

    cleaned["InvoiceDate"] = pd.to_datetime(
        cleaned["InvoiceDate"],
        errors="coerce"
    )

    for column in ["Revenue", "Quantity"]:
        cleaned[column] = pd.to_numeric(
            cleaned[column],
            errors="coerce"
        )

    cleaned = cleaned.dropna(
        subset=[
            "InvoiceDate",
            "Revenue",
            "Quantity",
            "InvoiceNo",
            "CustomerID",
        ]
    )

    monthly_sales = (
        cleaned.assign(
            Month=cleaned["InvoiceDate"].dt.to_period("M")
        )
        .groupby("Month", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
        )
    )

    monthly_sales["Month"] = monthly_sales["Month"].dt.strftime(
        "%b %Y"
    )

    top_products = (
        cleaned.groupby("Description", as_index=False)
        .agg(
            QuantitySold=("Quantity", "sum"),
            Revenue=("Revenue", "sum"),
        )
        .rename(columns={"Description": "Product"})
        .sort_values("QuantitySold", ascending=False)
        .head(10)
    )

    country_sales = (
        cleaned.groupby("Country", as_index=False)
        .agg(
            Transactions=("InvoiceNo", "nunique"),
            Revenue=("Revenue", "sum"),
        )
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    rfm["Segment"] = rfm["Segment"].astype(str)

    transaction_values = (
        cleaned.groupby("InvoiceNo")["Revenue"]
        .sum()
        .rename("TransactionValue")
    )

    total_revenue = float(cleaned["Revenue"].sum())
    total_orders = int(cleaned["InvoiceNo"].nunique())

    return {
        "is_placeholder": False,
        "kpis": {
            "total_customers": int(rfm["CustomerID"].nunique()),
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "total_products": int(cleaned["StockCode"].nunique()),
            "avg_order_value": (
                total_revenue / total_orders
                if total_orders else 0.0
            ),
        },
        "monthly_sales": monthly_sales,
        "top_products": top_products,
        "country_sales": country_sales,
        "rfm": rfm,
        "transaction_values": transaction_values,
        "available_products": sorted(
            cleaned["Description"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        ),
    }


def predict_customer_segment(
    recency: float,
    frequency: int,
    monetary: float,
) -> dict:
    """Predict customer segment using trained KMeans and scaler."""

    values = np.asarray(
        [recency, frequency, monetary],
        dtype=float
    )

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
        raise ValueError(
            f"Unexpected RFM features in configuration: {features}"
        )

    input_data = pd.DataFrame(
        [[recency, frequency, monetary]],
        columns=RFM_FEATURES
    )

    input_data = input_data[features]

    transform = config.get(
        "transform",
        config.get("transformation", "log1p")
    )

    if transform in ("log1p", "log"):
        if (input_data < 0).any().any():
            raise ValueError("RFM values cannot be negative.")

        input_data = np.log1p(input_data)

    elif transform not in ("none", None, False):
        raise ValueError(
            f"Unsupported RFM transformation: {transform}"
        )

    scaled_data = scaler.transform(input_data)

    cluster = int(kmeans.predict(scaled_data)[0])

    segment = mapping.get(cluster)

    if segment is None:
        raise ValueError(
            f"Segment mapping not found for cluster {cluster}."
        )

    return {
        "segment": segment,
        "summary": SEGMENT_SUMMARIES.get(
            segment,
            "Predicted customer segment."
        ),
        "is_placeholder": False,
        "inputs": {
            "recency": int(recency),
            "frequency": int(frequency),
            "monetary": float(monetary),
        },
    }


def get_product_recommendations(
    product_name: str
) -> list[dict]:
    """Generate product recommendations using trained NearestNeighbors."""

    cleaned_name = product_name.strip()

    if not cleaned_name:
        raise ValueError("Please enter or select a product name.")

    recommender, item_matrix = _load_recommendation_models()

    feature_count = getattr(
        recommender,
        "n_features_in_",
        None
    )

    fitted_samples = getattr(
        recommender,
        "n_samples_fit_",
        None
    )

    if feature_count != item_matrix.shape[1]:
        raise ValueError(
            "Recommender feature dimensions do not match item matrix."
        )

    if fitted_samples != item_matrix.shape[0]:
        raise ValueError(
            "Recommender fitted samples do not match item matrix rows."
        )

    products = item_matrix.index.astype(str)

    def _normalize_text(value: str) -> str:
        return " ".join(str(value).strip().casefold().split())

    product_mapping = (
        _load_csv("cleaned_data.csv")
        [["StockCode", "Description"]]
        .dropna()
        .assign(
            StockCode=lambda df: df["StockCode"].astype(str).str.strip(),
            Description=lambda df: df["Description"].astype(str).str.strip(),
        )
        .drop_duplicates()
    )

    product_mapping = product_mapping[
        product_mapping["StockCode"].isin(products)
    ]

    product_mapping = product_mapping.assign(
        NormalizedDescription=lambda df: df["Description"].map(_normalize_text),
        NormalizedCode=lambda df: df["StockCode"].str.casefold(),
    )

    description_to_codes = (
        product_mapping.groupby("NormalizedDescription")["StockCode"]
        .agg(list)
        .to_dict()
    )

    code_lookup = (
        product_mapping.groupby("NormalizedCode")["StockCode"]
        .agg(list)
        .to_dict()
    )

    code_to_description = (
        product_mapping
        .drop_duplicates(subset="StockCode")
        .set_index("StockCode")["Description"]
        .to_dict()
    )

    normalized_query = _normalize_text(cleaned_name)
    selected_codes = description_to_codes.get(normalized_query, [])

    if not selected_codes:
        selected_codes = code_lookup.get(normalized_query, [])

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

    recommendations = {}

    neighbor_count = min(
        6,
        len(item_matrix)
    )

    for selected_code in selected_codes:
        query = item_matrix.loc[
            [selected_code]
        ].to_numpy()

        distances, indices = recommender.kneighbors(
            query,
            n_neighbors=neighbor_count
        )

        for distance, index in zip(
            distances[0],
            indices[0]
        ):
            recommended_code = products[index]

            if recommended_code in selected_codes:
                continue

            similarity = float(
                np.clip(1.0 - distance, 0.0, 1.0)
            )

            if (
                recommended_code not in recommendations
                or similarity > recommendations[recommended_code]
            ):
                recommendations[recommended_code] = similarity

    ranked_products = sorted(
        recommendations.items(),
        key=lambda item: item[1],
        reverse=True
    )

    return [
        {
            "product_name": code_to_description.get(
                stock_code,
                stock_code
            ),
            "similarity_score": round(similarity, 4),
            "is_placeholder": False,
        }
        for stock_code, similarity in ranked_products[:5]
    ]


@st.cache_data(show_spinner=False)
def get_model_evaluation_data() -> dict:
    """Load actual clustering and product similarity evaluation data."""

    evaluation = _load_csv("cluster_evaluation.csv")
    profiles = _load_csv("cluster_profiles.csv")
    similarity = _load_csv("product_similarity.csv")

    evaluation.columns = [
        str(column).strip()
        for column in evaluation.columns
    ]

    column_lookup = {
        column.casefold().replace("_", "").replace(" ", ""): column
        for column in evaluation.columns
    }

    k_column = column_lookup.get("k")
    inertia_column = column_lookup.get("inertia")

    silhouette_column = column_lookup.get("silhouette")
    silhouette_column = silhouette_column or column_lookup.get(
        "silhouettescore"
    )

    if not all([
        k_column,
        inertia_column,
        silhouette_column
    ]):
        raise ValueError(
            "cluster_evaluation.csv must contain K, Inertia "
            "and Silhouette Score columns."
        )

    evaluation = evaluation.rename(
        columns={
            k_column: "k",
            inertia_column: "Inertia",
            silhouette_column: "SilhouetteScore",
        }
    )

    evaluation["k"] = pd.to_numeric(
        evaluation["k"],
        errors="coerce"
    )

    evaluation["Inertia"] = pd.to_numeric(
        evaluation["Inertia"],
        errors="coerce"
    )

    evaluation["SilhouetteScore"] = pd.to_numeric(
        evaluation["SilhouetteScore"],
        errors="coerce"
    )

    evaluation = evaluation.dropna(
        subset=["k", "Inertia", "SilhouetteScore"]
    )

    if evaluation.empty:
        raise ValueError("No valid clustering evaluation records found.")

    profiles = profiles.copy()
    profiles.columns = [str(column).strip() for column in profiles.columns]

    if "Segment" not in profiles.columns:
        if "Cluster" not in profiles.columns:
            raise ValueError(
                "cluster_profiles.csv must contain a Segment or Cluster column."
            )
        mapping = _normalize_segment_mapping(_load_json("segment_mapping.json"))
        cluster_ids = pd.to_numeric(profiles["Cluster"], errors="coerce")
        if cluster_ids.isna().any():
            raise ValueError("cluster_profiles.csv contains invalid Cluster IDs.")
        profiles["Segment"] = cluster_ids.astype(int).map(mapping)
        if profiles["Segment"].isna().any():
            missing_clusters = sorted(
                cluster_ids[profiles["Segment"].isna()].astype(int).unique().tolist()
            )
            raise ValueError(
                f"Segment mapping not found for clusters: {missing_clusters}"
            )

    profiles = profiles.rename(
        columns={
            "Recency": "Recency (Days)",
            "Frequency": "Frequency (Orders)",
            "Monetary": "Monetary ($)",
        }
    )

    required_profile_cols = [
        "Segment",
        "Recency (Days)",
        "Frequency (Orders)",
        "Monetary ($)",
    ]
    missing_profile_cols = [
        col for col in required_profile_cols if col not in profiles.columns
    ]
    if missing_profile_cols:
        raise ValueError(
            f"cluster_profiles.csv missing columns: {missing_profile_cols}"
        )

    for col in ["Recency (Days)", "Frequency (Orders)", "Monetary ($)"]:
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

        anchor = (
            pairs.groupby("Product")["Similarity"]
            .mean()
            .sort_values(ascending=False)
            .index[0]
        )
        top_related = (
            pairs[pairs["Product"] == anchor]
            .sort_values("Similarity", ascending=False)["Similar_Product"]
            .head(5)
            .tolist()
        )
        selected_codes = [anchor] + [code for code in top_related if code != anchor]

        subset = pairs[
            pairs["Product"].isin(selected_codes)
            & pairs["Similar_Product"].isin(selected_codes)
        ]
        pivot = subset.pivot_table(
            index="Product",
            columns="Similar_Product",
            values="Similarity",
            aggfunc="max",
        ).reindex(index=selected_codes, columns=selected_codes, fill_value=0.0)

        matrix_vals = np.maximum(pivot.to_numpy(dtype=float), pivot.to_numpy(dtype=float).T)
        np.fill_diagonal(matrix_vals, 1.0)
        similarity_matrix = matrix_vals

        cleaned_map = (
            _load_csv("cleaned_data.csv")[["StockCode", "Description"]]
            .dropna()
            .assign(
                StockCode=lambda df: df["StockCode"].astype(str).str.strip(),
                Description=lambda df: df["Description"].astype(str).str.strip(),
            )
            .drop_duplicates(subset="StockCode")
            .set_index("StockCode")["Description"]
            .to_dict()
        )
        similarity_labels = [
            (cleaned_map.get(code, code)[:24] + "...")
            if len(cleaned_map.get(code, code)) > 27
            else cleaned_map.get(code, code)
            for code in selected_codes
        ]
    else:
        if similarity.shape[1] < 2:
            raise ValueError(
                "product_similarity.csv does not contain a similarity matrix."
            )

        similarity_labels = similarity.iloc[:, 0].astype(str).tolist()
        similarity_matrix = similarity.iloc[:, 1:].apply(
            pd.to_numeric,
            errors="coerce"
        ).to_numpy()

        if similarity_matrix.shape[0] != similarity_matrix.shape[1]:
            raise ValueError(
                "Product similarity data must be a square matrix."
            )

    rfm_config = _load_json("rfm_config.json")
    final_k = int(rfm_config.get("final_k", rfm_config.get("n_clusters", 4)))

    selected_score = evaluation.loc[
        evaluation["k"] == final_k,
        "SilhouetteScore"
    ]

    if selected_score.empty:
        raise ValueError(
            f"Evaluation results do not contain final K={final_k}."
        )

    return {
        "is_placeholder": False,
        "optimal_k": final_k,
        "silhouette_score": float(selected_score.iloc[0]),
        "best_silhouette_k": int(
            evaluation.loc[
                evaluation["SilhouetteScore"].idxmax(),
                "k"
            ]
        ),
        "elbow": evaluation[["k", "Inertia"]].copy(),
        "silhouette": evaluation[
            ["k", "SilhouetteScore"]
        ].copy(),
        "cluster_profiles": profiles,
        "similarity_labels": similarity_labels,
        "similarity_matrix": similarity_matrix,
    }
