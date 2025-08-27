"""PDF processing utilities for consent form analysis."""

from pathlib import Path
from typing import Optional, Dict, Any
import fitz  # PyMuPDF
from .common_utils.error_handling import handle_errors, ProcessingError
from .common_utils.logging_config import get_logger

logger = get_logger(__name__)


class PDFProcessor:
    """Process PDF documents for text extraction and analysis."""

    def __init__(self):
        """Initialize PDF processor."""
        self.supported_formats = ['.pdf']

    @handle_errors
    def extract_text_from_file(self, file_path: Path) -> str:
        """
        Extract text from PDF file.

        Args:
            file_path: Path to PDF file

        Returns:
            Extracted text content

        Raises:
            ProcessingError: If PDF processing fails
        """
        if not file_path.exists():
            raise ProcessingError(f"File not found: {file_path}")

        if file_path.suffix.lower() not in self.supported_formats:
            raise ProcessingError(f"Unsupported file format: {file_path.suffix}")

        try:
            # Open PDF document
            doc = fitz.open(str(file_path))

            text_content = []
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                text_content.append(text)

            doc.close()

            full_text = '\n\n'.join(text_content)

            if not full_text.strip():
                raise ProcessingError("No text content found in PDF")

            logger.info(f"Extracted {len(full_text)} characters from {file_path.name}")
            return full_text

        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            raise ProcessingError(f"Failed to extract text from PDF: {str(e)}")

    @handle_errors
    def extract_text_from_bytes(self, pdf_bytes: bytes, filename: str = "uploaded.pdf") -> str:
        """
        Extract text from PDF bytes.

        Args:
            pdf_bytes: PDF content as bytes
            filename: Original filename for logging

        Returns:
            Extracted text content

        Raises:
            ProcessingError: If PDF processing fails
        """
        try:
            # Open PDF from bytes
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")

            text_content = []
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                text_content.append(text)

            doc.close()

            full_text = '\n\n'.join(text_content)

            if not full_text.strip():
                raise ProcessingError("No text content found in uploaded PDF")

            logger.info(f"Extracted {len(full_text)} characters from uploaded PDF")
            return full_text

        except Exception as e:
            logger.error(f"Error extracting text from uploaded PDF: {e}")
            raise ProcessingError(f"Failed to extract text from PDF: {str(e)}")

    def get_document_info(self, file_path: Path) -> Dict[str, Any]:
        """
        Get basic information about PDF document.

        Args:
            file_path: Path to PDF file

        Returns:
            Dictionary with document information
        """
        try:
            doc = fitz.open(str(file_path))

            info = {
                "filename": file_path.name,
                "pages": len(doc),
                "title": doc.metadata.get("title", ""),
                "author": doc.metadata.get("author", ""),
                "subject": doc.metadata.get("subject", ""),
                "creator": doc.metadata.get("creator", ""),
                "producer": doc.metadata.get("producer", ""),
                "creation_date": doc.metadata.get("creationDate", ""),
                "modification_date": doc.metadata.get("modDate", "")
            }

            doc.close()
            return info

        except Exception as e:
            logger.error(f"Error getting document info: {e}")
            return {"filename": file_path.name, "error": str(e)}

    def split_into_sections(self, text: str) -> Dict[str, str]:
        """
        Split document text into logical sections.

        Args:
            text: Full document text

        Returns:
            Dictionary of section name to section text
        """
        sections = {}

        # Common section headers in consent forms
        section_headers = [
            "introduction", "purpose", "procedures", "risks", "benefits",
            "alternatives", "confidentiality", "rights", "contact", "consent",
            "signature", "witness"
        ]

        lines = text.split('\n')
        current_section = "main"
        current_content = []

        for line in lines:
            line_lower = line.lower().strip()

            # Check if line is a section header
            for header in section_headers:
                if header in line_lower and len(line.strip()) < 100:  # Reasonable header length
                    # Save previous section
                    if current_content:
                        sections[current_section] = '\n'.join(current_content)
                        current_content = []

                    current_section = header
                    break

            current_content.append(line)

        # Save final section
        if current_content:
            sections[current_section] = '\n'.join(current_content)

        return sections