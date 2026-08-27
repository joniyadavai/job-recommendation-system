"""
components/charts.py
Interactive Plotly Visualizations: Horizontal Match Comparison, Radar Factor Breakdown,
and Skill Gap Distribution Charts.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict, Any


def create_horizontal_match_bar_chart(sorted_results: List[Dict[str, Any]]) -> go.Figure:
    """
    Creates a themed Plotly horizontal bar chart ranking job roles.
    """
    chart_df = pd.DataFrame(sorted_results)

    hover_texts = [
        f"<b>{r['title']}</b> ({r.get('category', 'General')})<br>" +
        f"• <b>Overall Match:</b> {r['hybrid_score']}%<br>" +
        f"• <b>Semantic Score:</b> {r['semantic_score']}%<br>" +
        f"• <b>Skill Score:</b> {r['skill_score']}%<br>" +
        f"• <b>Experience Score:</b> {r.get('experience_score', 100)}%<br>" +
        f"• <b>Seniority Score:</b> {r.get('seniority_score', 100)}%<br>" +
        f"• <b>Matched Req. Skills:</b> {len(r.get('matched_required', []))}/{r.get('required_count', 0)}"
        for r in sorted_results
    ]
    chart_df["hover_info"] = hover_texts

    fig = px.bar(
        chart_df.sort_values("hybrid_score", ascending=True),
        x="hybrid_score",
        y="title",
        orientation='h',
        color="hybrid_score",
        color_continuous_scale=[
            [0.0, "#0f766e"],
            [0.5, "#0284c7"],
            [1.0, "#10b981"]
        ],
        text="hybrid_score",
        labels={"hybrid_score": "Compatibility Match Score (%)", "title": "Job Role"},
        height=max(450, len(sorted_results) * 38)
    )

    fig.update_traces(
        texttemplate='%{text:.1f}%',
        textposition='outside',
        hovertemplate='%{customdata}<extra></extra>',
        customdata=chart_df.sort_values("hybrid_score", ascending=True)["hover_info"],
        marker=dict(line=dict(width=1, color='rgba(255,255,255,0.2)'))
    )

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            range=[0, 105],
            gridcolor='rgba(148, 163, 184, 0.15)',
            zeroline=False,
            title_font=dict(size=12, color='#94a3b8'),
            tickfont=dict(color='#94a3b8')
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0)',
            tickfont=dict(size=12, color='#f1f5f9')
        ),
        coloraxis_showscale=False,
        margin=dict(l=10, r=20, t=10, b=10)
    )

    return fig


def create_radar_score_breakdown_chart(job_match: Dict[str, Any]) -> go.Figure:
    """
    Creates a radar chart displaying the 4-factor scoring breakdown for a specific job match.
    """
    categories = ['Semantic SBERT', 'Weighted Skills', 'Experience (Years)', 'Seniority Level']
    scores = [
        job_match.get("semantic_score", 0.0),
        job_match.get("skill_score", 0.0),
        job_match.get("experience_score", 0.0),
        job_match.get("seniority_score", 0.0)
    ]

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=scores + [scores[0]],  # Close polygon
        theta=categories + [categories[0]],
        fill='toself',
        fillcolor='rgba(56, 189, 248, 0.25)',
        line=dict(color='#38bdf8', width=2),
        name=job_match.get("title", "Role Match")
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=10, color='#94a3b8'),
                gridcolor='rgba(148, 163, 184, 0.2)'
            ),
            angularaxis=dict(
                tickfont=dict(size=11, color='#f8fafc'),
                gridcolor='rgba(148, 163, 184, 0.2)'
            ),
            bgcolor='rgba(0,0,0,0)'
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        height=320,
        margin=dict(l=30, r=30, t=30, b=30)
    )

    return fig


def create_skills_gap_distribution_chart(recommendations: List[Dict[str, Any]]) -> go.Figure:
    """
    Creates a bar chart illustrating top missing skills across all matching roles.
    """
    if not recommendations:
        return go.Figure()

    top_recs = recommendations[:10]
    df = pd.DataFrame(top_recs)

    fig = px.bar(
        df,
        x="skill",
        y="count",
        color="category",
        text="count",
        labels={"skill": "Missing Skill", "count": "Required Across N Roles", "category": "Skill Category"},
        height=320
    )

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            gridcolor='rgba(0,0,0,0)',
            tickfont=dict(size=11, color='#cbd5e1'),
            title_font=dict(size=12, color='#94a3b8')
        ),
        yaxis=dict(
            gridcolor='rgba(148, 163, 184, 0.15)',
            tickfont=dict(color='#94a3b8'),
            title_font=dict(size=12, color='#94a3b8')
        ),
        legend=dict(
            font=dict(color='#cbd5e1'),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        margin=dict(l=10, r=10, t=20, b=10)
    )

    return fig
