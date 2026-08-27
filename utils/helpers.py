"""
utils/helpers.py
General Formatting, CSV Export, and Safe File Utilities.
"""

import io
import re
import pandas as pd
from typing import List, Dict, Any


def format_skill_tags_html(
    skills: List[str],
    tag_type: str = "matched",
    max_skills: int = 12
) -> str:
    """
    Formats a list of skill strings into accessible, styled HTML chips with icons.
    """
    if not skills:
        if tag_type == "matched":
            return '<span style="color:#94a3b8; font-size:0.75rem;">None</span>'
        elif tag_type == "missing":
            return '<span style="color:#10b981; font-size:0.75rem;">All requirements matched!</span>'
        return '<span style="color:#94a3b8; font-size:0.75rem;">None</span>'

    prefix = ""
    if tag_type == "matched":
        prefix = "✓ "
    elif tag_type == "missing":
        prefix = "✗ "
    elif tag_type == "preferred":
        prefix = "★ "
    elif tag_type == "resume":
        prefix = "• "

    chips = []
    for s in skills[:max_skills]:
        chips.append(f'<span class="skill-chip {tag_type}">{prefix}{s}</span>')

    if len(skills) > max_skills:
        chips.append(f'<span class="skill-chip {tag_type}" style="opacity:0.8;">+{len(skills)-max_skills} more</span>')

    return "".join(chips)


def generate_results_csv(sorted_results: List[Dict[str, Any]]) -> str:
    """
    Generates a structured CSV report string from sorted recommendation results.
    """
    rows = []
    for idx, r in enumerate(sorted_results):
        rows.append({
            "Rank": idx + 1,
            "Job Title": r.get("title", ""),
            "Category": r.get("category", ""),
            "Seniority Level": r.get("seniority_level", ""),
            "Hybrid Match Score (%)": r.get("hybrid_score", 0.0),
            "Semantic Score (%)": r.get("semantic_score", 0.0),
            "Skill Score (%)": r.get("skill_score", 0.0),
            "Experience Score (%)": r.get("experience_score", 0.0),
            "Seniority Score (%)": r.get("seniority_score", 0.0),
            "Candidate Years Exp": r.get("candidate_years_of_exp", 0.0),
            "Candidate Seniority": r.get("candidate_seniority", ""),
            "Matched Required Skills": ", ".join(r.get("matched_required", [])),
            "Missing Required Skills": ", ".join(r.get("missing_required", [])),
            "Matched Preferred Skills": ", ".join(r.get("matched_preferred", [])),
            "Missing Preferred Skills": ", ".join(r.get("missing_preferred", []))
        })

    df = pd.DataFrame(rows)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue()
