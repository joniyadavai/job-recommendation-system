"""
components/cards.py
Visual Card Components for Job Matches, Top Match Hero, and Recruiter Leaderboards.
"""

from typing import Dict, Any, List
from utils.helpers import format_skill_tags_html


def render_top_match_hero_html(top_match: Dict[str, Any]) -> str:
    """
    Renders Top Match Hero HTML card.
    """
    matched_req_html = format_skill_tags_html(top_match.get("matched_required", []), tag_type="matched", max_skills=10)
    missing_req_html = format_skill_tags_html(top_match.get("missing_required", []), tag_type="missing", max_skills=6)

    title = top_match.get("title", "Top Target Role")
    category = top_match.get("category", "General")
    seniority = top_match.get("seniority_level", "Mid Level")
    hybrid_score = top_match.get("hybrid_score", 0.0)
    sem_score = top_match.get("semantic_score", 0.0)
    skill_score = top_match.get("skill_score", 0.0)
    exp_score = top_match.get("experience_score", 0.0)
    sen_score = top_match.get("seniority_score", 0.0)

    matched_cnt = top_match.get("matched_count", 0)
    req_cnt = top_match.get("required_count", 0)

    return f"""
    <div class="top-match-hero">
        <div class="top-match-badge">🏆 TOP RECOMMENDED MATCH</div>
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;">
            <div>
                <h2 style="margin: 0; font-size: 1.9rem; font-weight: 800; color: #ffffff;">{title}</h2>
                <p style="margin: 4px 0 14px 0; color: #93c5fd; font-size: 0.94rem; font-weight: 600;">{category} • {seniority} Role</p>
            </div>
            <div style="text-align: right;">
                <div class="top-match-score">{hybrid_score}%</div>
                <span style="font-size: 0.8rem; color: #cbd5e1; font-weight: 600;">Overall Match Compatibility</span>
            </div>
        </div>
        <div style="margin: 12px 0;">
            <span class="metric-pill">🧠 Semantic: {sem_score}%</span>
            <span class="metric-pill">⚖️ Weighted Skills: {skill_score}%</span>
            <span class="metric-pill">⏳ Experience: {exp_score}%</span>
            <span class="metric-pill">🎖️ Seniority: {sen_score}%</span>
            <span class="metric-pill">🎯 Req. Skills: {matched_cnt} / {req_cnt}</span>
        </div>
        <div style="margin-top: 10px;">
            <div style="font-size: 0.8rem; color: #10b981; font-weight: 700; margin-bottom: 4px;">KEY MATCHED SKILLS:</div>
            <div style="margin-bottom: 8px;">{matched_req_html}</div>
            <div style="font-size: 0.8rem; color: #f87171; font-weight: 700; margin-bottom: 4px;">MISSING CORE REQUIREMENTS:</div>
            <div>{missing_req_html}</div>
        </div>
    </div>
    """


def render_job_card_html(job: Dict[str, Any], rank_idx: int) -> str:
    """
    Renders standard Job Match card HTML.
    """
    matched_req_html = format_skill_tags_html(job.get("matched_required", []), tag_type="matched", max_skills=6)
    missing_req_html = format_skill_tags_html(job.get("missing_required", []), tag_type="missing", max_skills=4)
    matched_pref_html = format_skill_tags_html(job.get("matched_preferred", []), tag_type="preferred", max_skills=4)

    title = job.get("title", "")
    category = job.get("category", "")
    seniority = job.get("seniority_level", "Mid Level")
    hybrid_score = job.get("hybrid_score", 0.0)
    sem_score = job.get("semantic_score", 0.0)
    skill_score = job.get("skill_score", 0.0)
    exp_score = job.get("experience_score", 0.0)
    sen_score = job.get("seniority_score", 0.0)

    matched_cnt = job.get("matched_count", 0)
    req_cnt = job.get("required_count", 0)

    pref_block = ""
    if job.get("matched_preferred"):
        pref_block = f"""
        <div style="font-size: 0.74rem; font-weight: 700; color: #fbbf24; margin-bottom: 2px;">MATCHED PREFERRED SKILLS:</div>
        <div style="margin-bottom: 6px;">{matched_pref_html}</div>
        """

    llm_badge = ""
    if "llm_rerank_reason" in job:
        llm_badge = f"""
        <div style="background: rgba(129, 140, 248, 0.15); border: 1px solid rgba(129, 140, 248, 0.3); border-radius: 8px; padding: 6px 10px; margin-top: 8px; font-size: 0.74rem; color: #c7d2fe;">
            🤖 <b>LLM Re-rank Note:</b> {job['llm_rerank_reason']}
        </div>
        """

    return f"""
    <div class="job-card">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
            <div>
                <span style="font-size: 0.72rem; color: #94a3b8; font-weight: 700;">#{rank_idx + 1} RANKED ROLE</span>
                <div class="job-card-title">{title}</div>
                <div class="job-card-category">{category} • {seniority}</div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.65rem; font-weight: 800; color: #38bdf8;">{hybrid_score}%</div>
                <span style="font-size: 0.72rem; color: #94a3b8;">Match</span>
            </div>
        </div>
        <div class="match-bar-bg">
            <div class="match-bar-fill" style="width: {min(100, max(5, hybrid_score))}%;"></div>
        </div>
        <div style="margin-bottom: 8px;">
            <span class="metric-pill">🧠 Sem: {sem_score}%</span>
            <span class="metric-pill">⚖️ Skills: {skill_score}%</span>
            <span class="metric-pill">⏳ Exp: {exp_score}%</span>
            <span class="metric-pill">🎯 Req: {matched_cnt}/{req_cnt}</span>
        </div>
        <div style="margin-top: 8px;">
            <div style="font-size: 0.74rem; font-weight: 700; color: #10b981; margin-bottom: 2px;">MATCHED REQUIRED:</div>
            <div style="margin-bottom: 6px;">{matched_req_html}</div>
            {pref_block}
            <div style="font-size: 0.74rem; font-weight: 700; color: #f87171; margin-bottom: 2px;">MISSING REQUIRED:</div>
            <div>{missing_req_html}</div>
        </div>
        {llm_badge}
    </div>
    """
