"""
services/matcher.py
Multi-Factor Hybrid Job Recommendation & Scoring Engine.
Combines Neural Semantic Similarity, Weighted Skill Importance,
Years of Experience, and Seniority Compatibility into a transparent score.
"""

from typing import List, Dict, Any, Tuple, Optional
from services.skill_extractor import analyze_weighted_skill_gap
from services.experience_matcher import evaluate_candidate_experience
from services.cross_encoder import rerank_with_cross_encoder


def compute_multi_factor_match(
    resume_skills: List[str],
    resume_text: str,
    experience_section_text: str,
    cosine_sims: List[float],
    active_roles: List[Dict[str, Any]],
    weights: Optional[Dict[str, float]] = None,
    fuzzy_threshold: float = 85.0
) -> List[Dict[str, Any]]:
    """
    Computes comprehensive multi-factor matching across all active job roles.

    Default Weights (Sum = 1.0):
        - semantic: 0.50 (50%)
        - skills: 0.30 (30%)
        - experience: 0.10 (10%)
        - seniority: 0.10 (10%)
    """
    if weights is None:
        weights = {
            "semantic": 0.50,
            "skills": 0.30,
            "experience": 0.10,
            "seniority": 0.10
        }

    # Normalize weights to sum to 1.0
    total_w = sum(weights.values())
    if total_w > 0:
        norm_weights = {k: v / total_w for k, v in weights.items()}
    else:
        norm_weights = {"semantic": 0.5, "skills": 0.3, "experience": 0.1, "seniority": 0.1}

    results = []

    for i, job in enumerate(active_roles):
        # 1. Semantic Score (0-100)
        raw_sem = max(0.0, min(1.0, float(cosine_sims[i])))
        semantic_score = round(raw_sem * 100.0, 2)

        # 2. Weighted Skills Score
        req_skills = job.get("required_skills", [])
        pref_skills = job.get("preferred_skills", [])
        nice_skills = job.get("nice_to_have_skills", [])

        # Fallback if required_skills was somehow empty
        if not req_skills and not pref_skills:
            from services.skill_extractor import extract_skills
            req_skills = extract_skills(job.get("description", ""))
            job["required_skills"] = req_skills

        skill_analysis = analyze_weighted_skill_gap(
            resume_skills=resume_skills,
            required_skills=req_skills,
            preferred_skills=pref_skills,
            nice_to_have_skills=nice_skills,
            fuzzy_threshold=fuzzy_threshold
        )
        skill_score = skill_analysis["weighted_skill_score"]

        # 3. Experience & Seniority Score
        job_seniority = job.get("seniority_level", "Mid Level")
        job_min_exp = job.get("min_experience_years", 0)

        exp_eval = evaluate_candidate_experience(
            resume_text=resume_text,
            experience_section_text=experience_section_text,
            job_seniority=job_seniority,
            job_min_experience_years=job_min_exp
        )
        experience_score = exp_eval["experience_score"]
        seniority_score = exp_eval["seniority_score"]

        # 4. Multi-Factor Hybrid Score Calculation
        hybrid_score = round(
            (norm_weights["semantic"] * semantic_score) +
            (norm_weights["skills"] * skill_score) +
            (norm_weights["experience"] * experience_score) +
            (norm_weights["seniority"] * seniority_score),
            2
        )

        results.append({
            "id": job.get("id", str(i)),
            "title": job["title"],
            "category": job.get("category", "General"),
            "description": job.get("description", ""),
            "seniority_level": job_seniority,
            "min_experience_years": job_min_exp,
            "hybrid_score": hybrid_score,
            "semantic_score": semantic_score,
            "skill_score": skill_score,
            "experience_score": experience_score,
            "seniority_score": seniority_score,
            "candidate_years_of_exp": exp_eval["candidate_years_of_experience"],
            "candidate_seniority": exp_eval["candidate_seniority"],
            "required_skills": req_skills,
            "preferred_skills": pref_skills,
            "nice_to_have_skills": nice_skills,
            "matched_required": skill_analysis["matched_required"],
            "missing_required": skill_analysis["missing_required"],
            "matched_preferred": skill_analysis["matched_preferred"],
            "missing_preferred": skill_analysis["missing_preferred"],
            "matched_skills": skill_analysis["all_matched"],
            "missing_skills": skill_analysis["missing_required"],
            "matched_count": skill_analysis["matched_required_count"],
            "required_count": skill_analysis["total_required_count"],
            "matched_preferred_count": skill_analysis["matched_preferred_count"],
            "total_preferred_count": skill_analysis["total_preferred_count"]
        })

    # Sort results descending by hybrid match score
    sorted_results = sorted(results, key=lambda x: x["hybrid_score"], reverse=True)
    return sorted_results
