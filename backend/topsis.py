import numpy as np
import pandas as pd


def compute_topsis_details(
    df: pd.DataFrame,
    criteria: list[str],
    cost_criteria: list[str],
    weights_map: dict[str, float],
) -> dict:
    X = df[criteria].fillna(0).values.astype(float)
    weights = np.array([weights_map[c] for c in criteria], dtype=float)

    norms = np.sqrt((X ** 2).sum(axis=0))
    norms = np.where(norms == 0, 1.0, norms)
    R = X / norms
    V = R * weights

    ideal_best = np.array([V[:, j].min() if c in cost_criteria else V[:, j].max() for j, c in enumerate(criteria)])
    ideal_worst = np.array([V[:, j].max() if c in cost_criteria else V[:, j].min() for j, c in enumerate(criteria)])

    d_plus = np.sqrt(((V - ideal_best) ** 2).sum(axis=1))
    d_minus = np.sqrt(((V - ideal_worst) ** 2).sum(axis=1))
    scores = d_minus / np.where((d_plus + d_minus) == 0, 1.0, d_plus + d_minus)

    ideal_df = pd.DataFrame({
        "Criterion": criteria,
        "Direction": ["Cost (↓)" if c in cost_criteria else "Benefit (↑)" for c in criteria],
        "Ideal Best (A+)": np.round(ideal_best, 6),
        "Ideal Worst (A-)": np.round(ideal_worst, 6),
    })

    result_df = pd.DataFrame({
        "Pair": df["Pair"].values if "Pair" in df.columns else np.arange(len(df)),
        "D_Plus": np.round(d_plus, 4),
        "D_Minus": np.round(d_minus, 4),
        "TOPSIS_Score": np.round(scores, 4),
    })
    result_df["Rank"] = result_df["TOPSIS_Score"].rank(ascending=False, method="min").astype(int)

    return {
        "decision_matrix": pd.DataFrame(X, columns=criteria),
        "vector_normalized": pd.DataFrame(R, columns=criteria),
        "weighted_normalized": pd.DataFrame(V, columns=criteria),
        "ideal_solutions": ideal_df,
        "results": result_df.sort_values("Rank").reset_index(drop=True),
        "scores": scores,
    }
