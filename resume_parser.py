"""
resume_parser.py
Extracts raw text from uploaded PDF or DOCX resumes.
Works with Streamlit's UploadedFile objects and plain file paths,
which makes the functions easy to unit test.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Union

from pypdf import PdfReader
from docx import Document as DocxDocument

FileLike = Union[str, Path, "BytesIO"]

MAX_FILE_SIZE_MB = 5
ALLOWED_EXTENSIONS = {"pdf", "docx"}


class UnsupportedFileError(ValueError):
    """Raised when a file type or size is not allowed."""


def _get_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def validate_file(filename: str, size_bytes: int) -> None:
    """Validate file type and size before any parsing happens."""
    extension = _get_extension(filename)
    if extension not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileError(
            f"Unsupported file type '.{extension}'. Please upload a PDF or DOCX file."
        )
    if size_bytes > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise UnsupportedFileError(
            f"File is too large. Please keep resumes under {MAX_FILE_SIZE_MB} MB."
        )


def extract_text_from_pdf(file_obj) -> str:
    """Extract text from every page of a PDF file-like object."""
    reader = PdfReader(file_obj)
    pages_text = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages_text.append(page_text)
    return "\n".join(pages_text)


def extract_text_from_docx(file_obj) -> str:
    """Extract text from every paragraph (and table cell) of a DOCX file."""
    document = DocxDocument(file_obj)
    parts = [paragraph.text for paragraph in document.paragraphs]

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text:
                    parts.append(cell.text)

    return "\n".join(parts)


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    """
    Extract raw text from a resume given its filename (used to detect
    type) and its raw bytes. Works for both a Streamlit upload and a
    file read from disk.
    """
    validate_file(filename, len(file_bytes))
    extension = _get_extension(filename)
    buffer = BytesIO(file_bytes)

    if extension == "pdf":
        text = extract_text_from_pdf(buffer)
    elif extension == "docx":
        text = extract_text_from_docx(buffer)
    else:
        raise UnsupportedFileError(f"Unsupported file type '.{extension}'.")

    if not text.strip():
        raise ValueError(
            "No readable text was found in this resume. "
            "Scanned image-only PDFs are not supported without OCR."
        )
    return text


def extract_resume_text_from_path(path: FileLike) -> str:
    """Convenience wrapper for reading a resume straight from disk."""
    path = Path(path)
    return extract_resume_text(path.name, path.read_bytes())
