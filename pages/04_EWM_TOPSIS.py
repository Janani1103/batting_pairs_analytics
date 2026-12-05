import streamlit as st
import plotly.express as px
from utils.styling import apply_bluepulse_theme, render_page_header
from utils.helpers import load_dataset, load_config, get_figure_path
from utils.visualization import style_plotly
from backend.entropy import compute_ewm_details
from backend.topsis import compute_topsis_details

st.set_page_config(page_title="04 | EWM & TOPSIS", page_icon="⚖️", layout="wide")
apply_bluepulse_theme()

render_page_header(
    "04. Global EWM & TOPSIS Methodology",
    "Transparent calculation matrices and objective weights for Entropy Weight Method (EWM) and TOPSIS.",
    badge="MCDM METHODOLOGY",
)

df = load_dataset()
cfg = load_config()
criteria_16 = cfg["criteria_16"]
cost_16 = cfg["cost_criteria"]

ewm_res = compute_ewm_details(df, criteria_16, cost_16)
topsis_res = compute_topsis_details(df, criteria_16, cost_16, ewm_res["weights_map"])

tab_ewm, tab_topsis = st.tabs(["📐 Entropy Weight Method (EWM)", "📏 TOPSIS Calculation Pipeline"])

with tab_ewm:
    st.markdown("### Objective Criteria Weights, Entropy & Divergence")
    col_e1, col_e2 = st.columns([1.2, 1])
    with col_e1:
        st.dataframe(ewm_res["summary_df"], use_container_width=True, height=450)
    with col_e2:
        st.image(get_figure_path("ewm_objective_weights_bar.png"), caption="Objective EWM Criteria Weights", use_container_width=True)

    with st.expander("View EWM Intermediate Matrices (Min-Max Normalized & Proportion Matrix)"):
        st.markdown("**Min-Max Normalized Matrix (First 15 Pairs)**")
        st.dataframe(ewm_res["normalized_matrix"].head(15), use_container_width=True)
        st.markdown("**Proportion Matrix Pij (First 15 Pairs)**")
        st.dataframe(ewm_res["proportion_matrix"].head(15), use_container_width=True)

with tab_topsis:
    st.markdown("### Positive Ideal (A+) & Negative Ideal (A-) Solutions")
    st.dataframe(topsis_res["ideal_solutions"], use_container_width=True)

    st.markdown("### Separation Distances (D+, D-) & Closeness Coefficients (TOPSIS Score)")
    st.dataframe(topsis_res["results"].head(25), use_container_width=True, height=360)

    with st.expander("View TOPSIS Intermediate Matrices (Decision, Vector Normalized & Weighted Normalized)"):
        st.markdown("**Decision Matrix (First 15 Pairs)**")
        st.dataframe(topsis_res["decision_matrix"].head(15), use_container_width=True)
        st.markdown("**Vector Normalized Matrix (First 15 Pairs)**")
        st.dataframe(topsis_res["vector_normalized"].head(15), use_container_width=True)
        st.markdown("**Weighted Normalized Matrix (First 15 Pairs)**")
        st.dataframe(topsis_res["weighted_normalized"].head(15), use_container_width=True)
