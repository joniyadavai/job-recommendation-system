"""
parser_engine.py
Backward-compatible wrapper re-exporting resume section parsing and weighted representation
functions from services.resume_parser.
"""

from services.resume_parser import (
    parse_resume_sections,
    parse_json_resume,
    build_weighted_resume_text,
    SECTION_PATTERNS
)

__all__ = [
    "parse_resume_sections",
    "parse_json_resume",
    "build_weighted_resume_text",
    "SECTION_PATTERNS"
]
