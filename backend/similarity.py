import numpy as np
import pandas as pd
from backend.clustering import load_clustering_artifacts


def find_similar_partnerships(
    df: pd.DataFrame,
    query_df: pd.DataFrame,
    criteria: list[str],
    mode: str = "All Clusters",
    target_archetype: str | None = None,
    top_k: int = 5,
) -> pd.DataFrame:
    """
    Finds Top-K most similar existing partnerships using Euclidean distance in Z-score
    standardized 16-feature space.
    Similarity (%) = (1 / (1 + Euclidean_Distance)) * 100
    """
    scaler, _ = load_clustering_artifacts()
    if mode == "Same Cluster" and target_archetype:
        pool = df[df["Final_Archetype"] == target_archetype].copy().reset_index(drop=True)
    else:
        pool = df.copy().reset_index(drop=True)

    X_pool = scaler.transform(pool[criteria].fillna(0))
    X_query = scaler.transform(query_df[criteria].fillna(0))[0]

    dists = np.linalg.norm(X_pool - X_query, axis=1)
    sim_pct = (1.0 / (1.0 + dists)) * 100.0

    pool["Euclidean_Distance"] = np.round(dists, 4)
    pool["Similarity_Pct"] = np.round(sim_pct, 2)

    cols = [
        "Pair",
        "Similarity_Pct",
        "Euclidean_Distance",
        "Final_Archetype",
        "Overall_Rank",
        "TOPSIS_Score",
        "Step2_Local_Cluster_Rank",
        "Step2_Local_TOPSIS_Score",
        "Avg_Runs_Per_Partnership",
        "Pair_SR",
    ]
    return pool[cols].sort_values("Similarity_Pct", ascending=False).head(top_k).reset_index(drop=True)
