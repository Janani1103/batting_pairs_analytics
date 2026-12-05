import streamlit as st
import pandas as pd
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config
from backend.preprocessing import prepare_input_vector
from backend.clustering import predict_archetype
from backend.hybrid import evaluate_new_partnership_hybrid

st.set_page_config(page_title="07 | New Partnership Evaluation", page_icon="🔮", layout="wide")
apply_bluepulse_theme()

render_page_header(
    "07. New Partnership Evaluation",
    "Evaluate newly entered or unseen batting partnerships using trained K-Means classification and Hybrid EWM-TOPSIS ranking.",
    badge="INTERACTIVE DECISION SUPPORT",
)

df = load_dataset()
cfg = load_config()
criteria_16 = cfg["criteria_16"]
cluster_features = cfg.get(
    "cluster_features",
    [
        "Avg_Runs_Per_Partnership", "Pair_SR", "Boundary_Runs_Pct", "Fifty_Plus_Rate_Pct",
        "Pct_TopOrder", "Pct_MiddleOrder", "Pct_vs_Top8", "SR_Inn1", "SR_Inn2_Chase",
        "SR_Home", "SR_Away", "SR_Neutral", "Pct_Knockout_Partnerships", "Pct_Tournament",
        "Pct_RunOut", "Pct_BowlerBeat",
    ],
)
cost_16 = cfg["cost_criteria"]

input_mode = st.radio("Select Input Method", ["Manual Entry (16 Criteria + Positional Context)", "Upload CSV / Excel"], horizontal=True)

new_pair_name = "New Batting Pair"
input_df = None

if input_mode == "Manual Entry (16 Criteria + Positional Context)":
    new_pair_name = st.text_input("Partnership Name / ID", value="P Nissanka & KIC Asalanka (Simulated)")
    all_needed = list(dict.fromkeys(criteria_16 + ["Pct_TopOrder", "Pct_MiddleOrder"]))
    defaults = df[all_needed].median().to_dict()
    cols = st.columns(4)
    entered = {}
    for idx, c in enumerate(all_needed):
        if c in ["Pct_TopOrder", "Pct_MiddleOrder"]:
            direction = "Positional Context"
        elif c in cost_16:
            direction = "Cost ↓"
        else:
            direction = "Benefit ↑"
        with cols[idx % 4]:
            entered[c] = st.number_input(
                f"{c} ({direction})",
                min_value=0.0,
                value=round(float(defaults[c]), 2),
                step=1.0,
            )
    if st.button("Evaluate New Partnership"):
        input_df = prepare_input_vector(entered, all_needed)
else:
    up_file = st.file_uploader("Upload CSV or Excel with the 16 Criteria (+ optional Pct_TopOrder, Pct_MiddleOrder)", type=["csv", "xlsx"])
    if up_file is not None:
        up_df = pd.read_csv(up_file) if up_file.name.endswith(".csv") else pd.read_excel(up_file)
        missing_c = [c for c in criteria_16 if c not in up_df.columns]
        if missing_c:
            st.error(f"Missing required criteria columns: {missing_c}")
        elif up_df[criteria_16].isna().any().any():
            st.error("Uploaded file contains missing values in required criteria columns.")
        else:
            if "Pair" in up_df.columns:
                new_pair_name = str(up_df.iloc[0]["Pair"])
            for pos_col in ["Pct_TopOrder", "Pct_MiddleOrder"]:
                if pos_col not in up_df.columns:
                    up_df[pos_col] = float(df[pos_col].median())
            if st.button("Evaluate Uploaded Partnership (First Row)"):
                all_needed = list(dict.fromkeys(criteria_16 + ["Pct_TopOrder", "Pct_MiddleOrder"]))
                input_df = up_df[all_needed].iloc[[0]].astype(float)

if input_df is not None:
    _, pred_arch = predict_archetype(input_df[cluster_features], cluster_features, cfg["archetype_names"])
    eval_res = evaluate_new_partnership_hybrid(df, input_df[criteria_16], criteria_16, cost_16, pred_arch)

    st.markdown("---")
    st.markdown(f"### Partnership Evaluation Result: **{new_pair_name}**")
    r1, r2, r3, r4 = st.columns(4)
    with r1:
        render_kpi_card("Predicted Archetype", pred_arch.split(":")[0], pred_arch.split(":")[-1].strip())
    with r2:
        render_kpi_card("Global Position", f"#{eval_res['global_rank']} / {eval_res['global_total']}", "Across all partnerships")
    with r3:
        render_kpi_card("Global Score", f"{eval_res['global_score']:.4f}", "Global EWM-TOPSIS")
    with r4:
        render_kpi_card("Intra-Cluster Position", f"#{eval_res['local_rank']} / {eval_res['local_total']}", f"Local Score: {eval_res['local_score']:.4f}")
