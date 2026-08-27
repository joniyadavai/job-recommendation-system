"""
llm/explanations.py
Explainable Match Reasoning, Personalized Learning Roadmaps,
Cover Letter Generation, and Recruiter Outreach Messaging.
"""

from typing import Dict, Any, List, Optional
from llm.groq_client import GroqClient
from llm.prompts import (
    MATCH_EXPLANATION_SYSTEM_PROMPT,
    MATCH_EXPLANATION_USER_PROMPT,
    LEARNING_ROADMAP_SYSTEM_PROMPT,
    LEARNING_ROADMAP_USER_PROMPT,
    COVER_LETTER_SYSTEM_PROMPT,
    COVER_LETTER_USER_PROMPT,
    OUTREACH_MESSAGE_SYSTEM_PROMPT,
    OUTREACH_MESSAGE_USER_PROMPT
)


def generate_match_explanation(
    job_match: Dict[str, Any],
    resume_skills: List[str],
    candidate_experience: float,
    candidate_seniority: str,
    groq_client: Optional[GroqClient] = None
) -> str:
    """
    Generates a concise, grounded explanation of why a job role matches the candidate.
    """
    job_title = job_match.get("title", "Target Role")
    job_category = job_match.get("category", "General")
    hybrid_score = job_match.get("hybrid_score", 0.0)
    semantic_score = job_match.get("semantic_score", 0.0)
    skill_score = job_match.get("skill_score", 0.0)
    experience_score = job_match.get("experience_score", 0.0)
    job_seniority = job_match.get("seniority_level", "Mid Level")
    job_min_exp = job_match.get("min_experience_years", 0)

    matched_skills = job_match.get("matched_skills", [])
    missing_skills = job_match.get("missing_skills", [])

    matched_str = ", ".join(matched_skills[:8]) if matched_skills else "None explicitly listed"
    missing_str = ", ".join(missing_skills[:6]) if missing_skills else "All core requirements covered"

    if groq_client is None or not groq_client.is_available():
        # Deterministic grounded explanation
        return f"""
### 💡 Match Explanation: **{job_title}** ({hybrid_score}% Compatibility)

- **Why this role matches you**: Your technical background demonstrates strong semantic relevance (**{semantic_score}%**) to {job_category} requirements.
- **Top Competencies Aligned**: You match **{len(matched_skills)}** key skills for this position: *{matched_str}*.
- **Seniority & Experience**: Your estimated **{candidate_experience} years** ({candidate_seniority}) aligns with this {job_seniority} role (Experience alignment: **{experience_score}%**).
- **Target Skill Growth**: Prioritize learning *{missing_str}* to further increase your qualification match.
"""

    prompt = MATCH_EXPLANATION_USER_PROMPT.format(
        job_title=job_title,
        job_category=job_category,
        hybrid_score=hybrid_score,
        semantic_score=semantic_score,
        skill_score=skill_score,
        experience_score=experience_score,
        resume_skills=", ".join(resume_skills[:15]),
        candidate_experience=candidate_experience,
        candidate_seniority=candidate_seniority,
        job_seniority=job_seniority,
        job_min_exp=job_min_exp,
        matched_skills=matched_str,
        missing_skills=missing_str
    )

    success, content = groq_client.complete(
        prompt=prompt,
        system_prompt=MATCH_EXPLANATION_SYSTEM_PROMPT,
        temperature=0.2,
        max_tokens=800
    )

    if success:
        return content

    # Fallback to deterministic
    return f"""
### 💡 Match Explanation: **{job_title}** ({hybrid_score}% Compatibility)
- **Top Matched Skills**: {matched_str}
- **Experience Alignment**: {candidate_seniority} candidate vs. {job_seniority} role ({experience_score}% match).
- **Skill Gaps to Address**: {missing_str}
"""


def generate_learning_roadmap(
    target_roles: List[str],
    current_skills: List[str],
    missing_skills: List[Dict[str, Any]],
    groq_client: Optional[GroqClient] = None
) -> str:
    """
    Generates a personalized, prioritized 4-week learning roadmap to bridge skill gaps.
    """
    top_missing = [s["skill"] if isinstance(s, dict) else str(s) for s in missing_skills[:8]]
    roles_str = ", ".join(target_roles[:3])
    curr_skills_str = ", ".join(current_skills[:12]) if current_skills else "General technical foundation"
    missing_str = ", ".join(top_missing) if top_missing else "Advanced optimization and portfolio expansion"

    if groq_client is None or not groq_client.is_available():
        # Deterministic structured roadmap
        w1_skills = top_missing[:2] if len(top_missing) >= 2 else top_missing
        w2_skills = top_missing[2:4] if len(top_missing) >= 4 else top_missing[1:2]
        w3_skills = top_missing[4:6] if len(top_missing) >= 6 else top_missing[2:3]
        w4_skills = top_missing[6:8] if len(top_missing) >= 8 else ["Capstone Project Integration"]

        return f"""
### 🗺️ 4-Week Strategic Learning Roadmap for **{roles_str}**
*Prioritized based on skill frequencies across your top matching roles:*

#### 🎯 **Week 1: Core Fundamentals & Quick Wins**
- **Focus Areas**: {', '.join(w1_skills) if w1_skills else 'Core Language Fundamentals'}
- **Action**: Master official documentation, syntax patterns, and build 2 micro-exercises.

#### 🚀 **Week 2: Intermediate Tooling & Workflows**
- **Focus Areas**: {', '.join(w2_skills) if w2_skills else 'Data Processing & APIs'}
- **Action**: Implement working modules and connect to relational or vector databases.

#### 🧠 **Week 3: Advanced Architecture & Deployment**
- **Focus Areas**: {', '.join(w3_skills) if w3_skills else 'Containerization & CI/CD'}
- **Action**: Build automated tests and containerize applications with Docker.

#### 🏆 **Week 4: Capstone Portfolio Project**
- **Focus Areas**: {', '.join(w4_skills) if w4_skills else 'End-to-End Production App'}
- **Action**: Publish end-to-end project on GitHub with interactive demo and update resume bullet points.
"""

    prompt = LEARNING_ROADMAP_USER_PROMPT.format(
        target_roles=roles_str,
        current_skills=curr_skills_str,
        missing_skills=missing_str
    )

    success, content = groq_client.complete(
        prompt=prompt,
        system_prompt=LEARNING_ROADMAP_SYSTEM_PROMPT,
        temperature=0.3,
        max_tokens=1500
    )

    if success:
        return content

    return "Could not generate AI roadmap. Connect your Groq API key or try again."


