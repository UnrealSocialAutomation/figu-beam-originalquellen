#!/usr/bin/env python3
"""Shared page-aware PDF text extraction for the search variants."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator


@dataclass(frozen=True)
class PdfPageText:
    page_number: int
    text: str
    ocr_used: bool


def normalize_text(text: str) -> str:
    """Normalize PDF text while preserving paragraph boundaries."""
    text = text.replace("\u00ad", "")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _ocr_page(page: object, language: str, dpi: int) -> str:
    try:
        from PIL import Image
        import pytesseract
    except ImportError as error:
        raise RuntimeError(
            "OCR requires Pillow and pytesseract. Install requirements-search.txt."
        ) from error

    pixmap = page.get_pixmap(dpi=dpi, alpha=False)
    image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
    try:
        return pytesseract.image_to_string(image, lang=language)
    except pytesseract.TesseractNotFoundError as error:
        raise RuntimeError(
            "OCR requires the Tesseract executable. Install Tesseract and add it to PATH."
        ) from error


def extract_pdf_pages(
    pdf_path: Path,
    *,
    use_ocr: bool = False,
    ocr_language: str = "deu+eng",
    min_text_chars: int = 20,
    dpi: int = 200,
) -> Iterator[PdfPageText]:
    """Yield normalized text and page numbers, optionally OCRing sparse pages."""
    try:
        import pymupdf
    except ImportError as error:
        raise RuntimeError(
            "PDF text extraction requires PyMuPDF. Install requirements-search.txt."
        ) from error

    if not pdf_path.is_file():
        raise FileNotFoundError(pdf_path)

    with pymupdf.open(str(pdf_path)) as document:
        for page_index, page in enumerate(document):
            text = normalize_text(page.get_text("text"))
            ocr_used = False
            if use_ocr and len(re.sub(r"\s+", "", text)) < min_text_chars:
                text = normalize_text(_ocr_page(page, ocr_language, dpi))
                ocr_used = True
            yield PdfPageText(page_index + 1, text, ocr_used)
