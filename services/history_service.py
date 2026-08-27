"""
services/history_service.py
User Analysis History and Skill Growth Progress Tracker.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import streamlit as st


def init_history_state() -> None:
    """Initializes history session state collections if not already present."""
    if "analysis_history" not in st.session_state:
        st.session_state["analysis_history"] = []

    if "learned_skills" not in st.session_state:
        st.session_state["learned_skills"] = set()

    if "target_roles_watchlist" not in st.session_state:
        st.session_state["target_roles_watchlist"] = []


def record_analysis_event(
    filename: str,
    top_match_title: str,
    top_match_score: float,
    extracted_skills_count: int,
    top_missing_skills: List[str]
) -> None:
    """Records a completed resume analysis event."""
    init_history_state()

    event = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "filename": filename,
        "top_match_title": top_match_title,
        "top_match_score": top_match_score,
        "skills_count": extracted_skills_count,
        "key_gaps": top_missing_skills[:4]
    }

    # Prepend to keep newest first, limit to 25 items
    st.session_state["analysis_history"].insert(0, event)
    st.session_state["analysis_history"] = st.session_state["analysis_history"][:25]


def get_analysis_history() -> List[Dict[str, Any]]:
    """Returns the list of past resume analysis events."""
    init_history_state()
    return st.session_state["analysis_history"]


def clear_analysis_history() -> None:
    """Clears history session data."""
    st.session_state["analysis_history"] = []
    st.session_state["learned_skills"] = set()
