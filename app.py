import streamlit as st
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config, get_figure_path

st.set_page_config(
    page_title="Batting Partnership Analytics",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_bluepulse_theme()

df = load_dataset()
cfg = load_config()
top_pair = df.sort_values("Overall_Rank").iloc[0]

with st.sidebar:
    st.markdown("### 🏏 Batting Partnership Analytics")
    st.caption("An Integrated K-Means & Hybrid MCDM Decision Support System")
    st.markdown("---")
    st.markdown("**System Scope**")
    st.markdown("- **179** Batting Partnerships")
    st.markdown("- **16** Evaluation Criteria")
    st.markdown("- **4** Batting Archetypes")

render_page_header(
    "Batting Partnership Performance Evaluation System",
    "An Integrated K-Means and Hybrid MCDM-Based Decision Support System for Sri Lankan T20I Cricket",
    badge="HOME OVERVIEW",
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Total Partnerships", f"{len(df)}", "Qualified pairs (N >= 3)")
with c2:
    render_kpi_card("Evaluation Criteria", f"{len(cfg['criteria_16'])}", "14 Benefit • 2 Cost")
with c3:
    render_kpi_card("Identified Archetypes", f"{df['Final_Archetype'].nunique()}", "Hybrid DBSCAN + K-Means")
with c4:
    render_kpi_card("Top-Ranked Pair", f"{top_pair['Pair']}", f"TOPSIS Score: {top_pair['TOPSIS_Score']:.4f}")

col_left, col_right = st.columns(2)
with col_left:
    st.image(get_figure_path("hybrid_clustering_2d_pca_final.png"), caption="Hybrid Clustering (DBSCAN + K-Means) 2D PCA Archetypes", use_container_width=True)
with col_right:
    st.image(get_figure_path("topsis_top20_overall_leaderboard.png"), caption="Top 20 Global EWM-TOPSIS Batting Partnerships", use_container_width=True)

st.markdown(
    """
    <div class="bp-card">
        <div class="bp-kpi-label">Research Methodology Summary</div>
        <p style="margin:0.3rem 0 0 0;color:#12345B;">
        Use the sidebar navigation to explore all <strong>8 core modules</strong>:
        <strong>01 Dashboard</strong>, <strong>02 Dataset Explorer</strong>, <strong>03 Cluster Analysis</strong>,
        <strong>04 EWM & TOPSIS</strong>, <strong>05 Global Ranking</strong>, <strong>06 Hybrid Intra-Cluster Ranking</strong>,
        <strong>07 New Partnership Evaluation</strong>, and <strong>08 Similar Partnership Finder</strong>.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)
