from langchain_text_splitters import RecursiveCharacterTextSplitter


class DocumentChunker:
    """
    Split extracted PDF pages into smaller text chunks.
    Preserve page number and source metadata.
    """

    def __init__(self, chunk_size=800, chunk_overlap=150):

        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive.")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size."
            )

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
            length_function=len
        )

    def split_pages(self, extracted_pages):

        if not extracted_pages:
            raise ValueError("No extracted pages provided.")

        documents = []

        for page in extracted_pages:

            text = page["text"].strip()

            if not text:
                continue

            chunks = self.splitter.split_text(text)

            for chunk in chunks:

                documents.append({
                    "chunk_id": len(documents),
                    "text": chunk,
                    "page_number": page["page_number"],
                    "source": page["source"]
                })

        if not documents:
            raise ValueError("No text chunks could be generated.")

        return documents
