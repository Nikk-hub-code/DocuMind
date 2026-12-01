from pathlib import Path

from config.settings import VECTOR_DB_DIR
from core.pdf_processor import PDFProcessor
from core.text_splitter import DocumentChunker
from core.embedding_engine import EmbeddingEngine
from core.vector_store import VectorStore


class DocumentIngestionPipeline:
    """
    Process multiple PDF documents, generate embeddings,
    build a FAISS index, and persist it to disk.
    """

    def __init__(
        self,
        embedding_engine=None,
        chunker=None
    ):
        self.embedding_engine = (
            embedding_engine
            if embedding_engine is not None
            else EmbeddingEngine()
        )

        self.chunker = (
            chunker
            if chunker is not None
            else DocumentChunker(
                chunk_size=800,
                chunk_overlap=150
            )
        )

    def ingest_directory(
        self,
        source_directory,
        output_directory=VECTOR_DB_DIR
    ):
        """
        Ingest every PDF in a directory and save one
        combined FAISS vector store.

        This builds a fresh index from all PDFs in the
        source directory. It does not append to an
        existing index.
        """

        source_directory = Path(source_directory)

        if not source_directory.exists():
            raise FileNotFoundError(
                f"Upload directory not found: {source_directory}"
            )

        if not source_directory.is_dir():
            raise NotADirectoryError(
                f"Expected a directory: {source_directory}"
            )

        pdf_files = sorted(
            path for path in source_directory.iterdir()
            if path.is_file()
            and path.suffix.lower() == ".pdf"
        )

        if not pdf_files:
            raise ValueError(
                f"No PDF documents found in {source_directory}"
            )

        all_chunks = []
        total_pages = 0

        # Process each PDF.
        for pdf_path in pdf_files:

            print(f"\nProcessing: {pdf_path.name}")

            processor = PDFProcessor(pdf_path)

            pages = processor.extract_pages()

            total_pages += len(pages)

            chunks = self.chunker.split_pages(pages)

            # Assign globally unique chunk IDs.
            for chunk in chunks:
                chunk["chunk_id"] = len(all_chunks)
                all_chunks.append(chunk)

            print(f"Pages extracted: {len(pages)}")
            print(f"Chunks generated: {len(chunks)}")

        # Generate embeddings for all document chunks.
        texts = [
            chunk["text"]
            for chunk in all_chunks
        ]

        print("\nGenerating document embeddings...")

        embeddings = (
            self.embedding_engine.generate_embeddings(texts)
        )

        # Build a fresh FAISS index.
        vector_store = VectorStore(
            embedding_dimension=(
                self.embedding_engine.embedding_dimension
            )
        )

        vector_store.add_documents(
            all_chunks,
            embeddings
        )

        # Persist the index and its metadata.
        vector_store.save(output_directory)

        summary = {
            "pdf_count": len(pdf_files),
            "page_count": total_pages,
            "chunk_count": len(all_chunks),
            "embedding_dimension": (
                self.embedding_engine.embedding_dimension
            ),
            "index_path": str(
                Path(output_directory) / "faiss.index"
            ),
            "metadata_path": str(
                Path(output_directory) / "metadata.json"
            )
        }

        print("\nDocument ingestion completed!")
        print("PDF files:", summary["pdf_count"])
        print("Total pages:", summary["page_count"])
        print("Total chunks:", summary["chunk_count"])
        print(
            "Embedding dimension:",
            summary["embedding_dimension"]
        )

        return {
            "summary": summary,
            "vector_store": vector_store
        }