def generate_cover_letter(
    job_title: str,
    company: str,
    job_description: str,
    resume_summary: str,
    candidate_skills: List[str],
    groq_client: Optional[GroqClient] = None
) -> str:
    """
    Generates a tailored cover letter grounded in candidate facts and job requirements.
    """
    if groq_client is None or not groq_client.is_available():
        skills_str = ", ".join(candidate_skills[:6])
        return f"""
Dear Hiring Team at {company},

I am writing to express my strong interest in the **{job_title}** position. With my hands-on background and technical proficiencies in **{skills_str}**, I am excited about the opportunity to contribute to your team's success.

Throughout my experience, I have developed expertise in architecting solutions, analyzing complex requirements, and collaborating cross-functionally to deliver measurable results. My technical skill set directly aligns with the core requirements outlined in your job description.

I would welcome the opportunity to discuss how my experience and skills would be an asset to {company}. Thank you for your time and consideration.

Sincerely,  
[Your Name]  
[Your Contact Information]  
[Your LinkedIn Profile]
"""

    prompt = COVER_LETTER_USER_PROMPT.format(
        job_title=job_title,
        company=company or "the Hiring Team",
        job_description=job_description[:2500],
        resume_summary=resume_summary[:1500] if resume_summary else "Experienced technical professional",
        candidate_skills=", ".join(candidate_skills[:15])
    )

    success, content = groq_client.complete(
        prompt=prompt,
        system_prompt=COVER_LETTER_SYSTEM_PROMPT,
        temperature=0.3,
        max_tokens=1200
    )

    if success:
        return content

    return f"Could not generate cover letter: {content}"


def generate_outreach_messages(
    job_title: str,
    company: str,
    candidate_name: str,
    candidate_background: str,
    key_skills: List[str],
    groq_client: Optional[GroqClient] = None
) -> str:
    """
    Generates tailored recruiter messages for LinkedIn InMail, Direct Email, and Referrals.
    """
    skills_str = ", ".join(key_skills[:4])
    comp_name = company or "your organization"

    if groq_client is None or not groq_client.is_available():
        return f"""
### 💬 1. LinkedIn Connection / InMail Note (Short & Direct)
> Hi [Name], I noticed {comp_name} is hiring for a **{job_title}**. With my background in **{skills_str}**, I’d love to connect and learn more about your team's current focus!

---

### ✉️ 2. Direct Recruiter Email
**Subject**: Application / Inquiry for {job_title} - {candidate_name}

Hi [Recruiter Name],

I hope this note finds you well. I am reaching out to express my strong interest in the **{job_title}** role at **{comp_name}**.

My technical background specializes in **{skills_str}**, where I have built scalable workflows and delivered impactful projects. Given {comp_name}'s recent momentum, I am eager to bring this experience to your team.

I have attached my resume for your review and would love to schedule a brief 10-minute introductory conversation.

Best regards,  
**{candidate_name}**  
[Phone] | [LinkedIn URL]

---

### 🤝 3. Mutual Connection Referral Request
> Hi [Name], I hope you're having a great week! I saw an open **{job_title}** role on the team at {comp_name}. Given my experience in {skills_str}, I feel it would be a great fit. If you are open to it, could you refer me or connect me with the hiring manager? Happy to share my resume. Thanks a lot!
"""

    prompt = OUTREACH_MESSAGE_USER_PROMPT.format(
        job_title=job_title,
        company=comp_name,
        candidate_name=candidate_name or "[Your Name]",
        candidate_background=candidate_background[:1000] if candidate_background else f"Technical professional with skills in {skills_str}",
        key_skills=skills_str
    )

    success, content = groq_client.complete(
        prompt=prompt,
        system_prompt=OUTREACH_MESSAGE_SYSTEM_PROMPT,
        temperature=0.3,
        max_tokens=1200
    )

    if success:
        return content

    return f"Could not generate outreach messages: {content}"
