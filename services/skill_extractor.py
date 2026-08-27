"""
services/skill_extractor.py
Fuzzy & Exact Skill Extraction, Weighted Skill Importance Matching,
and High-Impact Learning Recommendations.
Powered by RapidFuzz and Dynamic Skill Taxonomies.
"""

import re
from typing import List, Tuple, Dict, Set, Optional, Any
from rapidfuzz import fuzz, process
from services.skill_database import get_skill_database, SkillDatabase


# Special single-letter or ambiguous skills requiring strict regex word boundary patterns
SPECIAL_PATTERNS = {
    "C": re.compile(r'(?<![A-Za-z0-9+#_])C(?![A-Za-z0-9+#_])'),
    "R": re.compile(r'(?<![A-Za-z0-9+#_])R(?![A-Za-z0-9+#_])\s+(?:programming|scripting|language|code|packages|studio|data)', re.IGNORECASE),
    "Go": re.compile(r'(?<![A-Za-z0-9])(?:Go|Golang)(?![A-Za-z0-9])\s*(?:language|programming|developer|code|backend|microservices)?', re.IGNORECASE),
}


def _compile_exact_patterns(skill_db: SkillDatabase) -> List[Tuple[re.Pattern, str]]:
    """Compiles regex patterns for all aliases sorted by length descending for exact fast matching."""
    compiled = []
    aliases = skill_db.get_all_aliases()
    for alias in aliases:
        canonical_name = skill_db.get_canonical(alias)
        if not canonical_name:
            continue
        escaped = re.escape(alias)
        pattern = re.compile(r'(?<![a-zA-Z0-9])' + escaped + r'(?![a-zA-Z0-9])', re.IGNORECASE)
        compiled.append((pattern, canonical_name))
    return compiled


def extract_skills_exact(text: str, skill_db: Optional[SkillDatabase] = None) -> Set[str]:
    """
    Extracts skills using word-boundary exact regex patterns.
    """
    if not text or not isinstance(text, str):
        return set()

    db = skill_db or get_skill_database()
    patterns = _compile_exact_patterns(db)
    found_skills: Set[str] = set()

    for pattern, canonical_name in patterns:
        if pattern.search(text):
            found_skills.add(canonical_name)

    # Check special ambiguous patterns
    if SPECIAL_PATTERNS["R"].search(text):
        found_skills.add("R")

    if re.search(r'\bC\s+programming\b|\bC\s+language\b|\bembedded\s+C\b|\bC/C\+\+\b', text, re.IGNORECASE):
        found_skills.add("C")

    return found_skills


def extract_skills_fuzzy(
    text: str,
    threshold: float = 85.0,
    skill_db: Optional[SkillDatabase] = None
) -> Set[str]:
    """
    Performs fuzzy skill extraction using RapidFuzz on normalized text tokens and n-grams.
    Catches minor misspellings, hyphenation variations, and phrasing differences.
    """
    if not text or not isinstance(text, str):
        return set()

    db = skill_db or get_skill_database()
    found_skills: Set[str] = set()

    # Pre-clean text: replace punctuation with spaces but keep relevant technical symbols like +, #, .
    cleaned = re.sub(r'[,/|;:\(\)\[\]\{\}\n\r\t]', ' ', text)
    tokens = [t.strip().lower() for t in cleaned.split() if t.strip()]

    # Generate 1-gram, 2-gram, and 3-gram candidate phrases
    candidate_phrases: Set[str] = set()
    n_tokens = len(tokens)
    for i in range(n_tokens):
        candidate_phrases.add(tokens[i])
        if i + 1 < n_tokens:
            candidate_phrases.add(f"{tokens[i]} {tokens[i+1]}")
        if i + 2 < n_tokens:
            candidate_phrases.add(f"{tokens[i]} {tokens[i+1]} {tokens[i+2]}")

    aliases = db.get_all_aliases()
    # Filter aliases to only compare against reasonably long phrases for fuzzy matching to prevent false positives
    fuzzy_target_aliases = [a for a in aliases if len(a) >= 4]

    for candidate in candidate_phrases:
        if len(candidate) < 4:
            continue

        match_result = process.extractOne(
            candidate,
            fuzzy_target_aliases,
            scorer=fuzz.token_sort_ratio,
            score_cutoff=threshold
        )
        if match_result:
            matched_alias, score, _ = match_result
            canonical_name = db.get_canonical(matched_alias)
            if canonical_name:
                found_skills.add(canonical_name)

    return found_skills


