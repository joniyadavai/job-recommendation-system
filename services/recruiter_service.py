"""
services/recruiter_service.py
Recruiter Batch Mode Engine.
Evaluates multiple candidate resumes against a single Job Description,
ranks candidates, and generates structured leaderboards and CSV exports.
"""

import io
import pandas as pd
from typing import List, Dict, Any, Tuple
from services.extractor import extract_resume_text
from services.resume_parser import parse_resume_sections, build_weighted_resume_text
from services.skill_extractor import extract_skills, analyze_weighted_skill_gap
from services.experience_matcher import evaluate_candidate_experience
from sentence_transformers import util


def batch_rank_candidates(
    job_role: Dict[str, Any],
    uploaded_resumes: List[Any],
    embedding_model: Any,
    weights: Dict[str, float],
    fuzzy_threshold: float = 85.0
) -> List[Dict[str, Any]]:
    """
    Evaluates and ranks a batch of candidate resumes against a target job role.
    """
    if not uploaded_resumes or not job_role or embedding_model is None:
        return []

    # Encode job description
    job_desc = job_role.get("description", "")
    job_embedding = embedding_model.encode(job_desc, convert_to_tensor=True)

    job_req_skills = job_role.get("required_skills", [])
    job_pref_skills = job_role.get("preferred_skills", [])
    job_nice_skills = job_role.get("nice_to_have_skills", [])
    job_seniority = job_role.get("seniority_level", "Mid Level")
    job_min_exp = job_role.get("min_experience_years", 0)

    # Normalize weights
    total_w = sum(weights.values())
    norm_w = {k: v / total_w for k, v in weights.items()} if total_w > 0 else {"semantic": 0.5, "skills": 0.3, "experience": 0.1, "seniority": 0.1}

    ranked_candidates = []

    for file_obj in uploaded_resumes:
        try:
            resume_text, doc_meta = extract_resume_text(file_obj)
            parsed_sections = parse_resume_sections(resume_text)
            candidate_skills = extract_skills(resume_text)
            weighted_text = build_weighted_resume_text(parsed_sections, resume_text)

            # Compute embedding & semantic similarity
            resume_emb = embedding_model.encode(weighted_text, convert_to_tensor=True)
            cos_sim = float(util.cos_sim(resume_emb, job_embedding)[0][0])
            raw_sem = max(0.0, min(1.0, cos_sim))
            sem_score = round(raw_sem * 100.0, 2)

            # Weighted skills evaluation
            skill_eval = analyze_weighted_skill_gap(
                resume_skills=candidate_skills,
                required_skills=job_req_skills,
                preferred_skills=job_pref_skills,
                nice_to_have_skills=job_nice_skills,
                fuzzy_threshold=fuzzy_threshold
            )
            skill_score = skill_eval["weighted_skill_score"]

            # Experience & Seniority evaluation
            exp_eval = evaluate_candidate_experience(
                resume_text=resume_text,
                experience_section_text=parsed_sections.get("experience", ""),
                job_seniority=job_seniority,
                job_min_experience_years=job_min_exp
            )
            exp_score = exp_eval["experience_score"]
            sen_score = exp_eval["seniority_score"]

            # Combined multi-factor score
            hybrid_score = round(
                (norm_w["semantic"] * sem_score) +
                (norm_w["skills"] * skill_score) +
                (norm_w["experience"] * exp_score) +
                (norm_w["seniority"] * sen_score),
                2
            )

            # Recommendation tier
            if hybrid_score >= 85:
                recommendation = "Strong Candidate (Shortlist)"
            elif hybrid_score >= 70:
                recommendation = "Qualified (Review)"
            elif hybrid_score >= 55:
                recommendation = "Moderate Fit"
            else:
                recommendation = "Low Alignment"

            ranked_candidates.append({
                "filename": file_obj.name,
                "file_type": doc_meta.get("file_type", "Unknown"),
                "hybrid_score": hybrid_score,
                "semantic_score": sem_score,
                "skill_score": skill_score,
                "experience_score": exp_score,
                "seniority_score": sen_score,
                "candidate_years_exp": exp_eval["candidate_years_of_experience"],
                "candidate_seniority": exp_eval["candidate_seniority"],
                "recommendation": recommendation,
                "matched_required": skill_eval["matched_required"],
                "missing_required": skill_eval["missing_required"],
                "matched_preferred": skill_eval["matched_preferred"],
                "missing_preferred": skill_eval["missing_preferred"],
                "extracted_skills": candidate_skills,
                "word_count": doc_meta.get("word_count", 0),
                "parsed_sections": parsed_sections
            })

        except Exception as err:
            ranked_candidates.append({
                "filename": getattr(file_obj, "name", "Unknown File"),
                "file_type": "Error",
                "hybrid_score": 0.0,
                "semantic_score": 0.0,
                "skill_score": 0.0,
                "experience_score": 0.0,
                "seniority_score": 0.0,
                "candidate_years_exp": 0,
                "candidate_seniority": "Unknown",
                "recommendation": f"Processing Error: {str(err)}",
                "matched_required": [],
                "missing_required": job_req_skills,
                "matched_preferred": [],
                "missing_preferred": job_pref_skills,
                "extracted_skills": [],
                "word_count": 0,
                "parsed_sections": {}
            })

    # Sort descending by hybrid match score
    return sorted(ranked_candidates, key=lambda x: x["hybrid_score"], reverse=True)


def export_candidates_to_csv(ranked_candidates: List[Dict[str, Any]], job_title: str) -> str:
    """
    Exports candidate ranking table to CSV format string.
    """
    rows = []
    for idx, c in enumerate(ranked_candidates):
        rows.append({
            "Rank": idx + 1,
            "Candidate File": c["filename"],
            "Target Role": job_title,
            "Match Score (%)": c["hybrid_score"],
            "Semantic (%)": c["semantic_score"],
            "Skill Score (%)": c["skill_score"],
            "Experience (%)": c["experience_score"],
            "Seniority Level": c["candidate_seniority"],
            "Years of Experience": c["candidate_years_exp"],
            "Hiring Recommendation": c["recommendation"],
            "Matched Required Skills": ", ".join(c["matched_required"]),
            "Missing Required Skills": ", ".join(c["missing_required"]),
            "Matched Preferred Skills": ", ".join(c["matched_preferred"]),
            "Missing Preferred Skills": ", ".join(c["missing_preferred"])
        })

    df = pd.DataFrame(rows)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue()
