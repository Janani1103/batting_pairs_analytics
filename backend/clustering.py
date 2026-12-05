import os
import pickle
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCALER_PATH = os.path.join(BASE_DIR, "models", "scaler.pkl")
KMEANS_PATH = os.path.join(BASE_DIR, "models", "kmeans_model.pkl")


def load_clustering_artifacts():
    with open(SCALER_PATH, "rb") as f:
        scaler = pickle.load(f)
    with open(KMEANS_PATH, "rb") as f:
        kmeans = pickle.load(f)
    return scaler, kmeans


def predict_archetype(input_df: pd.DataFrame, criteria: list[str], archetype_names: list[str]) -> tuple[int, str]:
    scaler, kmeans = load_clustering_artifacts()
    X_scaled = scaler.transform(input_df[criteria].fillna(0))
    cluster_idx = int(kmeans.predict(X_scaled)[0])
    return cluster_idx, archetype_names[cluster_idx]


def compute_cluster_summaries(df: pd.DataFrame) -> pd.DataFrame:
    summary = (
        df.groupby("Final_Archetype")
        .agg(
            Partnerships=("Pair", "count"),
            Avg_Runs=("Avg_Runs_Per_Partnership", "mean"),
            Avg_SR=("Pair_SR", "mean"),
            Avg_Boundary_Pct=("Boundary_Runs_Pct", "mean"),
            Avg_Fifty_Plus_Pct=("Fifty_Plus_Rate_Pct", "mean"),
            Avg_Top_Order_Pct=("Pct_TopOrder", "mean"),
            Avg_Middle_Order_Pct=("Pct_MiddleOrder", "mean"),
        )
        .reset_index()
    )
    return summary.round(2)


def compute_pca_projection(df: pd.DataFrame, criteria: list[str]) -> pd.DataFrame:
    scaler, _ = load_clustering_artifacts()
    X_scaled = scaler.transform(df[criteria].fillna(0))
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X_scaled)
    out = df.copy()
    out["PC1"] = coords[:, 0]
    out["PC2"] = coords[:, 1]
    return out
