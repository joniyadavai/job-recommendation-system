"""
skills_engine.py
Backward-compatible wrapper re-exporting skill extraction, gap analysis,
and recommendation functions from services.skill_extractor and services.skill_database.
"""

from services.skill_database import get_skill_database, SkillDatabase
from services.skill_extractor import (
    extract_skills,
    extract_skills_exact,
    extract_skills_fuzzy,
    analyze_skill_gap,
    analyze_weighted_skill_gap,
    recommend_skills_to_learn,
    fuzzy_match_skill
)

# Populate legacy SKILL_TAXONOMY dictionary
SKILL_TAXONOMY = get_skill_database().alias_to_canonical

__all__ = [
    "extract_skills",
    "extract_skills_exact",
    "extract_skills_fuzzy",
    "analyze_skill_gap",
    "analyze_weighted_skill_gap",
    "recommend_skills_to_learn",
    "fuzzy_match_skill",
    "SKILL_TAXONOMY",
    "get_skill_database"
]
