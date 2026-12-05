import streamlit as st
import pandas as pd
from utils.styling import apply_bluepulse_theme, render_page_header, render_kpi_card
from utils.helpers import load_dataset, load_config
from backend.preprocessing import validate_dataset

st.set_page_config(page_title="02 | Dataset Explorer", page_icon="📂", layout="wide")
apply_bluepulse_theme()

render_page_header(
    "02. Dataset Explorer",
    "Explore, search, sort, filter, validate, and download the 179-partnership research dataset without altering the original data.",
    badge="DATA MANAGEMENT",
)

orig_df = load_dataset()
cfg = load_config()
criteria_16 = cfg["criteria_16"]

uploaded = st.file_uploader("Upload Custom CSV / Excel Dataset (optional — original research dataset is preserved)", type=["csv", "xlsx"])
if uploaded is not None:
    df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
    st.success(f"Loaded uploaded file: {uploaded.name} ({len(df)} rows)")
else:
    df = orig_df.copy()

val = validate_dataset(df, criteria_16)
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Total Records", f"{val['row_count']}", "Batting partnerships")
with k2:
    render_kpi_card("Missing Values", f"{val['missing_values']}", "Across 16 criteria")
with k3:
    render_kpi_card("Duplicate Rows", f"{val['duplicate_rows']}", f"Duplicate pairs: {val['duplicate_pairs']}")
with k4:
    render_kpi_card("Schema Status", "Valid" if val["valid_schema"] else "Incomplete", "16 criteria check")

f1, f2, f3 = st.columns([2, 2, 1.5])
with f1:
    search_q = st.text_input("Search Partnership Name", placeholder="e.g., Nissanka, Mendis, Shanaka")
with f2:
    arch_opts = ["All Archetypes"] + sorted(df["Final_Archetype"].dropna().unique().tolist()) if "Final_Archetype" in df.columns else ["All Archetypes"]
    sel_arch = st.selectbox("Filter by Archetype", arch_opts)
with f3:
    sort_col = st.selectbox("Sort by Criterion", ["Overall_Rank"] + criteria_16 if "Overall_Rank" in df.columns else criteria_16)

view_df = df.copy()
if search_q and "Pair" in view_df.columns:
    view_df = view_df[view_df["Pair"].str.contains(search_q, case=False, na=False)]
if sel_arch != "All Archetypes" and "Final_Archetype" in view_df.columns:
    view_df = view_df[view_df["Final_Archetype"] == sel_arch]
view_df = view_df.sort_values(sort_col, ascending=(sort_col == "Overall_Rank")).reset_index(drop=True)

display_cols = ["Pair"] + (["Final_Archetype", "Overall_Rank", "TOPSIS_Score"] if "Final_Archetype" in view_df.columns else []) + criteria_16
st.dataframe(view_df[[c for c in display_cols if c in view_df.columns]], use_container_width=True, height=380)

c_dl, c_ind = st.columns([1, 2])
with c_dl:
    st.download_button(
        "Download Filtered Dataset (CSV)",
        data=view_df.to_csv(index=False).encode("utf-8"),
        file_name="batting_partnerships_filtered.csv",
        mime="text/csv",
    )
with c_ind:
    if len(view_df) > 0 and "Pair" in view_df.columns:
        chosen_pair = st.selectbox("Inspect Individual Partnership Statistics", view_df["Pair"].tolist())
        pair_row = view_df[view_df["Pair"] == chosen_pair].iloc[0]
        st.json({c: round(float(pair_row[c]), 2) for c in criteria_16 if c in pair_row})
