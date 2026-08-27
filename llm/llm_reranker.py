"""
llm/llm_reranker.py
Optional LLM-as-Reranker for Top-N Candidate Job Matches.
"""

from typing import List, Dict, Any, Optional
from llm.groq_client import GroqClient


LLM_RERANKER_SYSTEM_PROMPT = """You are an elite talent matching auditor.
Your job is to evaluate a candidate's resume against a shortlist of top candidate job roles and produce an authoritative final ranking with concise justifications.

CRITICAL INSTRUCTIONS:
1. Return ONLY valid JSON with the schema:
   {
     "ranked_job_ids": ["job_id_1", "job_id_2", ...],
     "rankings": [
       {
         "job_id": "job_id_1",
         "rank": 1,
         "llm_score": 94,
         "reason": "Clear justification based on resume evidence"
       }
     ]
   }
2. Rank solely based on actual demonstrated competencies and experience depth.
"""

LLM_RERANKER_USER_PROMPT = """Evaluate and re-rank the following shortlist of top job roles for this candidate.

Candidate Resume Summary & Top Skills:
\"\"\"
{resume_summary}
\"\"\"

Shortlisted Job Candidates:
{jobs_json}
"""


def rerank_top_jobs_with_llm(
    resume_summary: str,
    top_candidates: List[Dict[str, Any]],
    groq_client: Optional[GroqClient] = None
) -> List[Dict[str, Any]]:
    """
    Re-ranks top 3-5 candidate roles using Groq LLM reasoning.
    """
    if not top_candidates or groq_client is None or not groq_client.is_available():
        return top_candidates

    # Limit to top 5 jobs max for LLM reranking
    candidates_to_rerank = top_candidates[:5]

    import json
    jobs_summary = [
        {
            "id": j.get("id"),
            "title": j.get("title"),
            "category": j.get("category"),
            "required_skills": j.get("required_skills", []),
            "matched_skills": j.get("matched_skills", []),
            "current_score": j.get("hybrid_score")
        }
        for j in candidates_to_rerank
    ]

    prompt = LLM_RERANKER_USER_PROMPT.format(
        resume_summary=resume_summary[:2000],
        jobs_json=json.dumps(jobs_summary, indent=2)
    )

    success, result = groq_client.complete_json(
        prompt=prompt,
        system_prompt=LLM_RERANKER_SYSTEM_PROMPT,
        temperature=0.1
    )

    if not success or not isinstance(result, dict):
        return top_candidates

    ranked_job_ids = result.get("ranked_job_ids", [])
    rankings_info = {r.get("job_id"): r for r in result.get("rankings", []) if isinstance(r, dict)}

    if not ranked_job_ids:
        return top_candidates

    # Create mapping
    job_map = {j.get("id"): j for j in candidates_to_rerank}
    reranked_top = []

    for rank_idx, jid in enumerate(ranked_job_ids):
        if jid in job_map:
            job_obj = job_map[jid]
            info = rankings_info.get(jid, {})
            if "reason" in info:
                job_obj["llm_rerank_reason"] = info["reason"]
            if "llm_score" in info:
                job_obj["llm_rerank_score"] = info["llm_score"]
            reranked_top.append(job_obj)

    # Append any jobs from shortlist that LLM might have omitted
    for job in candidates_to_rerank:
        if job not in reranked_top:
            reranked_top.append(job)

    # Combine with rest of candidate list (rank 6 onwards)
    return reranked_top + top_candidates[5:]
