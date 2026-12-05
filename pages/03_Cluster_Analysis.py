import streamlit as st
import plotly.express as px
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config, get_figure_path
from utils.visualization import ARCHETYPE_PALETTE, style_plotly
from backend.clustering import compute_cluster_summaries, predict_archetype
from backend.preprocessing import prepare_input_vector

st.set_page_config(page_title="03 | Cluster Analysis", page_icon="🎯", layout="wide")
apply_bluepulse_theme()

render_page_header(
    "03. Cluster Analysis (K-Means Archetype Identification)",
    "K-Means (k = 4) tactical archetype profiling, cluster centroids, statistical comparisons, and quick cluster prediction.",
    badge="UNSUPERVISED CLUSTERING",
)

df = load_dataset()
cfg = load_config()
criteria_16 = cfg["criteria_16"]
summaries = compute_cluster_summaries(df)

c1, c2, c3, c4 = st.columns(4)
for idx, col in enumerate([c1, c2, c3, c4]):
    row = summaries.iloc[idx]
    with col:
        render_kpi_card(row["Final_Archetype"], f"{int(row['Partnerships'])} Pairs", f"Avg Runs: {row['Avg_Runs']} | SR: {row['Avg_SR']}")

col_p1, col_p2 = st.columns(2)
with col_p1:
    st.image(get_figure_path("hybrid_clustering_2d_pca_final.png"), caption="Hybrid Clustering (DBSCAN + K-Means) 2D PCA Projection", use_container_width=True)
with col_p2:
    st.image(get_figure_path("kmeans_cluster_radar_charts.png"), caption="Multi-Dimensional Archetype Radar Profiles", use_container_width=True)

with st.expander("View Stage 1 (DBSCAN Knee Plot) & Stage 2 (K-Means Optimization Diagnostics)"):
    d_col1, d_col2 = st.columns(2)
    with d_col1:
        st.image(get_figure_path("dbscan_k_distance_knee.png"), caption="DBSCAN 4-NN Distance Knee Plot (ε = 3.6)", use_container_width=True)
    with d_col2:
        st.image(get_figure_path("kmeans_elbow_silhouette_metrics.png"), caption="K-Means Elbow & Silhouette Diagnostics (k = 4)", use_container_width=True)

st.markdown("### Cluster-Specific Statistical Summaries & Comparisons")
st.dataframe(summaries, use_container_width=True)

m1, m2, m3 = st.columns(3)
with m1:
    fig_runs = px.bar(summaries, x="Final_Archetype", y="Avg_Runs", color="Final_Archetype", color_discrete_map=ARCHETYPE_PALETTE, text="Avg_Runs")
    fig_runs.update_layout(showlegend=False, xaxis_title="")
    st.plotly_chart(style_plotly(fig_runs, "Average Runs Comparison"), use_container_width=True)
with m2:
    fig_sr = px.bar(summaries, x="Final_Archetype", y="Avg_SR", color="Final_Archetype", color_discrete_map=ARCHETYPE_PALETTE, text="Avg_SR")
    fig_sr.update_layout(showlegend=False, xaxis_title="")
    st.plotly_chart(style_plotly(fig_sr, "Strike Rate Comparison"), use_container_width=True)
with m3:
    fig_fp = px.bar(summaries, x="Final_Archetype", y="Avg_Fifty_Plus_Pct", color="Final_Archetype", color_discrete_map=ARCHETYPE_PALETTE, text="Avg_Fifty_Plus_Pct")
    fig_fp.update_layout(showlegend=False, xaxis_title="")
    st.plotly_chart(style_plotly(fig_fp, "Fifty-Plus Rate (%) Comparison"), use_container_width=True)

st.markdown("### Individual Partnership Cluster Membership & Quick Prediction")
col_m1, col_m2 = st.columns(2)
with col_m1:
    st.dataframe(df[["Pair", "Final_Archetype", "Assignment_Status", "Avg_Runs_Per_Partnership", "Pair_SR"]].sort_values("Final_Archetype"), use_container_width=True, height=280)
with col_m2:
    st.markdown("**Quick New Partnership Cluster Prediction**")
    q_runs = st.slider("Avg Runs / Partnership", 5.0, 55.0, 26.0, 0.5)
    q_sr = st.slider("Pair Strike Rate", 70.0, 190.0, 138.0, 1.0)
    q_top = st.slider("Top-Order %", 0.0, 100.0, 60.0, 5.0)
    q_mid = st.slider("Middle-Order %", 0.0, 100.0, 30.0, 5.0)
    if st.button("Predict Cluster"):
        cluster_feats = cfg.get(
            "cluster_features",
            [
                "Avg_Runs_Per_Partnership", "Pair_SR", "Boundary_Runs_Pct", "Fifty_Plus_Rate_Pct",
                "Pct_TopOrder", "Pct_MiddleOrder", "Pct_vs_Top8", "SR_Inn1", "SR_Inn2_Chase",
                "SR_Home", "SR_Away", "SR_Neutral", "Pct_Knockout_Partnerships", "Pct_Tournament",
                "Pct_RunOut", "Pct_BowlerBeat",
            ],
        )
        defaults = df[cluster_feats].mean().to_dict()
        defaults["Avg_Runs_Per_Partnership"] = q_runs
        defaults["Pair_SR"] = q_sr
        defaults["Pct_TopOrder"] = q_top
        defaults["Pct_MiddleOrder"] = q_mid
        in_df = prepare_input_vector(defaults, cluster_feats)
        _, pred_name = predict_archetype(in_df, cluster_feats, cfg["archetype_names"])
        st.success(f"Predicted Archetype: **{pred_name}**")
