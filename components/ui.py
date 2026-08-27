"""
components/ui.py
Glassmorphic Design System, Theme Tokens, Layout Containers, and Accessible Badges.
"""

import streamlit as st
from components.animations import ANIMATION_CSS

THEME_CSS = """
<style>
/* Modern Typography */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Main Container */
.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 4.5rem;
    max-width: 1400px;
}

/* Premium Buttons Styling */
div.stButton > button {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
    color: #f8fafc !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    padding: 10px 20px !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
}

div.stButton > button:hover {
    transform: translateY(-2px) scale(1.02) !important;
    border-color: rgba(56, 189, 248, 0.5) !important;
    box-shadow: 0 8px 20px rgba(56, 189, 248, 0.2) !important;
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%) !important;
}

div.stButton > button:active {
    transform: translateY(0) scale(0.98) !important;
}

/* Primary/Action buttons */
div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #0284c7 0%, #0369a1 100%) !important;
    border: 1px solid rgba(56, 189, 248, 0.4) !important;
}

div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(90deg, #0369a1 0%, #0284c7 100%) !important;
    box-shadow: 0 8px 24px rgba(2, 132, 199, 0.35) !important;
}

/* Disabled State Styling */
div.stButton > button:disabled {
    opacity: 0.5 !important;
    transform: none !important;
    box-shadow: none !important;
    cursor: not-allowed !important;
}

/* File Uploader Style */
[data-testid="stFileUploader"] {
    background: rgba(15, 23, 42, 0.45) !important;
    border: 2px dashed rgba(56, 189, 248, 0.35) !important;
    border-radius: 14px !important;
    padding: 24px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 6px 18px rgba(0,0,0,0.15) !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: rgba(56, 189, 248, 0.75) !important;
    background: rgba(15, 23, 42, 0.65) !important;
}

/* Hero Header */
.hero-header {
    background: linear-gradient(135deg, #090d16 0%, #0f172a 50%, #1e293b 100%);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 24px 32px;
    margin-bottom: 24px;
    box-shadow: 0 12px 30px -5px rgba(0, 0, 0, 0.35);
    color: #ffffff;
    position: relative;
    overflow: hidden;
}

.hero-header h1 {
    font-size: 2.2rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin-bottom: 8px;
    background: linear-gradient(90deg, #38bdf8 0%, #818cf8 50%, #34d399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-header p {
    color: #94a3b8;
    font-size: 1.02rem;
    margin: 0;
    line-height: 1.5;
    max-width: 900px;
}

.header-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.15);
    color: #38bdf8;
    border: 1px solid rgba(56, 189, 248, 0.3);
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 700;
    margin-bottom: 12px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* Top Match Hero Card */
.top-match-hero {
    background: linear-gradient(135deg, #070d1e 0%, #0f2347 50%, #172554 100%);
    border: 2px solid #3b82f6;
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 28px;
    box-shadow: 0 15px 35px -5px rgba(59, 130, 246, 0.35);
    color: #ffffff;
    position: relative;
    overflow: hidden;
}

.top-match-badge {
    background: linear-gradient(90deg, #f59e0b, #d97706);
    color: #ffffff;
    font-weight: 800;
    font-size: 0.82rem;
    padding: 5px 14px;
    border-radius: 9999px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 14px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.top-match-score {
    font-size: 3rem;
    font-weight: 800;
    color: #38bdf8;
    line-height: 1;
    margin: 0;
}

/* Job Cards */
.job-card {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 18px;
    box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.2);
    backdrop-filter: blur(10px);
}

.job-card-title {
    font-size: 1.28rem;
    font-weight: 700;
    margin-bottom: 4px;
    color: #f8fafc;
}

.job-card-category {
    font-size: 0.82rem;
    color: #94a3b8;
    margin-bottom: 12px;
    font-weight: 500;
}

/* Metric Pills */
.metric-pill {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 0.78rem;
    font-weight: 600;
    background: rgba(148, 163, 184, 0.12);
    color: #cbd5e1;
    margin-right: 6px;
    margin-bottom: 6px;
    border: 1px solid rgba(148, 163, 184, 0.1);
}

/* Skill Tags / Chips */
.skill-chip {
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 0.76rem;
    font-weight: 600;
    margin: 3px;
    line-height: 1.2;
}

.skill-chip.matched {
    background: rgba(16, 185, 129, 0.16);
    color: #10b981;
    border: 1px solid rgba(16, 185, 129, 0.35);
}

.skill-chip.missing {
    background: rgba(239, 68, 68, 0.12);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.25);
}

.skill-chip.preferred {
    background: rgba(245, 158, 11, 0.14);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.3);
}

.skill-chip.resume {
    background: rgba(14, 165, 233, 0.15);
    color: #38bdf8;
    border: 1px solid rgba(14, 165, 233, 0.3);
}

/* Section Box */
.section-box {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 18px;
}

.section-box-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: #38bdf8;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Progress bar inside cards */
.match-bar-bg {
    width: 100%;
    height: 9px;
    background: rgba(148, 163, 184, 0.15);
    border-radius: 9999px;
    overflow: hidden;
    margin: 10px 0 14px 0;
}

.match-bar-fill {
    height: 100%;
    border-radius: 9999px;
    background: linear-gradient(90deg, #0ea5e9, #10b981);
}
</style>
"""


def apply_custom_theme():
    """Injects comprehensive theme styles and animations into Streamlit page."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)
    st.markdown(ANIMATION_CSS, unsafe_allow_html=True)


def render_hero_banner():
    """Renders main hero top banner."""
    st.markdown("""
    <div class="hero-header">
        <div class="header-badge">✨ Multi-Factor AI Career Intelligence Platform</div>
        <h1>AI Job Recommendation & Skill Gap Analysis</h1>
        <p>Precision-rank job matches using hybrid neural embeddings, weighted skill importance, experience & seniority compatibility, and explainable LLM career guidance.</p>
    </div>
    """, unsafe_allow_html=True)


def render_footer():
    """Renders stylish footer developed by Joni Yadav."""
    st.markdown("""
    <div style="text-align: center; margin-top: 50px; padding: 24px; border-top: 1px solid rgba(255,255,255,0.08); color: #64748b; font-size: 0.85rem;">
        Developed by <span style="font-weight: 700; background: linear-gradient(90deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Joni Yadav</span>
    </div>
    """, unsafe_allow_html=True)
