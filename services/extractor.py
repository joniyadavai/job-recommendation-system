"""
services/extractor.py
Multi-Format Resume Document Extractor supporting PDF, DOCX, and JSON resumes.
Features PyMuPDF, python-docx, docx2txt, and Scanned-PDF OCR with Image Preprocessing.
"""

import io
import json
from typing import Tuple, Dict, Any, Optional
from PIL import Image

try:
    import pymupdf as fitz
except ImportError:
    try:
        import fitz
    except ImportError:
        fitz = None

try:
    import docx2txt
except ImportError:
    docx2txt = None

try:
    import docx
except ImportError:
    docx = None

try:
    import pytesseract
except ImportError:
    pytesseract = None

from utils.text_processing import clean_extracted_text, preprocess_image_for_ocr
from services.resume_parser import parse_json_resume


def validate_file(uploaded_file, max_size_mb: float = 5.0) -> Tuple[bool, Optional[str]]:
    """
    Validates uploaded file presence, size, and supported extensions (.pdf, .docx, .json).
    """
    if uploaded_file is None:
        return False, "No file uploaded."

    filename = uploaded_file.name.lower()
    valid_exts = (".pdf", ".docx", ".json")
    if not any(filename.endswith(ext) for ext in valid_exts):
        return False, f"Unsupported file type '{uploaded_file.name}'. Please upload a PDF, DOCX, or JSON file."

    # Check file size (5MB max)
    file_bytes = uploaded_file.getvalue()
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > max_size_mb:
        return False, f"File size ({size_mb:.2f} MB) exceeds maximum allowed limit of {max_size_mb:.0f} MB."

    if len(file_bytes) == 0:
        return False, "The uploaded file is empty (0 bytes)."

    return True, None


def extract_text_from_pdf(file_bytes: bytes) -> Tuple[str, Dict[str, Any]]:
    """
    Extracts text from PDF bytes using PyMuPDF.
    If extracted text is near-empty (< 50 characters), triggers OCR fallback using
    PyMuPDF page rendering, Pillow image preprocessing, and PyTesseract.
    """
    if fitz is None:
        raise ImportError("PyMuPDF (fitz) is not installed. Please install PyMuPDF.")

    extracted_pages = []
    ocr_used = False
    ocr_status = "Not required"
    page_count = 0

    try:
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            page_count = len(doc)
            for page_num in range(page_count):
                page = doc[page_num]
                page_text = page.get_text().strip()
                if page_text:
                    extracted_pages.append(page_text)

            combined_text = "\n\n".join(extracted_pages).strip()

            # Scanned PDF Check: If text is near-empty across all pages
            if len(combined_text) < 50 and page_count > 0:
                if pytesseract is None:
                    ocr_status = "OCR unavailable: pytesseract library is not installed."
                else:
                    ocr_pages = []
                    try:
                        for page_num in range(page_count):
                            page = doc[page_num]
                            # Render page to high-res pixmap (DPI 200 for accurate OCR)
                            pix = page.get_pixmap(dpi=200)
                            img_data = pix.tobytes("png")
                            raw_img = Image.open(io.BytesIO(img_data))

                            # Apply image enhancement pipeline before OCR
                            preprocessed_img = preprocess_image_for_ocr(raw_img)

                            # Run OCR via PyTesseract
                            page_ocr_text = pytesseract.image_to_string(preprocessed_img)
                            if page_ocr_text.strip():
                                ocr_pages.append(page_ocr_text.strip())

                        ocr_combined = "\n\n".join(ocr_pages).strip()
                        if len(ocr_combined) > len(combined_text):
                            combined_text = ocr_combined
                            ocr_used = True
                            ocr_status = "OCR successfully extracted text from scanned pages with image enhancement."
                    except Exception as e:
                        ocr_error_msg = str(e)
                        if "tesseract is not installed" in ocr_error_msg.lower() or "not found" in ocr_error_msg.lower():
                            ocr_status = (
                                "Scanned PDF detected. Tesseract OCR binary was not found on your system. "
                                "Please upload a digital PDF/DOCX or install Tesseract OCR."
                            )
                        else:
                            ocr_status = f"OCR failed: {ocr_error_msg}"

    except Exception as e:
        raise RuntimeError(f"Error parsing PDF document: {str(e)}")

    metadata = {
        "file_type": "PDF",
        "page_count": page_count,
        "ocr_used": ocr_used,
        "ocr_status": ocr_status,
        "character_count": len(combined_text),
        "word_count": len(combined_text.split())
    }

    return clean_extracted_text(combined_text), metadata


def extract_text_from_docx(file_bytes: bytes) -> Tuple[str, Dict[str, Any]]:
    """
    Extracts text from DOCX bytes using docx2txt or python-docx fallback.
    """
    text = ""
    extractor_used = "docx2txt"

    try:
        if docx2txt is not None:
            text = docx2txt.process(io.BytesIO(file_bytes))
        elif docx is not None:
            extractor_used = "python-docx"
            doc = docx.Document(io.BytesIO(file_bytes))
            text = "\n".join([p.text for p in doc.paragraphs if p.text])
        else:
            raise ImportError("Neither docx2txt nor python-docx is installed.")
    except Exception as e:
        if docx is not None and extractor_used == "docx2txt":
            try:
                doc = docx.Document(io.BytesIO(file_bytes))
                text = "\n".join([p.text for p in doc.paragraphs if p.text])
                extractor_used = "python-docx (fallback)"
            except Exception as e2:
                raise RuntimeError(f"Failed to extract DOCX text: {str(e2)}")
        else:
            raise RuntimeError(f"Failed to extract DOCX text: {str(e)}")

    metadata = {
        "file_type": "DOCX",
        "extractor_used": extractor_used,
        "ocr_used": False,
        "ocr_status": "Not required for DOCX",
        "character_count": len(text),
        "word_count": len(text.split())
    }

    return clean_extracted_text(text), metadata


def extract_text_from_json(file_bytes: bytes) -> Tuple[str, Dict[str, Any]]:
    """
    Extracts and standardizes structured resume text from a JSON resume file.
    """
    try:
        json_content = json.loads(file_bytes.decode('utf-8'))
        full_text, sections = parse_json_resume(json_content)
    except Exception as e:
        raise ValueError(f"Error parsing JSON resume: {str(e)}")

    metadata = {
        "file_type": "JSON",
        "extractor_used": "json-resume-parser",
        "ocr_used": False,
        "ocr_status": "Not required for structured JSON",
        "character_count": len(full_text),
        "word_count": len(full_text.split()),
        "parsed_sections": sections
    }

    return clean_extracted_text(full_text), metadata


def extract_resume_text(uploaded_file) -> Tuple[str, Dict[str, Any]]:
    """
    Master function to validate and extract resume text from an uploaded file object.
    Supports PDF, DOCX, and JSON formats.
    """
    is_valid, error_msg = validate_file(uploaded_file)
    if not is_valid:
        raise ValueError(error_msg)

    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif filename.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    elif filename.endswith(".json"):
        return extract_text_from_json(file_bytes)
    else:
        raise ValueError("Unsupported format. Please provide a .pdf, .docx, or .json file.")
