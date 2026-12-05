import pandas as pd
from backend.entropy import compute_ewm_details
from backend.topsis import compute_topsis_details

ROLE_TAILORED_CRITERIA = [
    "N_Partnerships",
    "Total_Runs",
    "Avg_Runs_Per_Partnership",
    "Pair_SR",
    "Boundary_Runs_Pct",
    "Pct_vs_Top8",
    "SR_Inn2_Chase",
    "Pct_RunOut",
]
ROLE_COST_CRITERIA = ["Pct_RunOut"]


def compute_intra_cluster_ewm_topsis(df: pd.DataFrame, archetype_name: str) -> dict:
    sub_df = df[df["Final_Archetype"] == archetype_name].copy().reset_index(drop=True)
    ewm_res = compute_ewm_details(sub_df, ROLE_TAILORED_CRITERIA, ROLE_COST_CRITERIA)
    topsis_res = compute_topsis_details(sub_df, ROLE_TAILORED_CRITERIA, ROLE_COST_CRITERIA, ewm_res["weights_map"])

    ranked_df = sub_df[["Pair", "Step2_Local_Cluster_Rank", "Step2_Local_TOPSIS_Score", "Overall_Rank", "TOPSIS_Score"] + ROLE_TAILORED_CRITERIA].copy()
    ranked_df = ranked_df.sort_values("Step2_Local_Cluster_Rank").reset_index(drop=True)

    return {
        "sub_df": ranked_df,
        "local_ewm": ewm_res["summary_df"],
        "local_topsis": topsis_res,
    }


def evaluate_new_partnership_hybrid(
    df: pd.DataFrame,
    new_row_df: pd.DataFrame,
    criteria_16: list[str],
    cost_16: list[str],
    predicted_archetype: str,
) -> dict:
    # Global EWM-TOPSIS with new row appended
    combined_global = pd.concat([df[criteria_16], new_row_df[criteria_16]], ignore_index=True)
    combined_global["Pair"] = list(df["Pair"]) + ["New Partnership"]
    ewm_g = compute_ewm_details(combined_global, criteria_16, cost_16)
    topsis_g = compute_topsis_details(combined_global, criteria_16, cost_16, ewm_g["weights_map"])
    global_scores = topsis_g["scores"]
    new_global_score = float(global_scores[-1])
    new_global_rank = int((global_scores[:-1] > new_global_score).sum() + 1)

    # Local EWM-TOPSIS inside predicted archetype
    sub_df = df[df["Final_Archetype"] == predicted_archetype].copy()
    combined_local = pd.concat([sub_df[ROLE_TAILORED_CRITERIA], new_row_df[ROLE_TAILORED_CRITERIA]], ignore_index=True)
    combined_local["Pair"] = list(sub_df["Pair"]) + ["New Partnership"]
    ewm_l = compute_ewm_details(combined_local, ROLE_TAILORED_CRITERIA, ROLE_COST_CRITERIA)
    topsis_l = compute_topsis_details(combined_local, ROLE_TAILORED_CRITERIA, ROLE_COST_CRITERIA, ewm_l["weights_map"])
    local_scores = topsis_l["scores"]
    new_local_score = float(local_scores[-1])
    new_local_rank = int((local_scores[:-1] > new_local_score).sum() + 1)

    return {
        "global_score": new_global_score,
        "global_rank": new_global_rank,
        "global_total": len(df) + 1,
        "local_score": new_local_score,
        "local_rank": new_local_rank,
        "local_total": len(sub_df) + 1,
    }
