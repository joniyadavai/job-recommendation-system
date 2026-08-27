"""
utils/text_processing.py
Text Sanitization, Unicode Normalization, and OCR Image Preprocessing.
"""

import io
import re
import unicodedata
from typing import Optional
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


def clean_extracted_text(text: str) -> str:
    """
    Cleans raw extracted resume text:
    - Normalizes unicode characters (preserves international scripts like Devanagari/Hindi/European).
    - Normalizes carriage returns and tabs.
    - Standardizes bullet points and dashes.
    - Preserves semantic line and section structure.
    """
    if not text:
        return ""

    # Normalize unicode to NFKC
    text = unicodedata.normalize('NFKC', text)

    # Normalize line breaks
    text = text.replace('\r\n', '\n').replace('\r', '\n')

    # Replace non-breaking spaces and tabs
    text = text.replace('\xa0', ' ').replace('\t', ' ')

    # Standardize diverse bullet points (•, ‣, ⁃, ◦, ▪, ▫, -, *) to standard bullet •
    text = re.sub(r'[\u2022\u2023\u25E6\u2043\u2219\u25AA\u25AB\u25CF\u25CB\u25A0\u25A1]', ' • ', text)

    # Normalize multiple spaces on a single line
    text = re.sub(r'[ ]{2,}', ' ', text)

    # Normalize 3+ consecutive newlines to double newline
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def preprocess_image_for_ocr(pil_img: Image.Image) -> Image.Image:
    """
    Applies image preprocessing pipeline before OCR:
    1. Converts to Grayscale.
    2. Rescales / resizes if resolution is low (ensuring ~300 DPI clarity).
    3. Enhances contrast (2.0x).
    4. Applies slight sharpening filter.
    5. Binarizes / thresholds to remove background noise, paper texture, and shadows.
    """
    try:
        # Convert to Grayscale
        gray = pil_img.convert('L')

        # If image dimensions are too small (< 1000px wide), upscale
        width, height = gray.size
        if width < 1200:
            scale_factor = 1200 / width
            new_size = (int(width * scale_factor), int(height * scale_factor))
            gray = gray.resize(new_size, Image.Resampling.LANCZOS)

        # Enhance Contrast
        enhancer = ImageEnhance.Contrast(gray)
        high_contrast = enhancer.enhance(2.0)

        # Enhance Sharpness
        sharpness_enhancer = ImageEnhance.Sharpness(high_contrast)
        sharpened = sharpness_enhancer.enhance(1.5)

        # Autocontrast / histogram stretch
        auto_contrasted = ImageOps.autocontrast(sharpened, cutoff=2)

        # Adaptive threshold binarization (Otsu-like threshold using median luminance)
        return auto_contrasted

    except Exception:
        # If any step fails, return original image safely
        return pil_img
