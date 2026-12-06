import streamlit as st
import pandas as pd
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config
from backend.preprocessing import prepare_input_vector
from backend.clustering import predict_archetype
from backend.hybrid import evaluate_new_partnership_hybrid
from backend.similarity import find_similar_partnerships

st.set_page_config(
    page_title="Batting Partnership Evaluator",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_bluepulse_theme()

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
top_pair = df.sort_values("Overall_Rank").iloc[0]

with st.sidebar:
    st.markdown("### 🏏 Batting Partnership Analytics")
    st.caption("Integrated K-Means & Hybrid MCDM Decision Support Prototype")
    st.markdown("---")
    st.markdown("**Reference Baseline**")
    st.markdown(f"- **{len(df)}** Historical Partnerships")
    st.markdown(f"- **{len(criteria_16)}** Evaluation Criteria")
    st.markdown(f"- **{df['Final_Archetype'].nunique()}** Batting Archetypes")
    st.markdown(f"- **#1 Benchmark:** {top_pair['Pair']} ({top_pair['TOPSIS_Score']:.4f})")
    st.markdown("---")
    st.markdown("**Similarity Formula**")
    st.caption("Standardized 16-feature Euclidean Distance d: Similarity (%) = (1 / (1 + d)) × 100")

render_page_header(
    "New Partnership Evaluation & Similar Pair Finder",
    "Enter a new batting pair's performance profile to predict its Archetype, Global & Intra-Cluster Rankings, and Top 5 Most Similar Historical Pairs.",
    badge="INTERACTIVE DECISION SUPPORT",
)

c_mode, c_sim_mode = st.columns([1.2, 1])
with c_mode:
    input_mode = st.radio(
        "Input Method",
        ["Manual Entry (16 Criteria + Positional Context)", "Upload CSV / Excel"],
        horizontal=True,
    )
with c_sim_mode:
    sim_mode = st.radio(
        "Similarity Search Mode",
        ["All Clusters", "Same Cluster"],
        horizontal=True,
        help="All Clusters searches all 179 pairs; Same Cluster restricts matches to the predicted archetype.",
    )

new_pair_name = "New Batting Pair"
input_df = None
all_needed = list(dict.fromkeys(criteria_16 + ["Pct_TopOrder", "Pct_MiddleOrder"]))

if input_mode == "Manual Entry (16 Criteria + Positional Context)":
    preset = st.selectbox(
        "Quick Profile Template (Optional — edit any value below)",
        [
            "Custom / Median Baseline",
            "Sample: Archetype 1 (Elite High-Impact Accelerator)",
            "Sample: Archetype 2 (Middle-Order Crisis Finisher)",
            "Sample: Archetype 3 (Top-Order Anchor)",
            "Sample: Archetype 4 (Low-Contribution / Tail Stall)",
        ],
    )
    if preset == "Custom / Median Baseline":
        defaults = df[all_needed].median().to_dict()
        default_name = "P Nissanka & KIC Asalanka (Simulated)"
    else:
        arch_idx = int(preset.split("Archetype ")[1][0]) - 1
        target_arch = cfg["archetype_names"][arch_idx]
        defaults = df[df["Final_Archetype"] == target_arch][all_needed].mean().to_dict()
        default_name = f"Simulated {target_arch.split(':')[0]} Pair"

    new_pair_name = st.text_input("Partnership Name / ID", value=default_name)

    pos_options = [
        "Top-Order (Wickets 1–3)",
        "Middle-Order (Wickets 4–6)",
        "Lower / Tail (Wickets 7+)",
    ]
    default_pos_idx = 0
    if "Archetype 2" in preset:
        default_pos_idx = 1
    elif "Archetype 4" in preset:
        default_pos_idx = 2

    batting_pos = st.selectbox(
        "Primary Batting Position",
        pos_options,
        index=default_pos_idx,
        key=f"{preset}_pos",
        help="Automatically sets Top-Order % and Middle-Order % for accurate archetype classification.",
    )
    pos_map = {
        "Top-Order (Wickets 1–3)": (85.0, 12.0),
        "Middle-Order (Wickets 4–6)": (5.0, 80.0),
        "Lower / Tail (Wickets 7+)": (10.0, 35.0),
    }

    cols = st.columns(4)
    entered = {}
    for idx, c in enumerate(criteria_16):
        direction = "Cost ↓" if c in cost_16 else "Benefit ↑"
        with cols[idx % 4]:
            entered[c] = st.number_input(
                f"{c} ({direction})",
                min_value=0.0,
                value=round(float(defaults[c]), 2),
                step=1.0,
                key=f"{preset}_{c}",
            )
    entered["Pct_TopOrder"], entered["Pct_MiddleOrder"] = pos_map[batting_pos]

    if st.button("Evaluate Partnership & Find Similar Pairs"):
        input_df = prepare_input_vector(entered, all_needed)
else:
    up_file = st.file_uploader(
        "Upload CSV or Excel with the 16 Criteria (+ optional Pct_TopOrder, Pct_MiddleOrder)",
        type=["csv", "xlsx"],
    )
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
                input_df = up_df[all_needed].iloc[[0]].astype(float)

if input_df is not None:
    _, pred_arch = predict_archetype(input_df[cluster_features], cluster_features, cfg["archetype_names"])
    eval_res = evaluate_new_partnership_hybrid(df, input_df[criteria_16], criteria_16, cost_16, pred_arch)
    sim_df = find_similar_partnerships(
        df,
        input_df[cluster_features],
        cluster_features,
        mode=sim_mode,
        target_archetype=pred_arch,
        top_k=5,
    )

    st.markdown("---")
    st.markdown(f"### 1. Partnership Evaluation Result: **{new_pair_name}**")
    r1, r2, r3, r4 = st.columns(4)
    with r1:
        render_kpi_card("Predicted Archetype", pred_arch.split(":")[0], pred_arch.split(":")[-1].strip())
    with r2:
        render_kpi_card("Global Position", f"#{eval_res['global_rank']} / {eval_res['global_total']}", "Across all partnerships")
    with r3:
        render_kpi_card("Global Score", f"{eval_res['global_score']:.4f}", "Global EWM-TOPSIS")
    with r4:
        render_kpi_card("Intra-Cluster Position", f"#{eval_res['local_rank']} / {eval_res['local_total']}", f"Local Score: {eval_res['local_score']:.4f}")

    st.markdown(f"### 2. Top 5 Most Similar Historical Partnerships ({sim_mode})")
    st.dataframe(
        sim_df.rename(
            columns={
                "Similarity_Pct": "Similarity (%)",
                "Euclidean_Distance": "Distance (d)",
                "Final_Archetype": "Archetype",
                "Overall_Rank": "Global Rank",
                "Step2_Local_Cluster_Rank": "Intra-Cluster Rank",
            }
        ),
        use_container_width=True,
    )