def extract_skills(
    text: str,
    enable_fuzzy: bool = True,
    fuzzy_threshold: float = 88.0,
    skill_db: Optional[SkillDatabase] = None
) -> List[str]:
    """
    Master skill extraction pipeline combining fast exact regex matching
    with RapidFuzz fuzzy candidate detection.
    """
    if not text or not isinstance(text, str):
        return []

    db = skill_db or get_skill_database()
    exact_matches = extract_skills_exact(text, db)

    if enable_fuzzy:
        fuzzy_matches = extract_skills_fuzzy(text, threshold=fuzzy_threshold, skill_db=db)
        combined = exact_matches.union(fuzzy_matches)
    else:
        combined = exact_matches

    return sorted(list(combined))


def fuzzy_match_skill(candidate_skill: str, target_skill: str, threshold: float = 85.0) -> bool:
    """
    Checks if a candidate skill matches a target skill via canonical resolution or RapidFuzz similarity.
    """
    c_lower = candidate_skill.strip().lower()
    t_lower = target_skill.strip().lower()

    if c_lower == t_lower:
        return True

    db = get_skill_database()
    c_canonical = db.get_canonical(c_lower)
    t_canonical = db.get_canonical(t_lower)

    if c_canonical and t_canonical and c_canonical == t_canonical:
        return True

    score = fuzz.token_sort_ratio(c_lower, t_lower)
    return score >= threshold


def analyze_weighted_skill_gap(
    resume_skills: List[str],
    required_skills: List[str],
    preferred_skills: Optional[List[str]] = None,
    nice_to_have_skills: Optional[List[str]] = None,
    fuzzy_threshold: float = 85.0
) -> Dict[str, Any]:
    """
    Computes weighted skill match breakdown across Required, Preferred, and Nice-to-Have tiers.
    
    Weights:
        - Required: 1.0 (Highest priority)
        - Preferred: 0.6 (Medium priority)
        - Nice-to-have: 0.3 (Low priority bonus)

    Returns detailed match statistics, score breakdown, and formatted skill lists.
    """
    preferred_skills = preferred_skills or []
    nice_to_have_skills = nice_to_have_skills or []

    # Map candidate skills to canonical/lowercase
    db = get_skill_database()
    resume_canonical_set = {
        (db.get_canonical(s) or s).lower() for s in resume_skills
    }

    def evaluate_tier(target_list: List[str]) -> Tuple[List[str], List[str]]:
        matched = []
        missing = []
        for skill in target_list:
            canonical_target = (db.get_canonical(skill) or skill).lower()
            if canonical_target in resume_canonical_set:
                matched.append(skill)
            else:
                # Try fuzzy match against candidate skills
                is_matched = any(
                    fuzzy_match_skill(r_skill, skill, threshold=fuzzy_threshold)
                    for r_skill in resume_skills
                )
                if is_matched:
                    matched.append(skill)
                else:
                    missing.append(skill)
        return matched, missing

    matched_req, missing_req = evaluate_tier(required_skills)
    matched_pref, missing_pref = evaluate_tier(preferred_skills)
    matched_nice, missing_nice = evaluate_tier(nice_to_have_skills)

    # Weights
    w_req = 1.0
    w_pref = 0.6
    w_nice = 0.3

    total_possible_weight = (
        (len(required_skills) * w_req) +
        (len(preferred_skills) * w_pref) +
        (len(nice_to_have_skills) * w_nice)
    )

    total_earned_weight = (
        (len(matched_req) * w_req) +
        (len(matched_pref) * w_pref) +
        (len(matched_nice) * w_nice)
    )

    if total_possible_weight > 0:
        weighted_score = round((total_earned_weight / total_possible_weight) * 100.0, 2)
    else:
        weighted_score = 100.0

    # Unweighted basic overlap for required skills
    if required_skills:
        req_overlap_score = round((len(matched_req) / len(required_skills)) * 100.0, 2)
    else:
        req_overlap_score = 100.0

    return {
        "weighted_skill_score": weighted_score,
        "required_overlap_score": req_overlap_score,
        "matched_required": matched_req,
        "missing_required": missing_req,
        "matched_preferred": matched_pref,
        "missing_preferred": missing_pref,
        "matched_nice_to_have": matched_nice,
        "missing_nice_to_have": missing_nice,
        "all_matched": matched_req + matched_pref + matched_nice,
        "all_missing": missing_req + missing_pref + missing_nice,
        "total_required_count": len(required_skills),
        "matched_required_count": len(matched_req),
        "total_preferred_count": len(preferred_skills),
        "matched_preferred_count": len(matched_pref)
    }


