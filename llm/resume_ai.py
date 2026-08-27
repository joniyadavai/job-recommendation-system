"""
llm/resume_ai.py
LLM-Powered Skill Extraction, Resume Section Parsing, and ATS Resume Improvement Assistant.
"""

from typing import Dict, Any, List, Optional, Tuple
from llm.groq_client import GroqClient
from llm.prompts import (
    SKILL_EXTRACTION_SYSTEM_PROMPT,
    SKILL_EXTRACTION_USER_PROMPT,
    RESUME_PARSER_SYSTEM_PROMPT,
    RESUME_PARSER_USER_PROMPT,
    RESUME_IMPROVEMENT_SYSTEM_PROMPT,
    RESUME_IMPROVEMENT_USER_PROMPT
)
from services.skill_extractor import extract_skills as deterministic_extract_skills
from services.resume_parser import parse_resume_sections as deterministic_parse_sections


def extract_skills_with_llm(
    resume_text: str,
    groq_client: Optional[GroqClient] = None
) -> Tuple[List[str], Dict[str, List[str]]]:
    """
    Extracts explicit and implicit technical and soft skills using Groq LLM.
    Falls back gracefully to deterministic skill extraction if LLM is unavailable.

    Returns:
        (unique_sorted_skill_names, structured_skill_categories_dict)
    """
    # Deterministic baseline
    deterministic_skills = deterministic_extract_skills(resume_text)

    if groq_client is None or not groq_client.is_available():
        return deterministic_skills, {"technical_skills": deterministic_skills}

    prompt = SKILL_EXTRACTION_USER_PROMPT.format(resume_text=resume_text[:4000])
    success, result = groq_client.complete_json(
        prompt=prompt,
        system_prompt=SKILL_EXTRACTION_SYSTEM_PROMPT,
        temperature=0.1
    )

    if not success or not isinstance(result, dict):
        return deterministic_skills, {"technical_skills": deterministic_skills}

    # Aggregate extracted skills
    all_llm_skills = set(deterministic_skills)
    for category, skill_list in result.items():
        if isinstance(skill_list, list):
            for skill in skill_list:
                if isinstance(skill, str) and skill.strip():
                    all_llm_skills.add(skill.strip())

    sorted_skills = sorted(list(all_llm_skills))
    return sorted_skills, result


def parse_resume_with_llm(
    resume_text: str,
    groq_client: Optional[GroqClient] = None
) -> Dict[str, Any]:
    """
    Parses unstructured or irregular resume text into structured JSON format via LLM.
    Falls back to regex section parsing if LLM is unavailable.
    """
    if groq_client is None or not groq_client.is_available():
        sections = deterministic_parse_sections(resume_text)
        return {
            "name": "Candidate",
            "summary": sections.get("summary", ""),
            "skills": [s.strip() for s in sections.get("skills", "").split(",") if s.strip()],
            "experience": [{"description": sections.get("experience", "")}],
            "education": [{"details": sections.get("education", "")}],
            "projects": [{"details": sections.get("projects", "")}],
            "certifications": [sections.get("certifications", "")],
            "raw_sections": sections
        }

    prompt = RESUME_PARSER_USER_PROMPT.format(resume_text=resume_text[:5000])
    success, result = groq_client.complete_json(
        prompt=prompt,
        system_prompt=RESUME_PARSER_SYSTEM_PROMPT,
        temperature=0.1
    )

    if success and isinstance(result, dict):
        return result

    # Fallback to deterministic
    sections = deterministic_parse_sections(resume_text)
    return {
        "name": "Candidate",
        "summary": sections.get("summary", ""),
        "skills": [s.strip() for s in sections.get("skills", "").split(",") if s.strip()],
        "experience": [{"description": sections.get("experience", "")}],
        "education": [{"details": sections.get("education", "")}],
        "projects": [{"details": sections.get("projects", "")}],
        "certifications": [sections.get("certifications", "")],
        "raw_sections": sections
    }


def audit_resume_improvements(
    resume_text: str,
    target_career: str = "Software Engineering / Data Science",
    groq_client: Optional[GroqClient] = None
) -> str:
    """
    Audits candidate resume and generates ATS optimization advice,
    STAR-method bullet point rewrites, and keyword recommendations.
    """
    if groq_client is None or not groq_client.is_available():
        # Local deterministic audit checklist
        return f"""
### 📋 Deterministic Resume Audit & ATS Checklist
*Note: Connect Groq API key in sidebar for AI-driven STAR bullet point rewrites and personalized ATS scoring.*

1. **Section Demarcation**: Ensure standard headings (`Skills`, `Experience`, `Education`, `Projects`) are clearly separated.
2. **Action Verbs**: Begin bullet points with strong verbs (e.g. *Architected, Engineered, Optimized, Deployed, Reduced, Streamlined*).
3. **Quantifiable Metrics**: Include numerical outcomes (e.g. *improved latency by 35%*, *scaled pipeline to 2TB/day*).
4. **Target Keywords for {target_career}**: Include relevant frameworks, databases, and CI/CD tools.
5. **Format & Simplicity**: Use clean standard fonts, single or clean two-column layout without complex nested text boxes.
"""

    prompt = RESUME_IMPROVEMENT_USER_PROMPT.format(
        target_career=target_career,
        resume_text=resume_text[:4500]
    )

    success, content = groq_client.complete(
        prompt=prompt,
        system_prompt=RESUME_IMPROVEMENT_SYSTEM_PROMPT,
        temperature=0.2,
        max_tokens=2000
    )

    if success:
        return content

    return f"Could not generate AI resume audit: {content}"
