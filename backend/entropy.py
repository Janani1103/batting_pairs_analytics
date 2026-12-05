import numpy as np
import pandas as pd


def compute_ewm_details(df: pd.DataFrame, criteria: list[str], cost_criteria: list[str]) -> dict:
    X = df[criteria].fillna(0).values.astype(float)
    mins = X.min(axis=0)
    maxs = X.max(axis=0)
    denom = np.where((maxs - mins) == 0, 1.0, maxs - mins)

    R = np.zeros_like(X)
    directions = []
    for j, col in enumerate(criteria):
        if col in cost_criteria:
            R[:, j] = (maxs[j] - X[:, j]) / denom[j]
            directions.append("Cost (↓)")
        else:
            R[:, j] = (X[:, j] - mins[j]) / denom[j]
            directions.append("Benefit (↑)")

    col_sums = np.where(R.sum(axis=0) == 0, 1.0, R.sum(axis=0))
    P = R / col_sums

    m = len(df)
    k = 1.0 / np.log(m) if m > 1 else 1.0
    with np.errstate(divide="ignore", invalid="ignore"):
        p_ln_p = np.where(P > 0, P * np.log(P), 0.0)

    entropy = -k * p_ln_p.sum(axis=0)
    divergence = 1.0 - entropy
    weights = divergence / (divergence.sum() if divergence.sum() > 0 else 1.0)

    summary_df = pd.DataFrame({
        "Criterion": criteria,
        "Direction": directions,
        "Entropy (Ej)": np.round(entropy, 4),
        "Divergence (dj)": np.round(divergence, 4),
        "Objective Weight": np.round(weights, 4),
        "Weight (%)": np.round(weights * 100.0, 2),
    }).sort_values("Objective Weight", ascending=False).reset_index(drop=True)
    summary_df["Importance Rank"] = summary_df.index + 1

    return {
        "summary_df": summary_df,
        "weights_map": dict(zip(criteria, weights)),
        "normalized_matrix": pd.DataFrame(R, columns=criteria),
        "proportion_matrix": pd.DataFrame(P, columns=criteria),
    }
