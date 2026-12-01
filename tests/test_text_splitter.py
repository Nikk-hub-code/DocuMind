
from core.pdf_processor import PDFProcessor
from core.text_splitter import DocumentChunker


def test_document_chunking():

    # Step 1: Extract PDF text
    processor = PDFProcessor("data/uploads/sample.pdf")
    pages = processor.extract_pages()

    # Step 2: Initialize chunker
    chunker = DocumentChunker(
        chunk_size=800,
        chunk_overlap=150
    )

    # Step 3: Generate chunks
    chunks = chunker.split_pages(pages)

    # Step 4: Display results
    print("\nText Chunking Successful!")

    print("Total pages:", len(pages))
    print("Total chunks:", len(chunks))

    print("\nFirst chunk:")
    print(chunks[0]["text"])

    print("\nFirst chunk metadata:")
    print("Chunk ID:", chunks[0]["chunk_id"])
    print("Page:", chunks[0]["page_number"])
    print("Source:", chunks[0]["source"])

    # Step 5: Verify chunk sizes
    print("\nChunk size verification:")

    for chunk in chunks:
        print(
            f"Chunk {chunk['chunk_id']}: "
            f"{len(chunk['text'])} characters"
        )

    assert all(
        len(chunk["text"]) <= 800
        for chunk in chunks
    )

    assert all(
        chunk["page_number"] > 0
        for chunk in chunks
    )

    assert all(
        chunk["source"] == "sample.pdf"
        for chunk in chunks
    )

    print("\nAll chunks passed validation!")


if __name__ == "__main__":
    test_document_chunking()
