"""
llm/chat_assistant.py
Interactive Resume & Job Recommendations Q&A Chat Engine.
Answers questions grounded strictly in candidate profile and analysis data.
"""

from typing import List, Dict, Any, Optional
from llm.groq_client import GroqClient
from llm.prompts import CHAT_ASSISTANT_SYSTEM_PROMPT


def answer_resume_question(
    question: str,
    resume_text: str,
    resume_skills: List[str],
    top_matches: List[Dict[str, Any]],
    chat_history: Optional[List[Dict[str, str]]] = None,
    groq_client: Optional[GroqClient] = None
) -> str:
    """
    Answers a user question about their resume or job matches.
    """
    if not question or not question.strip():
        return "Please ask a question about your resume or job recommendations."

    # Build concise context
    top_matches_summary = []
    for idx, j in enumerate(top_matches[:5]):
        top_matches_summary.append(
            f"{idx+1}. {j['title']} ({j.get('category')}) - Match: {j.get('hybrid_score')}%. "
            f"Matched skills: {', '.join(j.get('matched_skills', [])[:6])}. "
            f"Missing skills: {', '.join(j.get('missing_skills', [])[:4])}."
        )
    jobs_context = "\n".join(top_matches_summary)

    if groq_client is None or not groq_client.is_available():
        # Deterministic rule-based fallback responses for common queries
        q_lower = question.lower()
        if "strong" in q_lower or "skill" in q_lower:
            skills_preview = ", ".join(resume_skills[:12]) if resume_skills else "General technical skills"
            return f"Based on your resume, your top extracted skills are: **{skills_preview}**."
        elif "top" in q_lower or "apply" in q_lower or "best" in q_lower or "job" in q_lower:
            if top_matches:
                top = top_matches[0]
                return f"Your top recommended role is **{top['title']}** with a **{top['hybrid_score']}%** compatibility score. Top matching skills: {', '.join(top.get('matched_skills', [])[:5])}."
            return "Please upload your resume to see top job matches."
        elif "missing" in q_lower or "gap" in q_lower:
            if top_matches:
                missing = top_matches[0].get("missing_skills", [])
                return f"For your top match ({top_matches[0]['title']}), the key missing skills are: **{', '.join(missing)}**."
            return "Upload a resume to analyze skill gaps."
        else:
            return "Please configure your Groq API Key in the sidebar to enable open-ended natural language Q&A about your resume and career trajectory."

    # Construct system prompt with grounding context
    contextual_system_prompt = f"""{CHAT_ASSISTANT_SYSTEM_PROMPT}

Candidate Context:
- Extracted Skills: {', '.join(resume_skills)}
- Top Ranked Job Matches:
{jobs_context}

Resume Excerpt:
\"\"\"
{resume_text[:3500]}
\"\"\"
"""

    messages = [{"role": "system", "content": contextual_system_prompt}]
    if chat_history:
        for msg in chat_history[-6:]:  # Keep last 6 messages
            messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": question})

    try:
        response = groq_client._client.chat.completions.create(
            model=groq_client.model,
            messages=messages,
            temperature=0.3,
            max_tokens=800
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Sorry, could not process query via Groq: {str(e)}"
