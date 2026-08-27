"""
services/cross_encoder.py
Optional Second-Stage Cross-Encoder Re-ranking Engine.
Provides deep query-document cross-attention scoring on Top-N candidate matches.
"""

from typing import List, Dict, Any, Optional
import streamlit as st


@st.cache_resource(show_spinner=False)
def load_cross_encoder_model(model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
    """Loads and caches the Cross-Encoder model locally on-demand."""
    try:
        from sentence_transformers import CrossEncoder
        return CrossEncoder(model_name)
    except Exception as e:
        st.warning(f"Could not load Cross-Encoder model '{model_name}': {e}")
        return None


def rerank_with_cross_encoder(
    resume_text: str,
    top_candidates: List[Dict[str, Any]],
    model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    blend_weight: float = 0.3
) -> List[Dict[str, Any]]:
    """
    Re-ranks top candidate jobs using Cross-Encoder attention scoring.
    Blends the cross-encoder score with initial hybrid score.
    """
    if not top_candidates or not resume_text:
        return top_candidates

    model = load_cross_encoder_model(model_name)
    if model is None:
        return top_candidates

    # Truncate resume text to ~1500 chars to avoid memory overload in cross-attention
    truncated_resume = resume_text[:1500]

    # Prepare pairs: (resume_text, job_description)
    pairs = [
        (truncated_resume, f"{job['title']}. {job.get('description', '')}")
        for job in top_candidates
    ]

    try:
        raw_scores = model.predict(pairs)
        # Normalize scores to 0-100 range using sigmoid or min-max
        import numpy as np
        # ms-marco scores are logits, apply sigmoid
        sigmoid_scores = 1 / (1 + np.exp(-np.array(raw_scores)))
        normalized_scores = [round(float(s) * 100.0, 2) for s in sigmoid_scores]

        # Blend with hybrid score
        for idx, job in enumerate(top_candidates):
            ce_score = normalized_scores[idx]
            original_score = job.get("hybrid_score", 0.0)
            # Blended score
            blended = round((1 - blend_weight) * original_score + blend_weight * ce_score, 2)
            job["cross_encoder_score"] = ce_score
            job["hybrid_score"] = blended

        # Re-sort descending by updated hybrid score
        reranked = sorted(top_candidates, key=lambda x: x["hybrid_score"], reverse=True)
        return reranked

    except Exception as e:
        # Graceful fallback without breaking pipeline
        return top_candidates
