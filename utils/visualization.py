import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

ARCHETYPE_PALETTE = {
    "Archetype 1: Elite High-Impact Accelerators": "#1769C2",
    "Archetype 2: Middle-Order Crisis Attackers & Finishers": "#0EA5E9",
    "Archetype 3: Top-Order Anchors & Foundation Builders": "#14B8A6",
    "Archetype 4: Low-Contribution / Tail Stalls": "#64748B",
}


def style_plotly(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#12345B", family="Inter")),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#12345B", family="Inter"),
        margin=dict(l=30, r=20, t=50, b=30),
        legend=dict(bgcolor="rgba(255,255,255,0.85)", bordercolor="#D8E7F7", borderwidth=1),
    )
    fig.update_xaxes(gridcolor="#EEF4FC", linecolor="#D8E7F7")
    fig.update_yaxes(gridcolor="#EEF4FC", linecolor="#D8E7F7")
    return fig


def cluster_distribution_chart(df: pd.DataFrame, col: str = "Final_Archetype"):
    counts = df[col].value_counts().reset_index()
    counts.columns = ["Archetype", "Count"]
    fig = px.bar(
        counts,
        x="Count",
        y="Archetype",
        orientation="h",
        color="Archetype",
        color_discrete_map=ARCHETYPE_PALETTE,
        text="Count",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(showlegend=False)
    return style_plotly(fig, "Partnership Distribution Across 4 Archetypes")


def global_ranking_overview_chart(df: pd.DataFrame, top_n: int = 10):
    top_df = df.sort_values("Overall_Rank").head(top_n).sort_values("TOPSIS_Score", ascending=True)
    fig = px.bar(
        top_df,
        x="TOPSIS_Score",
        y="Pair",
        orientation="h",
        color="Final_Archetype",
        color_discrete_map=ARCHETYPE_PALETTE,
        text=top_df["TOPSIS_Score"].round(3),
    )
    fig.update_traces(textposition="outside")
    return style_plotly(fig, f"Top {top_n} Global EWM-TOPSIS Batting Partnerships")
