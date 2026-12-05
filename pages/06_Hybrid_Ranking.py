import streamlit as st
import plotly.express as px
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, get_figure_path
from utils.visualization import style_plotly
from backend.hybrid import compute_intra_cluster_ewm_topsis, ROLE_TAILORED_CRITERIA

st.set_page_config(page_title="06 | Hybrid Intra-Cluster Ranking", page_icon="🏅", layout="wide")
apply_bluepulse_theme()

render_page_header(
    "06. Hybrid Intra-Cluster Ranking (Role-Tailored Local EWM-TOPSIS)",
    "Independent role-specific ranking computed strictly inside each archetype—eliminating cross-role bias and sparse knockout inflation.",
    badge="KEY RESEARCH CONTRIBUTION",
)

df = load_dataset()
archetypes = sorted(df["Final_Archetype"].unique().tolist())
selected_arch = st.selectbox("Select Batting Archetype to Inspect Local Ranking", archetypes)

res = compute_intra_cluster_ewm_topsis(df, selected_arch)
sub_df = res["sub_df"]
local_champ = sub_df.iloc[0]

c1, c2, c3 = st.columns(3)
with c1:
    render_kpi_card("Partnerships in Archetype", f"{len(sub_df)}", selected_arch)
with c2:
    render_kpi_card("Role Champion (Local #1)", local_champ["Pair"], f"Local Score: {local_champ['Step2_Local_TOPSIS_Score']:.4f}")
with c3:
    render_kpi_card("Role-Tailored Criteria", f"{len(ROLE_TAILORED_CRITERIA)}", "7 Benefit (↑) • 1 Cost (Pct_RunOut ↓)")

st.markdown("### Intra-Cluster Ranking Table (Local EWM-TOPSIS)")
st.caption("Note: Local Intra-Cluster Score is computed independently within this archetype and is distinct from Global TOPSIS Score.")
display_df = sub_df.rename(
    columns={
        "Step2_Local_Cluster_Rank": "Local Rank",
        "Step2_Local_TOPSIS_Score": "Local Score",
        "Overall_Rank": "Global Rank",
        "TOPSIS_Score": "Global Score",
    }
)
st.dataframe(display_df, use_container_width=True, height=380)

col_l1, col_l2 = st.columns(2)
with col_l1:
    st.markdown("### Local Entropy Weights (Inside Selected Cluster)")
    st.dataframe(res["local_ewm"][["Importance Rank", "Criterion", "Direction", "Weight (%)"]], use_container_width=True)
with col_l2:
    st.image(get_figure_path("intra_cluster_step2_local_champions.png"), caption="Intra-Cluster Local EWM-TOPSIS Role Champions", use_container_width=True)
