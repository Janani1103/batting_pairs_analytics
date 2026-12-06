import streamlit as st
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config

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
    st.caption("Interactive K-Means & Hybrid MCDM Decision Support Prototype")
    st.markdown("---")
    st.markdown("**Reference Model**")
    st.markdown("- **179** Existing Partnerships")
    st.markdown("- **16** Evaluation Criteria")
    st.markdown("- **4** Batting Archetypes")

render_page_header(
    "Batting Partnership Decision Support Prototype",
    "Live interactive profiling, global & intra-cluster EWM-TOPSIS ranking, and similarity matching for new batting pairs.",
    badge="INTERACTIVE PROTOTYPE",
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Reference Partnerships", f"{len(df)}", "Sri Lankan T20I baseline")
with c2:
    render_kpi_card("Evaluation Criteria", f"{len(cfg['criteria_16'])}", "14 Benefit • 2 Cost")
with c3:
    render_kpi_card("Trained Archetypes", f"{df['Final_Archetype'].nunique()}", "Hybrid DBSCAN + K-Means")
with c4:
    render_kpi_card("Benchmark #1 Pair", f"{top_pair['Pair']}", f"Global Score: {top_pair['TOPSIS_Score']:.4f}")

col1, col2 = st.columns(2)
with col1:
    st.markdown(
        """
        <div class="bp-card">
            <div class="bp-badge">MODULE 01</div>
            <h3 style="margin:0.6rem 0 0.4rem 0;color:#12345B;">🔮 New Partnership Evaluation</h3>
            <p style="color:#647A96;font-size:0.92rem;">
            Enter 16 performance criteria (or upload CSV/Excel) for a new/unseen batting pair to immediately predict:
            </p>
            <ul style="color:#12345B;font-size:0.9rem;">
                <li><strong>Predicted Batting Archetype</strong> (Trained Hybrid K-Means)</li>
                <li><strong>Global EWM-TOPSIS Score & Rank</strong> (out of 180)</li>
                <li><strong>Intra-Cluster Rank & Local Score</strong> (within the predicted role)</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        """
        <div class="bp-card">
            <div class="bp-badge">MODULE 02</div>
            <h3 style="margin:0.6rem 0 0.4rem 0;color:#12345B;">🔍 Similar Partnership Finder</h3>
            <p style="color:#647A96;font-size:0.92rem;">
            Compare any new or reference partnership against the 179 historical pairs in standardized feature space:
            </p>
            <ul style="color:#12345B;font-size:0.9rem;">
                <li><strong>Top 5 Closest Partnerships</strong> with documented Similarity (%)</li>
                <li><strong>All Clusters</strong> vs <strong>Same Cluster</strong> search modes</li>
                <li><strong>Global & Intra-Cluster Ranks</strong> of each matched pair</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
