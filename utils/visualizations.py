"""Interactive Plotly visualizations for SkillMap.

Uses a cohesive warm-neutral and emerald/teal color palette inspired by modern
BI platforms (Power BI / Tableau) with clear titles, axis labels, legends,
tooltips, and clean spacing.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.analysis import SKILL_SHORT_LABELS
from utils.data_loader import RATING_COLUMNS

# Palette: Burgundy + Blush | Minimal & Premium
PALETTE_TEAL = [
    "#632C43",  # Primary Burgundy
    "#A64D68",  # Rose
    "#C77C91",  # Soft Rose
    "#E8B9C6",  # Blush
    "#D9AE75",  # Champagne Accent
    "#806D73",  # Muted Text
]

COLOR_PRIMARY = "#632C43"
COLOR_SECONDARY = "#A64D68"
COLOR_AMBER = "#D9AE75"
COLOR_TEXT = "#35242B"
COLOR_GRID = "#F2E7EA"
COLOR_BG = "#FFFFFF"


def _apply_bi_layout(fig: go.Figure, title: str, height: int = 380) -> go.Figure:
    """Apply consistent BI dashboard typography, margins, and grid styling."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=COLOR_TEXT), x=0.01, xanchor="left"),
        height=height,
        paper_bgcolor=COLOR_BG,
        plot_bgcolor=COLOR_BG,
        font=dict(family="sans-serif", size=12, color=COLOR_TEXT),
        margin=dict(l=30, r=25, t=58, b=35),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0.8)",
        ),
        hoverlabel=dict(bgcolor="#1C1917", font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor=COLOR_GRID, tickfont=dict(color="#44403C"))
    fig.update_yaxes(gridcolor=COLOR_GRID, linecolor=COLOR_GRID, tickfont=dict(color="#44403C"))
    return fig


def plot_skill_distribution_box(df: pd.DataFrame) -> go.Figure:
    """Interactive box + point distribution of student skill ratings (1-5)."""
    melted = df.melt(
        id_vars=["Name", "Career Interest"],
        value_vars=RATING_COLUMNS,
        var_name="Skill Column",
        value_name="Rating",
    )
    melted["Skill"] = melted["Skill Column"].map(SKILL_SHORT_LABELS)

    fig = px.box(
        melted,
        x="Skill",
        y="Rating",
        color="Skill",
        points="all",
        hover_data={"Name": True, "Career Interest": True, "Rating": True, "Skill": False},
        color_discrete_sequence=PALETTE_TEAL,
    )
    fig.update_traces(jitter=0.25, marker=dict(size=8, opacity=0.85))
    fig.update_yaxes(title="Survey Rating (1–5)", range=[0.5, 5.5], dtick=1)
    fig.update_xaxes(title="Evaluated Skill")
    fig.update_layout(showlegend=False)
    return _apply_bi_layout(fig, "Overall Skill Rating Distribution Across Students", height=400)


