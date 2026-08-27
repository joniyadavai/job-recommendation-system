"""
services/resume_parser.py
Layout-Aware Resume Section Parser, JSON Resume Format Ingester,
and Weighted Neural Representation Builder.
"""

import json
import re
from typing import Dict, Any, List, Optional
from utils.text_processing import clean_extracted_text


# Regex patterns for common resume section headers across single & multi-column layouts
SECTION_PATTERNS = {
    "skills": re.compile(
        r'^(?:(?:technical\s+|core\s+|key\s+|professional\s+|relevant\s+)?skills|technical\s+competencies|core\s+competencies|technologies|tech\s+stack|proficiencies|tools\s*(&|and)\s*technologies|programming\s+languages|skills\s*(&|and)\s*tools)\b[:\s\-]*$',
        re.IGNORECASE
    ),
    "experience": re.compile(
        r'^(?:(?:work|professional|employment|industry|relevant|career)\s+)?(?:experience|history|background|employment|internships|work\s+history|positions\s+held)\b[:\s\-]*$',
        re.IGNORECASE
    ),
    "education": re.compile(
        r'^(?:education|academic\s+background|academic\s+qualifications|educational\s+qualifications|academics|degrees|qualifications)\b[:\s\-]*$',
        re.IGNORECASE
    ),
    "projects": re.compile(
        r'^(?:(?:key|academic|personal|selected|relevant|technical)\s+)?projects|portfolio\b[:\s\-]*$',
        re.IGNORECASE
    ),
    "certifications": re.compile(
        r'^(?:certifications|certificates|licenses|professional\s+certifications|courses\s*(&|and)\s*certifications|training)\b[:\s\-]*$',
        re.IGNORECASE
    ),
    "achievements": re.compile(
        r'^(?:achievements|awards|honors|accomplishments|awards\s*(&|and)\s*honors|key\s+achievements)\b[:\s\-]*$',
        re.IGNORECASE
    ),
    "languages": re.compile(
        r'^(?:languages|language\s+proficiencies|spoken\s+languages)\b[:\s\-]*$',
        re.IGNORECASE
    ),
    "summary": re.compile(
        r'^(?:professional\s+|executive\s+|career\s+)?(?:summary|profile|overview|objective|about\s+me|career\s+objective)\b[:\s\-]*$',
        re.IGNORECASE
    )
}


def parse_resume_sections(text: str) -> Dict[str, str]:
    """
    Parses resume text into logical sections based on detected heading lines.
    Handles single-column and multi-column linear extractions.
    Returns a dictionary of section names to clean content strings.
    """
    if not text:
        return {
            "summary": "",
            "skills": "",
            "experience": "",
            "education": "",
            "projects": "",
            "certifications": "",
            "achievements": "",
            "languages": "",
            "other": ""
        }

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    sections: Dict[str, List[str]] = {
        "summary": [],
        "skills": [],
        "experience": [],
        "education": [],
        "projects": [],
        "certifications": [],
        "achievements": [],
        "languages": [],
        "other": []
    }

    current_section = "other"

    for line in lines:
        # Strip leading bullet points or numbering before testing header patterns
        cleaned_line = re.sub(r'^[•\-\*\d\.\)\:\_]+\s*', '', line).strip()

        detected_header = None
        # Headers are usually short lines (<= 50 chars)
        if len(cleaned_line) <= 50:
            for section_name, pattern in SECTION_PATTERNS.items():
                if pattern.match(cleaned_line):
                    detected_header = section_name
                    break

        if detected_header:
            current_section = detected_header
        else:
            sections[current_section].append(line)

    # Join lines for each section
    parsed = {k: "\n".join(v).strip() for k, v in sections.items()}
    return parsed


