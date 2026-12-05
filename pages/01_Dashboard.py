import streamlit as st
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config, get_figure_path

st.set_page_config(page_title="01 | Dashboard", page_icon="📊", layout="wide")
apply_bluepulse_theme()

df = load_dataset()
cfg = load_config()
top_pair = df.sort_values("Overall_Rank").iloc[0]

render_page_header(
    "01. Research Dashboard",
    "Executive overview of the 179 Sri Lankan T20I batting partnerships, 4 archetypes, and global EWM-TOPSIS rankings.",
    badge="CORE MODULE",
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Total Partnerships", f"{len(df)}", "Minimum N >= 3 partnerships")
with c2:
    render_kpi_card("Evaluation Criteria", f"{len(cfg['criteria_16'])}", "14 Benefit (↑) • 2 Cost (↓)")
with c3:
    render_kpi_card("Identified Archetypes", "4", "K-Means + DBSCAN Hybrid")
with c4:
    render_kpi_card("Top-Ranked Partnership", f"{top_pair['Pair']}", f"Rank #1 • Score {top_pair['TOPSIS_Score']:.4f}")

col1, col2 = st.columns(2)
with col1:
    st.image(get_figure_path("hybrid_clustering_2d_pca_final.png"), caption="Hybrid Clustering (DBSCAN + K-Means) 2D PCA Archetypes", use_container_width=True)
with col2:
    st.image(get_figure_path("topsis_top20_overall_leaderboard.png"), caption="Top 20 Global EWM-TOPSIS Batting Partnerships", use_container_width=True)

st.markdown(
    """
    <div class="bp-card">
        <div class="bp-kpi-label">Research Methodology Summary</div>
        <p style="margin:0.35rem 0;"><strong>1. Preprocessing & Scaling:</strong> 560 historical pairs filtered at N ≥ 3 → 179 complete pairs across 16 criteria.</p>
        <p style="margin:0.35rem 0;"><strong>2. Hybrid Clustering:</strong> DBSCAN (ε = 3.6) isolates 20 volatile outliers; K-Means (k = 4) defines 4 archetypes on 159 core pairs, followed by outlier re-assignment.</p>
        <p style="margin:0.35rem 0;"><strong>3. Two-Tier EWM-TOPSIS:</strong> Objective Shannon Entropy weights combined with TOPSIS for Global (#1–#179) and Role-Tailored Intra-Cluster rankings.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