def plot_skill_ranking_bar(skill_summary: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart ranking evaluated skills by average rating."""
    plot_df = skill_summary.sort_values(by="Mean Rating", ascending=True)
    fig = px.bar(
        plot_df,
        x="Mean Rating",
        y="Skill",
        orientation="h",
        color="Category",
        text="Mean Rating",
        hover_data={
            "Median Rating": True,
            "Proficient Students (>=3)": True,
            "Proficiency Rate (%)": True,
        },
        color_discrete_map={"Technical": COLOR_PRIMARY, "Non-Technical": COLOR_AMBER},
    )
    fig.update_traces(texttemplate="%{text:.2f} / 5", textposition="outside")
    fig.update_xaxes(title="Average Rating (1–5 Scale)", range=[0, 5.8], showgrid=True, gridcolor=COLOR_GRID)
    fig.update_yaxes(title="", showgrid=False)
    return _apply_bi_layout(fig, "Skill Popularity & Average Proficiency Ranking", height=360)


def plot_tool_popularity_bar(tool_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart showing student adoption for Tools Known."""
    plot_df = tool_df.sort_values(by=["Students", "Tool"], ascending=[True, False])
    fig = px.bar(
        plot_df,
        x="Students",
        y="Tool",
        orientation="h",
        color="Category",
        text="Students",
        hover_data={"Share (%)": True, "Category": True},
        color_discrete_map={
            "Programming & Query": COLOR_PRIMARY,
            "BI & Spreadsheets": COLOR_SECONDARY,
            "Web Technologies": COLOR_AMBER,
            "Other Tool": "#64748B",
        },
    )
    max_val = int(plot_df["Students"].max()) if not plot_df.empty else 5
    fig.update_traces(texttemplate="%{text} student(s)", textposition="outside")
    fig.update_xaxes(title="Number of Students", range=[0, max_val + 1.2], dtick=1, showgrid=True, gridcolor=COLOR_GRID)
    fig.update_yaxes(title="", showgrid=False)
    return _apply_bi_layout(fig, "Most Demanded Tools & Technologies (Tools Known)", height=380)


def plot_donut_chart(
    names: list[str],
    values: list[int | float],
    title: str,
    colors: list[str] | None = None,
    height: int = 350,
) -> go.Figure:
    """Create a clean BI donut chart with percentage and count tooltips."""
    fig = go.Figure(
        data=[
            go.Pie(
                labels=names,
                values=values,
                hole=0.56,
                marker=dict(colors=colors or PALETTE_TEAL, line=dict(color="#FFFFFF", width=2)),
                textinfo="label+percent",
                hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    fig = _apply_bi_layout(fig, title, height=height)
    fig.update_layout(showlegend=True)
    return fig


def plot_rating_histogram(df: pd.DataFrame, selected_skills: list[str] | None = None) -> go.Figure:
    """Histogram of numerical skill ratings across selected skills."""
    cols = selected_skills or RATING_COLUMNS
    melted = df.melt(
        id_vars=["Name"],
        value_vars=cols,
        var_name="Skill Column",
        value_name="Rating",
    )
    melted["Skill"] = melted["Skill Column"].map(SKILL_SHORT_LABELS)

    fig = px.histogram(
        melted,
        x="Rating",
        color="Skill",
        barmode="group",
        nbins=5,
        color_discrete_sequence=PALETTE_TEAL,
    )
    fig.update_xaxes(title="Rating Value (1–5)", dtick=1, range=[0.5, 5.5])
    fig.update_yaxes(title="Number of Student Ratings", dtick=1)
    return _apply_bi_layout(fig, "Frequency Distribution of Numerical Skill Ratings", height=370)


def plot_language_comparison(lang_df: pd.DataFrame) -> go.Figure:
    """Grouped bar comparison of Programming & Web languages/technologies."""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Listed in Tools Known (Students)",
            x=lang_df["Language / Tech"],
            y=lang_df["Listed in Tools Known"],
            marker_color=COLOR_PRIMARY,
            text=lang_df["Listed in Tools Known"],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Students listing tool: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Rated >= 3/5 (Students)",
            x=lang_df["Language / Tech"],
            y=lang_df["Rated >= 3 Count"].fillna(0),
            marker_color=COLOR_AMBER,
            text=[
                f"{int(v)}" if pd.notna(v) else "N/A"
                for v in lang_df["Rated >= 3 Count"]
            ],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Rated >= 3/5: %{text}<extra></extra>",
        )
    )
    max_y = max(
        int(lang_df["Listed in Tools Known"].max()) if not lang_df.empty else 3,
        int(lang_df["Rated >= 3 Count"].fillna(0).max()) if not lang_df.empty else 3,
    )
    fig.update_layout(barmode="group")
    fig.update_xaxes(title="Language / Technology")
    fig.update_yaxes(title="Student Count", range=[0, max_y + 1.2], dtick=1)
    return _apply_bi_layout(fig, "Programming & Web Technology Comparison", height=380)


def plot_tech_vs_nontech_bar(df: pd.DataFrame) -> go.Figure:
    """Compare each student's Technical Average Rating vs Communication Rating."""
    plot_df = df.sort_values(by="Tech Avg Rating", ascending=False)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Technical Avg (Python, SQL, Excel, Power BI)",
            x=plot_df["Name"],
            y=plot_df["Tech Avg Rating"],
            marker_color=COLOR_PRIMARY,
            text=plot_df["Tech Avg Rating"].round(2),
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Non-Technical (Communication)",
            x=plot_df["Name"],
            y=plot_df["Communication Rating"],
            marker_color=COLOR_AMBER,
            text=plot_df["Communication Rating"],
            textposition="outside",
        )
    )
    fig.update_layout(barmode="group")
    fig.update_xaxes(title="Student")
    fig.update_yaxes(title="Average Rating (1–5)", range=[0, 5.8], dtick=1)
    return _apply_bi_layout(fig, "Technical vs Non-Technical (Communication) Rating by Student", height=380)


def plot_career_skill_comparison(career_summary: pd.DataFrame) -> go.Figure:
    """Stacked bar chart comparing average skill ratings across career paths."""
    skill_names = [SKILL_SHORT_LABELS[c] for c in RATING_COLUMNS]
    melted = career_summary.melt(
        id_vars=["Career Interest", "Students"],
        value_vars=skill_names,
        var_name="Skill",
        value_name="Average Rating",
    )
    fig = px.bar(
        melted,
        x="Career Interest",
        y="Average Rating",
        color="Skill",
        barmode="stack",
        text="Average Rating",
        hover_data={"Students": True},
        color_discrete_sequence=PALETTE_TEAL,
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="inside")
    fig.update_xaxes(title="Career Interest")
    fig.update_yaxes(title="Cumulative Average Skill Score (Sum of 5 Skills)")
    return _apply_bi_layout(fig, "Career-Wise Skill Profile Comparison (Stacked Averages)", height=400)


