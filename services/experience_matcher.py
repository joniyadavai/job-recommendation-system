"""
services/experience_matcher.py
Detects candidate seniority level and total years of experience from resume text,
and computes compatibility against job role requirements.
"""

import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple, List


# Seniority Level Hierarchy (0 = lowest, 6 = highest)
SENIORITY_HIERARCHY = {
    "Intern": 0,
    "Entry Level": 1,
    "Junior": 1,
    "Associate": 1,
    "Mid Level": 2,
    "Mid": 2,
    "Senior": 3,
    "Sr": 3,
    "Lead": 4,
    "Tech Lead": 4,
    "Staff": 4,
    "Principal": 5,
    "Architect": 5,
    "Director": 6,
    "Executive": 6
}

# Regex patterns for detecting seniority keywords in job titles and summaries
SENIORITY_PATTERNS = [
    (re.compile(r'\b(?:director|vp|head\s+of|chief|executive)\b', re.IGNORECASE), "Director"),
    (re.compile(r'\b(?:principal|architect|distinguished)\b', re.IGNORECASE), "Principal"),
    (re.compile(r'\b(?:lead|team\s+lead|tech\s+lead|staff\s+engineer)\b', re.IGNORECASE), "Lead"),
    (re.compile(r'\b(?:senior|sr\.?|sr\b|specialist)\b', re.IGNORECASE), "Senior"),
    (re.compile(r'\b(?:mid-level|mid\s+level|intermediate|experienced)\b', re.IGNORECASE), "Mid Level"),
    (re.compile(r'\b(?:junior|jr\.?|jr\b|associate|entry-level|entry\s+level|graduate|fresher)\b', re.IGNORECASE), "Junior"),
    (re.compile(r'\b(?:intern|internship|trainee)\b', re.IGNORECASE), "Intern")
]


def extract_years_of_experience(text: str) -> float:
    """
    Extracts total years of experience from explicit mentions and date ranges.
    Returns estimated total years as a float.
    """
    if not text:
        return 0.0

    explicit_years = []

    # Pattern 1: Explicit mentions like "5+ years of experience", "3.5 yrs experience", "over 4 years"
    p1 = re.compile(
        r'(?:(?:over|more\s+than|around|about|\+)\s*)?(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)(?:\s+of)?\s*(?:experience|work\s+experience|professional\s+experience|industry\s+experience)?',
        re.IGNORECASE
    )
    for match in p1.finditer(text):
        try:
            val = float(match.group(1))
            if 0.5 <= val <= 40:
                explicit_years.append(val)
        except ValueError:
            pass

    # Pattern 2: Year date ranges like "2019 - 2023", "2021 - Present", "2018 to Present"
    current_year = datetime.now().year
    p2 = re.compile(
        r'\b(20[0-2]\d|199\d)\s*(?:-|–|—|to)\s*(20[0-2]\d|present|current|now)\b',
        re.IGNORECASE
    )

    date_range_total_years = 0.0
    found_ranges = []

    for match in p2.finditer(text):
        start_yr = int(match.group(1))
        end_str = match.group(2).lower()
        if end_str in ("present", "current", "now"):
            end_yr = current_year
        else:
            end_yr = int(end_str)

        duration = max(0.5, end_yr - start_yr)
        if 0 < duration <= 40:
            found_ranges.append((start_yr, end_yr, duration))

    if found_ranges:
        # Avoid simple double counting if overlapping, estimate overall span
        earliest_start = min(r[0] for r in found_ranges)
        latest_end = max(r[1] for r in found_ranges)
        span = float(latest_end - earliest_start)
        # Cap span to reasonable maximum
        if span > 0:
            date_range_total_years = min(span, 40.0)

    # Combine signals: take max of explicit mention or date span
    candidates = explicit_years + ([date_range_total_years] if date_range_total_years > 0 else [])
    if candidates:
        return round(max(candidates), 1)

    return 0.0


