import shutil
from pathlib import Path

from config.settings import VECTOR_DB_DIR

from core.embedding_engine import EmbeddingEngine
from core.vector_store import VectorStore
from core.ingestion_pipeline import DocumentIngestionPipeline
from core.rag_pipeline import RAGPipeline


class DocumentManager:
    """
    Central manager for document ingestion, persistence,
    document listing, retrieval, and question answering.
    """

    def __init__(
        self,
        vector_db_dir=VECTOR_DB_DIR,
        embedding_engine=None
    ):
        self.vector_db_dir = Path(vector_db_dir)

        # Load the embedding model only when required.
        self.embedding_engine = embedding_engine

        self.vector_store = None
        self.rag_pipeline = None

    def _get_embedding_engine(self):
        """
        Return the existing embedding engine or create one.
        """

        if self.embedding_engine is None:
            self.embedding_engine = EmbeddingEngine()

        return self.embedding_engine

    def ingest_directory(self, source_directory):
        """
        Process all PDFs in a directory and create a
        fresh persistent FAISS index.
        """

        embedding_engine = self._get_embedding_engine()

        ingestion_pipeline = DocumentIngestionPipeline(
            embedding_engine=embedding_engine
        )

        result = ingestion_pipeline.ingest_directory(
            source_directory=source_directory,
            output_directory=self.vector_db_dir
        )

        self.vector_store = result["vector_store"]

        # Connect the newly created index to the RAG pipeline.
        self.rag_pipeline = RAGPipeline(
            vector_store=self.vector_store,
            embedding_engine=embedding_engine
        )

        return result["summary"]

    def load_index(self):
        """
        Load an existing FAISS index from persistent storage.
        """

        self.vector_store = VectorStore.load(
            self.vector_db_dir
        )

        embedding_engine = self._get_embedding_engine()

        self.rag_pipeline = RAGPipeline(
            vector_store=self.vector_store,
            embedding_engine=embedding_engine
        )

        print("\nDocument index loaded and connected to RAG.")

        return self.list_indexed_documents()

    def list_indexed_documents(self):
        """
        Return a summary of documents stored in FAISS metadata.
        """

        if self.vector_store is None:
            raise RuntimeError(
                "No vector store loaded. "
                "Call load_index() or ingest_directory() first."
            )

        registry = {}

        for document in self.vector_store.documents:

            source = document.get("source", "Unknown")
            page = document.get("page_number", None)

            if source not in registry:
                registry[source] = {
                    "filename": source,
                    "pages": set(),
                    "chunk_count": 0
                }

            registry[source]["chunk_count"] += 1

            if page is not None:
                registry[source]["pages"].add(page)

        documents = []

        for source, details in sorted(registry.items()):

            pages = sorted(details["pages"])

            documents.append({
                "filename": source,
                "page_count": len(pages),
                "pages": pages,
                "chunk_count": details["chunk_count"]
            })

        return documents

    def _ensure_loaded(self):
        """
        Load the saved index automatically when needed.
        """

        if self.rag_pipeline is not None:
            return

        index_path = self.vector_db_dir / "faiss.index"

        if not index_path.exists():
            raise FileNotFoundError(
                "No saved document index found. "
                "Ingest documents before asking questions."
            )

        self.load_index()

    def retrieve(self, question, top_k=3):
        """
        Retrieve relevant chunks from the saved index.
        """

        self._ensure_loaded()

        return self.rag_pipeline.retrieve(
            question,
            top_k=top_k
        )

    def ask(self, question, top_k=3):
        """
        Answer a question using the loaded document index
        and Gemini-powered RAG pipeline.
        """

        self._ensure_loaded()

        return self.rag_pipeline.ask(
            question,
            top_k=top_k
        )

    def delete_document(self, filename, upload_directory):
    
        upload_directory = Path(upload_directory)
    
        if not filename or Path(filename).name != filename:
            raise ValueError("Invalid document filename.")
    
        file_path = upload_directory / filename
    
        if not file_path.exists() or not file_path.is_file():
            raise FileNotFoundError(
                f"Document not found: {filename}"
            )
    
        if file_path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF documents can be deleted.")
    
        # Delete the original PDF
        file_path.unlink()
    
        # Find remaining PDF documents
        remaining_pdfs = list(
            upload_directory.glob("*.pdf")
        )
    
        if not remaining_pdfs:
    
            # Remove the old vector database
            if self.vector_db_dir.exists():
                shutil.rmtree(self.vector_db_dir)
    
            self.vector_db_dir.mkdir(
                parents=True,
                exist_ok=True
            )
    
            self.vector_store = None
            self.rag_pipeline = None
    
            return {
                "deleted": filename,
                "remaining_documents": 0,
                "index_rebuilt": False
            }
    
        # Rebuild the index using remaining PDFs
        summary = self.ingest_directory(upload_directory)
    
        return {
            "deleted": filename,
            "remaining_documents": summary["pdf_count"],
            "index_rebuilt": True
        }