def plot_career_readiness_stacked(df: pd.DataFrame) -> go.Figure:
    """Stacked bar chart showing student readiness status counts per career."""
    grouped = df.groupby(["Career Interest", "Readiness Status"]).size().reset_index(name="Students")
    fig = px.bar(
        grouped,
        x="Career Interest",
        y="Students",
        color="Readiness Status",
        barmode="stack",
        text="Students",
        color_discrete_map={
            "Ready": "#0F766E",
            "Developing": "#D97706",
            "Needs Foundation": "#DC2626",
            "General Profile": "#64748B",
        },
    )
    fig.update_traces(textposition="inside")
    fig.update_xaxes(title="Career Interest")
    fig.update_yaxes(title="Number of Students", dtick=1)
    return _apply_bi_layout(fig, "Career Readiness Breakdown by Target Role", height=360)


def plot_student_skill_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap of student skill ratings (Students vs Skills)."""
    heat_df = df.set_index("Name")[RATING_COLUMNS].copy()
    heat_df.columns = [SKILL_SHORT_LABELS[c] for c in heat_df.columns]

    fig = px.imshow(
        heat_df,
        text_auto=True,
        aspect="auto",
        color_continuous_scale=["#FEF3C7", "#99F6E4", "#0D9488", "#0F766E"],
        zmin=1,
        zmax=5,
        labels=dict(x="Skill", y="Student", color="Rating (1–5)"),
    )
    fig.update_xaxes(title="Evaluated Skill", side="bottom")
    fig.update_yaxes(title="Student")
    return _apply_bi_layout(fig, "Student Skill Rating Comparison Heatmap (1–5 Scale)", height=380)


def plot_tech_vs_comm_scatter(df: pd.DataFrame) -> go.Figure:
    """Scatter plot showing Technical Average vs Communication Rating."""
    fig = px.scatter(
        df,
        x="Tech Avg Rating",
        y="Communication Rating",
        color="Career Interest",
        size="Tool Count",
        text="Name",
        hover_data={
            "Tools Known": True,
            "Readiness Score (%)": True,
            "Skill Gap": True,
        },
        color_discrete_sequence=[COLOR_PRIMARY, COLOR_AMBER, "#0EA5E9"],
    )
    fig.update_traces(textposition="top center", marker=dict(line=dict(width=1.5, color="#FFFFFF")))
    fig.update_xaxes(title="Average Technical Rating (Python, SQL, Excel, Power BI)", range=[1, 5.2], showgrid=True, gridcolor=COLOR_GRID)
    fig.update_yaxes(title="Communication Rating (1–5)", range=[1, 5.6], dtick=1)
    return _apply_bi_layout(fig, "Technical Proficiency vs Communication Rating", height=390)


def plot_student_radar(student_row: pd.Series, cohort_df: pd.DataFrame) -> go.Figure:
    """Radar chart comparing an individual student's ratings against the cohort average."""
    categories = [SKILL_SHORT_LABELS[c] for c in RATING_COLUMNS]
    student_vals = [float(student_row[c]) for c in RATING_COLUMNS]
    cohort_vals = [round(float(cohort_df[c].mean()), 2) for c in RATING_COLUMNS]

    # Close the polygon cleanly
    cats_closed = [*categories, categories[0]]
    student_closed = [*student_vals, student_vals[0]]
    cohort_closed = [*cohort_vals, cohort_vals[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=cohort_closed,
            theta=cats_closed,
            fill="toself",
            name="Cohort Average",
            line=dict(color="#78716C", dash="dot", width=2),
            fillcolor="rgba(120, 113, 108, 0.14)",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=student_closed,
            theta=cats_closed,
            fill="toself",
            name=str(student_row["Name"]),
            line=dict(color=COLOR_PRIMARY, width=2.5),
            fillcolor="rgba(15, 118, 110, 0.25)",
        )
    )
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 5], tickvals=[1, 2, 3, 4, 5]),
            bgcolor="#FAF8F5",
        )
    )
    return _apply_bi_layout(fig, f"{student_row['Name']}'s Skill Profile vs Cohort Average", height=400)


def plot_student_skill_bars(student_row: pd.Series) -> go.Figure:
    """Horizontal bar chart of an individual student's skill ratings (inspired by Cell 8)."""
    skill_pairs = [
        (SKILL_SHORT_LABELS[c], int(student_row[c]), "Technical" if c != "Communication Rating" else "Non-Technical")
        for c in RATING_COLUMNS
    ]
    bar_df = pd.DataFrame(skill_pairs, columns=["Skill", "Rating", "Category"]).sort_values(by="Rating", ascending=True)

    fig = px.bar(
        bar_df,
        x="Rating",
        y="Skill",
        orientation="h",
        color="Category",
        text="Rating",
        color_discrete_map={"Technical": COLOR_PRIMARY, "Non-Technical": COLOR_AMBER},
    )
    fig.add_vline(x=3, line_dash="dash", line_color="#78716C", annotation_text="Target (3/5)", annotation_position="top right")
    fig.update_traces(texttemplate="%{text} / 5", textposition="outside")
    fig.update_xaxes(title="Rating (1–5 Scale)", range=[0, 5.7], dtick=1, showgrid=True, gridcolor=COLOR_GRID)
    fig.update_yaxes(title="", showgrid=False)
    return _apply_bi_layout(fig, f"{student_row['Name']}'s Skill Ratings Breakdown", height=360)