def parse_json_resume(json_str_or_dict: Any) -> Tuple[str, Dict[str, str]]:
    """
    Parses standard JSON Resume (jsonresume.org schema) or structured LinkedIn export JSON.
    Returns:
        (flattened_full_text, structured_sections_dict)
    """
    if isinstance(json_str_or_dict, str):
        try:
            data = json.loads(json_str_or_dict)
        except Exception as e:
            raise ValueError(f"Malformed JSON resume: {str(e)}")
    elif isinstance(json_str_or_dict, dict):
        data = json_str_or_dict
    else:
        raise ValueError("Invalid input for JSON resume parsing.")

    sections: Dict[str, str] = {
        "summary": "",
        "skills": "",
        "experience": "",
        "education": "",
        "projects": "",
        "certifications": "",
        "achievements": "",
        "languages": "",
        "other": ""
    }

    full_text_blocks = []

    # 1. Basics & Summary
    basics = data.get("basics", {})
    name = basics.get("name", "")
    label = basics.get("label", "")
    summary = basics.get("summary", "")
    email = basics.get("email", "")

    header_parts = [p for p in [name, label, email] if p]
    if header_parts:
        sections["other"] = "\n".join(header_parts)
        full_text_blocks.append("\n".join(header_parts))

    if summary:
        sections["summary"] = summary
        full_text_blocks.append(f"SUMMARY:\n{summary}")

    # 2. Skills
    raw_skills = data.get("skills", [])
    skill_strings = []
    if isinstance(raw_skills, list):
        for s in raw_skills:
            if isinstance(s, dict):
                s_name = s.get("name", "")
                keywords = s.get("keywords", [])
                if keywords:
                    skill_strings.append(f"{s_name}: {', '.join(keywords)}")
                elif s_name:
                    skill_strings.append(s_name)
            elif isinstance(s, str):
                skill_strings.append(s)
    elif isinstance(raw_skills, dict):
        for cat, items in raw_skills.items():
            if isinstance(items, list):
                skill_strings.append(f"{cat}: {', '.join(items)}")
            else:
                skill_strings.append(f"{cat}: {items}")

    if skill_strings:
        sections["skills"] = "\n".join(skill_strings)
        full_text_blocks.append(f"SKILLS:\n" + "\n".join(skill_strings))

    # 3. Work Experience
    work = data.get("work", data.get("experience", []))
    work_strings = []
    if isinstance(work, list):
        for job in work:
            if isinstance(job, dict):
                company = job.get("company", job.get("name", ""))
                position = job.get("position", job.get("title", ""))
                start_date = job.get("startDate", job.get("start", ""))
                end_date = job.get("endDate", job.get("end", "Present"))
                job_sum = job.get("summary", "")
                highlights = job.get("highlights", [])
                
                header = f"{position} at {company} ({start_date} - {end_date})".strip()
                lines = [header]
                if job_sum:
                    lines.append(job_sum)
                for h in highlights:
                    lines.append(f"• {h}")
                work_strings.append("\n".join(lines))

    if work_strings:
        sections["experience"] = "\n\n".join(work_strings)
        full_text_blocks.append(f"EXPERIENCE:\n" + "\n\n".join(work_strings))

    # 4. Education
    edu = data.get("education", [])
    edu_strings = []
    if isinstance(edu, list):
        for item in edu:
            if isinstance(item, dict):
                institution = item.get("institution", item.get("school", ""))
                area = item.get("area", item.get("degree", ""))
                study_type = item.get("studyType", "")
                start_date = item.get("startDate", "")
                end_date = item.get("endDate", "")
                edu_strings.append(f"{study_type} in {area}, {institution} ({start_date} - {end_date})".strip())

    if edu_strings:
        sections["education"] = "\n".join(edu_strings)
        full_text_blocks.append(f"EDUCATION:\n" + "\n".join(edu_strings))

    # 5. Projects
    projects = data.get("projects", [])
    proj_strings = []
    if isinstance(projects, list):
        for p in projects:
            if isinstance(p, dict):
                p_name = p.get("name", "")
                p_desc = p.get("description", "")
                p_highlights = p.get("highlights", [])
                p_keywords = p.get("keywords", [])
                
                p_lines = [p_name]
                if p_desc:
                    p_lines.append(p_desc)
                if p_keywords:
                    p_lines.append(f"Tech: {', '.join(p_keywords)}")
                for h in p_highlights:
                    p_lines.append(f"• {h}")
                proj_strings.append("\n".join(p_lines))

    if proj_strings:
        sections["projects"] = "\n\n".join(proj_strings)
        full_text_blocks.append(f"PROJECTS:\n" + "\n\n".join(proj_strings))

    # 6. Certifications
    certs = data.get("certificates", data.get("certifications", []))
    cert_strings = []
    if isinstance(certs, list):
        for c in certs:
            if isinstance(c, dict):
                c_name = c.get("name", c.get("title", ""))
                c_issuer = c.get("issuer", "")
                c_date = c.get("date", "")
                cert_strings.append(f"{c_name} - {c_issuer} ({c_date})".strip())
            elif isinstance(c, str):
                cert_strings.append(c)

    if cert_strings:
        sections["certifications"] = "\n".join(cert_strings)
        full_text_blocks.append(f"CERTIFICATIONS:\n" + "\n".join(cert_strings))

    full_text = "\n\n".join(full_text_blocks).strip()
    return full_text, sections


def build_weighted_resume_text(sections: Dict[str, str], raw_text: str) -> str:
    """
    Generates a section-weighted composite representation for embedding computation.
    Gives the 'Skills' section 2.5x-3x higher representation, followed by 'Experience'
    and 'Projects', whilst ensuring full resume context is retained.
    """
    skills = sections.get("skills", "").strip()
    experience = sections.get("experience", "").strip()
    projects = sections.get("projects", "").strip()
    summary = sections.get("summary", "").strip()

    if skills or experience or projects:
        weighted_components = []

        # Add Skills with enhanced emphasis
        if skills:
            weighted_components.append(f"CORE TECHNICAL SKILLS & PROFICIENCIES:\n{skills}")
            weighted_components.append(f"SKILLS:\n{skills}")

        # Add Experience & Projects
        if experience:
            weighted_components.append(f"WORK EXPERIENCE & ACHIEVEMENTS:\n{experience}")
        if projects:
            weighted_components.append(f"KEY TECHNICAL PROJECTS:\n{projects}")
        if summary:
            weighted_components.append(f"PROFESSIONAL SUMMARY:\n{summary}")

        # Retain entire resume background context
        weighted_components.append(f"COMPLETE RESUME CONTEXT:\n{raw_text}")

        return "\n\n".join(weighted_components)

    return raw_text
