"""
extractor.py
Backward-compatible wrapper re-exporting document extraction functions from services.extractor.
"""

from services.extractor import (
    validate_file,
    clean_extracted_text,
    extract_text_from_pdf,
    extract_text_from_docx,
    extract_text_from_json,
    extract_resume_text
)

__all__ = [
    "validate_file",
    "clean_extracted_text",
    "extract_text_from_pdf",
    "extract_text_from_docx",
    "extract_text_from_json",
    "extract_resume_text"
]
