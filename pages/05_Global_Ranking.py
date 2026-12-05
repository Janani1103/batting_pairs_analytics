import streamlit as st
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, get_figure_path

st.set_page_config(page_title="05 | Global Ranking", page_icon="🏆", layout="wide")
apply_bluepulse_theme()

render_page_header(
    "05. Global EWM-TOPSIS Ranking (#1 – #179)",
    "Complete overall performance evaluation across all 179 Sri Lankan T20I batting partnerships.",
    badge="GLOBAL RANKING",
)

df = load_dataset().sort_values("Overall_Rank").reset_index(drop=True)
top_row = df.iloc[0]
bot_row = df.iloc[-1]

k1, k2, k3 = st.columns(3)
with k1:
    render_kpi_card("Highest-Ranked Partnership (#1)", top_row["Pair"], f"Score: {top_row['TOPSIS_Score']:.4f}")
with k2:
    render_kpi_card("Lowest-Ranked Partnership (#179)", bot_row["Pair"], f"Score: {bot_row['TOPSIS_Score']:.4f}")
with k3:
    render_kpi_card("Mean Global TOPSIS Score", f"{df['TOPSIS_Score'].mean():.4f}", f"Median: {df['TOPSIS_Score'].median():.4f}")

f1, f2, f3 = st.columns([2, 2, 1.5])
with f1:
    q = st.text_input("Search Partnership", placeholder="Type player or pair name...")
with f2:
    arch = st.selectbox("Filter by Archetype", ["All"] + sorted(df["Final_Archetype"].unique().tolist()))
with f3:
    order = st.selectbox("Sort Order", ["Highest Score First", "Lowest Score First"])

view = df.copy()
if q:
    view = view[view["Pair"].str.contains(q, case=False, na=False)]
if arch != "All":
    view = view[view["Final_Archetype"] == arch]
view = view.sort_values("TOPSIS_Score", ascending=(order == "Lowest Score First")).reset_index(drop=True)

table_cols = [
    "Overall_Rank",
    "Pair",
    "TOPSIS_Score",
    "Final_Archetype",
    "N_Partnerships",
    "Total_Runs",
    "Avg_Runs_Per_Partnership",
    "Pair_SR",
]
st.dataframe(
    view[table_cols].rename(columns={"Overall_Rank": "Rank", "Pair": "Partnership", "TOPSIS_Score": "Score"}),
    use_container_width=True,
    height=420,
)

st.image(get_figure_path("topsis_top20_overall_leaderboard.png"), caption="Top 20 Global EWM-TOPSIS Overall Leaderboard", use_container_width=True)

if len(view) > 0:
    st.markdown("### Individual Ranking Details")
    sel_pair = st.selectbox("Select Partnership for Detailed Breakdown", view["Pair"].tolist())
    r = view[view["Pair"] == sel_pair].iloc[0]
    d1, d2, d3, d4 = st.columns(4)
    with d1:
        render_kpi_card("Global Rank", f"#{int(r['Overall_Rank'])} / 179", f"Score: {r['TOPSIS_Score']:.4f}")
    with d2:
        render_kpi_card("Archetype", r["Final_Archetype"].split(":")[0], r["Final_Archetype"].split(":")[-1].strip())
    with d3:
        render_kpi_card("Intra-Cluster Rank", f"#{int(r['Step2_Local_Cluster_Rank'])}", f"Local Score: {r['Step2_Local_TOPSIS_Score']:.4f}")
    with d4:
        render_kpi_card("Volume & Tempo", f"{int(r['Total_Runs'])} Runs", f"Avg {r['Avg_Runs_Per_Partnership']:.1f} | SR {r['Pair_SR']:.1f}")