def detect_seniority_level(text: str, years_of_exp: Optional[float] = None) -> str:
    """
    Detects seniority level based on titles, keywords, and years of experience.
    """
    if not text:
        return "Entry Level"

    # 1. Keyword pattern search
    detected_keyword_levels = []
    for pattern, level in SENIORITY_PATTERNS:
        if pattern.search(text):
            detected_keyword_levels.append(level)

    # If years of experience was not provided, extract it
    if years_of_exp is None:
        years_of_exp = extract_years_of_experience(text)

    # Experience heuristic:
    # 0-1 yr: Entry Level / Junior
    # 2-4 yrs: Mid Level
    # 5-8 yrs: Senior
    # 8-12 yrs: Lead / Architect
    # 12+ yrs: Principal / Director
    exp_level = "Entry Level"
    if years_of_exp >= 12:
        exp_level = "Principal"
    elif years_of_exp >= 8:
        exp_level = "Lead"
    elif years_of_exp >= 5:
        exp_level = "Senior"
    elif years_of_exp >= 2:
        exp_level = "Mid Level"
    elif years_of_exp >= 0.5:
        exp_level = "Junior"
    else:
        exp_level = "Entry Level"

    if not detected_keyword_levels:
        return exp_level

    # Pick the highest keyword level that is reasonably supported by experience
    highest_keyword = max(
        detected_keyword_levels,
        key=lambda x: SENIORITY_HIERARCHY.get(x, 1)
    )

    # If experience is 0 (unspecified) but strong title keyword exists, trust title
    if years_of_exp == 0:
        return highest_keyword

    # Harmonize keyword level with experience level
    kw_val = SENIORITY_HIERARCHY.get(highest_keyword, 1)
    exp_val = SENIORITY_HIERARCHY.get(exp_level, 1)

    # If keyword is within 1 step of experience, return keyword
    if abs(kw_val - exp_val) <= 1:
        return highest_keyword
    
    # Otherwise return the balanced middle
    return highest_keyword if kw_val < exp_val else exp_level


def calculate_experience_match_score(
    candidate_years: float,
    min_required_years: Optional[float] = None
) -> float:
    """
    Computes experience match percentage (0-100%).
    """
    if min_required_years is None or min_required_years <= 0:
        return 100.0

    if candidate_years >= min_required_years:
        return 100.0

    # Proportional score if below min required
    ratio = candidate_years / min_required_years
    # Exponential scaling: candidate with 2 yrs for 3 yr job gets ~75%, 1 yr gets ~50%
    score = round(max(30.0, (ratio ** 0.8) * 100.0), 2)
    return score


def calculate_seniority_match_score(
    candidate_level: str,
    target_job_level: Optional[str] = None
) -> float:
    """
    Computes seniority compatibility score (0-100%).
    """
    if not target_job_level:
        return 100.0

    c_val = SENIORITY_HIERARCHY.get(candidate_level, 2)
    t_val = SENIORITY_HIERARCHY.get(target_job_level, 2)

    diff = c_val - t_val

    if diff == 0:
        return 100.0  # Perfect match
    elif diff == 1:
        return 92.0   # Slightly overqualified (e.g. Senior for Mid) -> Great match
    elif diff == -1:
        return 80.0   # Slightly underqualified (e.g. Mid for Senior) -> Good match
    elif diff == 2:
        return 85.0   # Overqualified (e.g. Lead for Mid) -> Decent
    elif diff == -2:
        return 60.0   # Noticeably underqualified (e.g. Junior for Senior)
    elif diff < -2:
        return 40.0   # Significant seniority gap (e.g. Intern for Lead)
    else:
        return 75.0   # Significant overqualification


def evaluate_candidate_experience(
    resume_text: str,
    experience_section_text: Optional[str] = None,
    job_seniority: Optional[str] = None,
    job_min_experience_years: Optional[float] = None
) -> Dict[str, Any]:
    """
    Full evaluation of candidate experience and compatibility with a job role.
    """
    search_text = f"{experience_section_text or ''}\n{resume_text}"
    years_exp = extract_years_of_experience(search_text)
    detected_seniority = detect_seniority_level(search_text, years_exp)

    exp_score = calculate_experience_match_score(years_exp, job_min_experience_years)
    sen_score = calculate_seniority_match_score(detected_seniority, job_seniority)

    # Combined experience & seniority sub-score
    combined_score = round((0.5 * exp_score) + (0.5 * sen_score), 2)

    return {
        "candidate_years_of_experience": years_exp,
        "candidate_seniority": detected_seniority,
        "job_min_experience_years": job_min_experience_years or 0,
        "job_seniority": job_seniority or "Mid Level",
        "experience_score": exp_score,
        "seniority_score": sen_score,
        "combined_experience_score": combined_score
    }