def analyze_skill_gap(
    resume_skills: List[str],
    required_skills: List[str]
) -> Tuple[List[str], List[str], float]:
    """
    Backward-compatible wrapper for standard skill gap analysis.
    """
    result = analyze_weighted_skill_gap(resume_skills, required_skills)
    return result["matched_required"], result["missing_required"], result["required_overlap_score"]


def recommend_skills_to_learn(
    resume_skills: List[str],
    job_results: List[Dict[str, Any]],
    top_n_jobs: int = 5
) -> List[Dict[str, Any]]:
    """
    Analyzes missing required and preferred skills across the top N matching jobs
    and returns a prioritized list of recommended skills to learn with category and impact data.
    """
    db = get_skill_database()
    resume_canonical_set = {
        (db.get_canonical(s) or s).lower() for s in resume_skills
    }
    top_jobs = job_results[:top_n_jobs]
    skill_stats: Dict[str, Dict[str, Any]] = {}

    for job in top_jobs:
        job_title = job.get("title", job.get("Job Title", "Target Role"))
        # Check both missing_required and general missing_skills
        missing_req = job.get("missing_required", job.get("missing_skills", []))
        missing_pref = job.get("missing_preferred", [])

        # Required skills carry 2x priority weight in recommendations
        for skill in missing_req:
            can_s = (db.get_canonical(skill) or skill)
            if can_s.lower() not in resume_canonical_set:
                if can_s not in skill_stats:
                    skill_stats[can_s] = {
                        "skill": can_s,
                        "category": db.get_category_for_skill(can_s),
                        "count": 0,
                        "weight_score": 0.0,
                        "roles": [],
                        "is_required": True
                    }
                skill_stats[can_s]["count"] += 1
                skill_stats[can_s]["weight_score"] += 2.0
                if job_title not in skill_stats[can_s]["roles"]:
                    skill_stats[can_s]["roles"].append(job_title)

        # Preferred skills carry 1x priority weight
        for skill in missing_pref:
            can_s = (db.get_canonical(skill) or skill)
            if can_s.lower() not in resume_canonical_set:
                if can_s not in skill_stats:
                    skill_stats[can_s] = {
                        "skill": can_s,
                        "category": db.get_category_for_skill(can_s),
                        "count": 0,
                        "weight_score": 0.0,
                        "roles": [],
                        "is_required": False
                    }
                skill_stats[can_s]["count"] += 1
                skill_stats[can_s]["weight_score"] += 1.0
                if job_title not in skill_stats[can_s]["roles"]:
                    skill_stats[can_s]["roles"].append(job_title)

    # Sort descending by weighted impact score, then count
    recommendations = sorted(
        skill_stats.values(),
        key=lambda x: (x["weight_score"], x["count"]),
        reverse=True
    )
    return recommendations
