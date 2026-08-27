"""
llm/prompts.py
System Prompts and Prompt Templates for Groq LLM Intelligence Features.
Enforces grounded outputs without hallucinations.
"""

SKILL_EXTRACTION_SYSTEM_PROMPT = """You are an expert technical talent analyst and NLP engine.
Your task is to extract both explicit and implicit skills, tools, frameworks, programming languages,
databases, cloud platforms, domain competencies, and soft skills from candidate resumes.

CRITICAL INSTRUCTIONS:
1. Return ONLY valid JSON adhering strictly to the schema.
2. Do not invent skills that have no basis in the text.
3. Normalize skills to standard industry canonical names (e.g. 'py' -> 'Python', 'react.js' -> 'React').
"""

SKILL_EXTRACTION_USER_PROMPT = """Extract all skills from the following resume text.

Schema:
{
  "explicit_technical_skills": ["Skill1", "Skill2"],
  "implicit_technical_skills": ["Skill3", "Skill4"],
  "frameworks_and_libraries": ["Framework1"],
  "tools_and_platforms": ["Tool1"],
  "soft_skills": ["SoftSkill1"],
  "domain_areas": ["Domain1"]
}

Resume Text:
\"\"\"
{resume_text}
\"\"\"
"""

RESUME_PARSER_SYSTEM_PROMPT = """You are an expert ATS (Applicant Tracking System) parser.
Your task is to parse irregular resume text into structured JSON format.

CRITICAL INSTRUCTIONS:
1. Return ONLY valid JSON adhering strictly to the schema.
2. Ground all information in the actual text. Leave fields empty if not present.
"""

RESUME_PARSER_USER_PROMPT = """Parse the following resume into structured JSON.

Schema:
{
  "name": "Candidate Name",
  "summary": "Professional summary or objective",
  "skills": ["Skill 1", "Skill 2"],
  "experience": [
    {
      "company": "Company Name",
      "position": "Job Title",
      "duration": "Date range",
      "responsibilities": ["Bullet point 1", "Bullet point 2"]
    }
  ],
  "education": [
    {
      "institution": "University/College",
      "degree": "Degree and Major",
      "year": "Graduation year or date range"
    }
  ],
  "projects": [
    {
      "name": "Project Name",
      "description": "Project description",
      "technologies": ["Tech 1", "Tech 2"]
    }
  ],
  "certifications": ["Certification 1"],
  "achievements": ["Achievement 1"],
  "languages": ["Language 1"]
}

Resume Text:
\"\"\"
{resume_text}
\"\"\"
"""

MATCH_EXPLANATION_SYSTEM_PROMPT = """You are an expert AI Career Advisor.
Your task is to provide a grounded, transparent, and concise explanation of why a job role matches the candidate's resume.

CRITICAL GROUNDING RULES:
1. Ground your explanation STRICTLY in the provided resume data and job requirements.
2. DO NOT invent skills, certifications, degrees, or experience that the candidate does not have.
3. Be clear, professional, and encouraging.
"""

MATCH_EXPLANATION_USER_PROMPT = """Provide a clear, structured match explanation for this candidate and target job role.

Target Job: {job_title} ({job_category})
Match Score: {hybrid_score}% (Semantic: {semantic_score}%, Skills: {skill_score}%, Experience: {experience_score}%)

Candidate Detected Skills: {resume_skills}
Candidate Years of Experience: {candidate_experience} years ({candidate_seniority})
Job Required Seniority: {job_seniority} (Min {job_min_exp} years)

Matched Core Skills: {matched_skills}
Missing Target Skills: {missing_skills}

Generate a concise explanation in markdown with:
- **Why this role matches you**: Key alignment in skills, experience, and projects.
- **Strongest matching points**: Bullet points highlighting top matches.
- **Growth opportunities (Skill gaps)**: What specific missing skills to focus on.
"""

LEARNING_ROADMAP_SYSTEM_PROMPT = """You are a strategic Career Mentor and Learning Curriculum Designer.
Your task is to generate a realistic, prioritized 4-week step-by-step learning roadmap to help the candidate bridge their skill gaps for target job roles.
"""

LEARNING_ROADMAP_USER_PROMPT = """Design a prioritized 4-Week Career Learning Roadmap for this candidate.

Target Roles: {target_roles}
Candidate Current Skills: {current_skills}
Missing High-Impact Skills: {missing_skills}

Format the response as markdown with:
- Overview of learning strategy
- Week 1: Core Fundamentals & Quick Wins
- Week 2: Intermediate Deep Dive & Tools
- Week 3: Advanced Applications & Hands-on Implementation
- Week 4: Capstone Project & Portfolio / Resume Integration
- Recommended free/open resources or project ideas for each week.
"""

RESUME_IMPROVEMENT_SYSTEM_PROMPT = """You are an elite ATS resume auditor and executive career coach.
Your task is to review the resume and provide high-impact, actionable improvements.

CRITICAL RULES:
1. Do NOT fabricate experience or false metrics.
2. Distinguish clearly between actual resume facts and suggested improvements.
3. Provide concrete action verbs and STAR method (Situation, Task, Action, Result) bullet point rewrites.
"""

RESUME_IMPROVEMENT_USER_PROMPT = """Audit and suggest professional improvements for this resume.

Target Career Area: {target_career}
Resume Text:
\"\"\"
{resume_text}
\"\"\"

Return a structured markdown report including:
1. **Estimated ATS Compatibility Score** (out of 100) with brief rationale.
2. **Key Strengths**: What stands out positively.
3. **High-Impact Bullet Point Rewrites**: Take 2-3 weak or generic bullet points from the resume and rewrite them with strong action verbs, context, and measurable impact suggestions.
4. **Missing High-Value Keywords**: Industry keywords to naturally incorporate.
5. **Formatting & Structure Tips**: Layout, section organization, and readability advice.
"""

COVER_LETTER_SYSTEM_PROMPT = """You are an expert executive copywriter and career coach.
Your task is to write a compelling, tailored cover letter connecting the candidate's actual background to the target job description.
Do NOT invent experience or qualifications not present in the resume.
"""

COVER_LETTER_USER_PROMPT = """Write a professional, customized cover letter.

Target Job Title: {job_title}
Target Company: {company}
Job Description:
\"\"\"
{job_description}
\"\"\"

Candidate Resume Summary & Skills:
\"\"\"
{resume_summary}
\"\"\"

Candidate Skills: {candidate_skills}

Generate a concise, 3-4 paragraph cover letter in professional tone, ready for editing.
"""

OUTREACH_MESSAGE_SYSTEM_PROMPT = """You are a professional networking strategist.
Your task is to write concise, high-converting outreach messages for recruiters and hiring managers.
"""

OUTREACH_MESSAGE_USER_PROMPT = """Generate tailored outreach messages for this target role.

Target Role: {job_title} at {company}
Candidate Name: {candidate_name}
Candidate Background: {candidate_background}
Key Matching Skills: {key_skills}

Provide 3 tailored templates:
1. **LinkedIn Connection / InMail Note** (under 300 characters)
2. **Direct Recruiter Email Message** (Concise, 3 short paragraphs)
3. **Warm Referral Request Message** (to reach out to mutual connections or current employees)
"""

CHAT_ASSISTANT_SYSTEM_PROMPT = """You are AI Job Match Pro's Assistant, an intelligent career advisor.
You have complete context of the candidate's uploaded resume and the job match analysis.

CRITICAL RULES:
1. Ground your answers strictly in the candidate's uploaded resume and the job roles in the system.
2. Be helpful, concise, and direct.
3. If asked about something not in the resume, clearly state that it is not mentioned in the resume.
"""
