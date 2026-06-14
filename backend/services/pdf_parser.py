"""
PDF text extraction service for the University of Layyah AI Assistant.
Uses pdfplumber for robust text and table extraction from prospectuses,
fee documents, regulations, etc.
"""
import os
import logging
import re

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str) -> dict:
    """
    Extract text from a PDF file.

    Returns a dict with:
      - text: full extracted text
      - pages: number of pages
      - tables: list of extracted tables (as lists of rows)
      - title: inferred title from first page
    """
    try:
        import pdfplumber
    except ImportError:
        logger.error("pdfplumber is not installed. Run: pip install pdfplumber")
        return {"text": "", "pages": 0, "tables": [], "title": ""}

    if not os.path.exists(pdf_path):
        logger.warning(f"PDF not found: {pdf_path}")
        return {"text": "", "pages": 0, "tables": [], "title": ""}

    full_text_parts = []
    all_tables = []
    title = ""

    try:
        with pdfplumber.open(pdf_path) as pdf:
            num_pages = len(pdf.pages)
            logger.info(f"Parsing PDF: {pdf_path} ({num_pages} pages)")

            for page_idx, page in enumerate(pdf.pages):
                # Extract text
                page_text = page.extract_text() or ""
                if page_text.strip():
                    full_text_parts.append(page_text.strip())

                # Infer title from first page (first non-empty line)
                if page_idx == 0 and not title:
                    lines = [l.strip() for l in page_text.split("\n") if l.strip()]
                    if lines:
                        title = lines[0][:120]

                # Extract tables
                try:
                    tables = page.extract_tables() or []
                    for table in tables:
                        cleaned = []
                        for row in table:
                            cleaned_row = [
                                (cell or "").strip() for cell in row
                            ]
                            if any(cleaned_row):
                                cleaned.append(cleaned_row)
                        if cleaned:
                            all_tables.append(cleaned)
                except Exception:
                    pass  # tables are a bonus, not critical

        full_text = "\n\n".join(full_text_parts)
        # Clean up excessive whitespace
        full_text = re.sub(r"\n{3,}", "\n\n", full_text)
        full_text = re.sub(r" {2,}", " ", full_text)

        return {
            "text": full_text,
            "pages": num_pages,
            "tables": all_tables,
            "title": title,
        }

    except Exception as e:
        logger.error(f"Failed to parse PDF {pdf_path}: {e}")
        return {"text": "", "pages": 0, "tables": [], "title": ""}


def tables_to_text(tables: list) -> str:
    """Convert extracted tables to readable text format."""
    parts = []
    for i, table in enumerate(tables):
        if not table:
            continue
        header = table[0] if table else []
        rows = table[1:] if len(table) > 1 else []

        lines = [" | ".join(header)]
        lines.append("-" * len(lines[0]))
        for row in rows:
            lines.append(" | ".join(row))

        parts.append("\n".join(lines))

    return "\n\n".join(parts)
