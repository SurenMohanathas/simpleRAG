"""
Text extraction utilities for different file formats
"""
import os
from typing import Dict, Any
from pathlib import Path
import structlog

logger = structlog.get_logger()


def extract_text_from_txt(file_path: str) -> str:
    """Extract text from TXT file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        # Try with different encoding
        with open(file_path, 'r', encoding='latin-1') as f:
            return f.read()


def extract_text_from_md(file_path: str) -> str:
    """Extract text from Markdown file"""
    return extract_text_from_txt(file_path)


def extract_text_from_pdf(file_path: str) -> Dict[str, Any]:
    """
    Extract text from PDF file with page information
    Returns: dict with 'text' and 'pages' (list of page texts)
    """
    try:
        import pdfplumber

        pages = []
        full_text = []

        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                pages.append({
                    'page_number': i + 1,
                    'text': page_text
                })
                full_text.append(page_text)

        return {
            'text': '\n\n'.join(full_text),
            'pages': pages,
            'num_pages': len(pages)
        }
    except Exception as e:
        logger.error("pdf_extraction_failed", error=str(e))
        # Fallback to pypdf2
        return extract_text_from_pdf_fallback(file_path)


def extract_text_from_pdf_fallback(file_path: str) -> Dict[str, Any]:
    """Fallback PDF extraction using pypdf2"""
    try:
        from PyPDF2 import PdfReader

        reader = PdfReader(file_path)
        pages = []
        full_text = []

        for i, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            pages.append({
                'page_number': i + 1,
                'text': page_text
            })
            full_text.append(page_text)

        return {
            'text': '\n\n'.join(full_text),
            'pages': pages,
            'num_pages': len(pages)
        }
    except Exception as e:
        logger.error("pdf_fallback_extraction_failed", error=str(e))
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from DOCX file"""
    try:
        from docx import Document

        doc = Document(file_path)
        paragraphs = []

        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text)

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text)

        return '\n\n'.join(paragraphs)
    except Exception as e:
        logger.error("docx_extraction_failed", error=str(e))
        raise ValueError(f"Failed to extract text from DOCX: {str(e)}")


def extract_text(file_path: str, file_type: str) -> Dict[str, Any]:
    """
    Extract text from file based on type

    Args:
        file_path: Path to the file
        file_type: File extension (pdf, docx, txt, md)

    Returns:
        Dict with 'text' and optional metadata like 'pages'
    """
    file_type = file_type.lower().replace('.', '')

    logger.info("extracting_text", file_path=file_path, file_type=file_type)

    try:
        if file_type == 'pdf':
            result = extract_text_from_pdf(file_path)
        elif file_type == 'docx':
            text = extract_text_from_docx(file_path)
            result = {'text': text, 'pages': None}
        elif file_type in ['txt', 'md']:
            text = extract_text_from_txt(file_path)
            result = {'text': text, 'pages': None}
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

        logger.info(
            "text_extracted",
            file_type=file_type,
            text_length=len(result['text']),
            has_pages=result.get('pages') is not None
        )

        return result

    except Exception as e:
        logger.error("text_extraction_error", file_path=file_path, error=str(e))
        raise
