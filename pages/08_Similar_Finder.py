import streamlit as st
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config
from backend.preprocessing import prepare_input_vector
from backend.clustering import predict_archetype
from backend.similarity import find_similar_partnerships

st.set_page_config(page_title="08 | Similar Partnership Finder", page_icon="🔍", layout="wide")
apply_bluepulse_theme()

render_page_header(
    "08. Similar Partnership Finder",
    "Discover the Top 5 closest existing batting partnerships in standardized 16-feature space.",
    badge="INTERACTIVE DECISION SUPPORT",
)

df = load_dataset()
cfg = load_config()
cluster_features = cfg.get(
    "cluster_features",
    [
        "Avg_Runs_Per_Partnership", "Pair_SR", "Boundary_Runs_Pct", "Fifty_Plus_Rate_Pct",
        "Pct_TopOrder", "Pct_MiddleOrder", "Pct_vs_Top8", "SR_Inn1", "SR_Inn2_Chase",
        "SR_Home", "SR_Away", "SR_Neutral", "Pct_Knockout_Partnerships", "Pct_Tournament",
        "Pct_RunOut", "Pct_BowlerBeat",
    ],
)

st.markdown(
    """
    <div class="bp-card">
        <div class="bp-kpi-label">Similarity Formula (Documented)</div>
        <p style="margin:0.25rem 0 0 0;">
        Computed in Z-score standardized 16-feature space using Euclidean Distance <em>d</em>:
        <code>Similarity (%) = (1 / (1 + d)) × 100</code>.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

mode = st.radio("Search Mode", ["All Clusters", "Same Cluster"], horizontal=True, help="All Clusters searches across all 4 archetypes; Same Cluster restricts search to the predicted archetype.")

source_opt = st.selectbox("Select Reference Input", ["Custom Criteria Input", "Pick an Existing Partnership as Reference"])
if source_opt == "Pick an Existing Partnership as Reference":
    ref_pair = st.selectbox("Reference Partnership", df["Pair"].tolist())
    ref_row = df[df["Pair"] == ref_pair].iloc[0]
    query_df = prepare_input_vector(ref_row.to_dict(), cluster_features)
else:
    defaults = df[cluster_features].median().to_dict()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        defaults["Avg_Runs_Per_Partnership"] = st.number_input("Avg Runs / Partnership", 0.0, 100.0, float(round(defaults["Avg_Runs_Per_Partnership"], 1)))
        defaults["Pair_SR"] = st.number_input("Pair Strike Rate", 0.0, 250.0, float(round(defaults["Pair_SR"], 1)))
    with c2:
        defaults["Boundary_Runs_Pct"] = st.number_input("Boundary Runs %", 0.0, 100.0, float(round(defaults["Boundary_Runs_Pct"], 1)))
        defaults["Fifty_Plus_Rate_Pct"] = st.number_input("Fifty-Plus Rate %", 0.0, 100.0, float(round(defaults["Fifty_Plus_Rate_Pct"], 1)))
    with c3:
        defaults["Pct_TopOrder"] = st.number_input("Top-Order %", 0.0, 100.0, float(round(defaults["Pct_TopOrder"], 1)))
        defaults["Pct_MiddleOrder"] = st.number_input("Middle-Order %", 0.0, 100.0, float(round(defaults["Pct_MiddleOrder"], 1)))
    with c4:
        defaults["Pct_vs_Top8"] = st.number_input("Matches vs Top-8 %", 0.0, 100.0, float(round(defaults["Pct_vs_Top8"], 1)))
        defaults["Pct_RunOut"] = st.number_input("Run-Out %", 0.0, 100.0, float(round(defaults["Pct_RunOut"], 1)))
    query_df = prepare_input_vector(defaults, cluster_features)

if st.button("Find Top 5 Similar Partnerships"):
    _, pred_arch = predict_archetype(query_df, cluster_features, cfg["archetype_names"])
    res_df = find_similar_partnerships(df, query_df, cluster_features, mode=mode, target_archetype=pred_arch, top_k=5)

    k1, k2 = st.columns(2)
    with k1:
        render_kpi_card("Query Predicted Archetype", pred_arch.split(":")[0], pred_arch.split(":")[-1].strip())
    with k2:
        render_kpi_card("Search Mode Applied", mode, f"Top Match: {res_df.iloc[0]['Pair']} ({res_df.iloc[0]['Similarity_Pct']}%)")

    st.markdown("### Top 5 Similar Partnerships")
    st.dataframe(
        res_df.rename(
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
