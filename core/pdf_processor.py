
import pymupdf
from pathlib import Path


class PDFProcessor:
    """
    Extract text from PDF documents while preserving page numbers.
    """

    def __init__(self, pdf_path):
        self.pdf_path = Path(pdf_path)

    def validate_pdf(self):
        """
        Check whether the PDF exists and is valid.
        """

        if not self.pdf_path.exists():
            raise FileNotFoundError(
                f"PDF file not found: {self.pdf_path}"
            )

        if self.pdf_path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported.")

    def extract_pages(self):
        """
        Extract text from every page.

        Returns:
            List of dictionaries containing page number and text.
        """

        self.validate_pdf()

        extracted_pages = []

        try:
            with pymupdf.open(self.pdf_path) as document:

                if document.is_encrypted:
                    raise ValueError(
                        "Encrypted PDFs are not supported."
                    )

                if len(document) == 0:
                    raise ValueError("The PDF contains no pages.")

                for page_index, page in enumerate(document):

                    text = page.get_text("text").strip()

                    if text:
                        extracted_pages.append({
                            "page_number": page_index + 1,
                            "text": text,
                            "source": self.pdf_path.name
                        })

        except (FileNotFoundError, ValueError):
            raise

        except Exception as error:
            raise RuntimeError(
                f"Unable to process PDF: {error}"
            ) from error

        if not extracted_pages:
            raise ValueError(
                "No readable text found in this PDF. "
                "It may contain scanned images. OCR support "
                "will be considered as a future enhancement."
            )

        return extracted_pages

    def extract_full_text(self):
        """
        Combine all extracted pages into one text string.
        """

        pages = self.extract_pages()

        full_text = "\n\n".join(
            page["text"] for page in pages
        )

        return full_text
