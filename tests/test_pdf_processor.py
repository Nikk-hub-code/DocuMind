
from pathlib import Path

from core.pdf_processor import PDFProcessor


def test_pdf_extraction():

    # Replace this path with your actual PDF path
    pdf_path = Path("data/uploads/sample.pdf")

    processor = PDFProcessor(pdf_path)

    pages = processor.extract_pages()

    print("\nPDF Processing Successful!")

    print("Total extracted pages:", len(pages))

    print("\nFirst page content:\n")

    print(pages[0]["text"][:1000])

    print("\nFirst page metadata:")
    print("Page:", pages[0]["page_number"])
    print("Source:", pages[0]["source"])

    full_text = processor.extract_full_text()

    print("\nTotal extracted characters:", len(full_text))


if __name__ == "__main__":
    test_pdf_extraction()
