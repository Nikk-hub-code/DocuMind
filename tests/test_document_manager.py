
import shutil
import tempfile
from pathlib import Path

from config.settings import UPLOAD_DIR
from core.embedding_engine import EmbeddingEngine
from core.document_manager import DocumentManager


def main():

    sample_pdf = UPLOAD_DIR / "sample.pdf"

    if not sample_pdf.exists():
        raise FileNotFoundError(
            f"Sample PDF not found: {sample_pdf}"
        )

    with tempfile.TemporaryDirectory() as temp_dir:

        temp_dir = Path(temp_dir)

        # 1. Create temporary upload and vector database folders.
        upload_dir = temp_dir / "uploads"
        vector_db_dir = temp_dir / "vector_db"

        upload_dir.mkdir()

        # 2. Copy the sample PDF under two different filenames.
        shutil.copy2(
            sample_pdf,
            upload_dir / "resume_one.pdf"
        )

        shutil.copy2(
            sample_pdf,
            upload_dir / "resume_two.pdf"
        )

        # 3. Load the embedding model.
        embedding_engine = EmbeddingEngine()

        # 4. Initialize the document manager.
        manager = DocumentManager(
            vector_db_dir=vector_db_dir,
            embedding_engine=embedding_engine
        )

        # 5. Ingest both PDFs.
        print("\nSTARTING DOCUMENT INGESTION")

        summary = manager.ingest_directory(upload_dir)

        print("\nINGESTION SUMMARY")

        for key, value in summary.items():
            print(f"{key}: {value}")

        assert summary["pdf_count"] == 2

        # 6. Check the document registry.
        documents = manager.list_indexed_documents()

        print("\nINDEXED DOCUMENTS")

        for document in documents:
            print(document)

        assert len(documents) == 2

        # 7. Simulate creating a new manager instance.
        # This manager must load the saved index.
        print("\nSIMULATING APPLICATION RESTART")

        restarted_manager = DocumentManager(
            vector_db_dir=vector_db_dir,
            embedding_engine=embedding_engine
        )

        loaded_documents = (
            restarted_manager.load_index()
        )

        assert len(loaded_documents) == 2

        print("Document registry restored successfully.")

        # 8. Test retrieval from the restored index.
        question = (
            "Which programming languages and backend "
            "frameworks are mentioned in the resume?"
        )

        print("\nTESTING SEMANTIC RETRIEVAL")

        results = restarted_manager.retrieve(
            question,
            top_k=3
        )

        assert results

        for result in results:
            print(
                f"\nSource: {result['source']}"
            )
            print(
                f"Page: {result['page_number']}"
            )
            print(
                f"Similarity: "
                f"{result['similarity_score']:.4f}"
            )

        # 9. Test the complete RAG integration.
        print("\nTESTING QUESTION ANSWERING")

        answer_result = restarted_manager.ask(
            question,
            top_k=3
        )

        print("\nDOCUMIND ANSWER")
        print(answer_result["answer"])

        print("\nANSWER SOURCES")

        for source in answer_result["sources"]:
            print(
                source["source"],
                "| Page:",
                source["page_number"]
            )

        assert answer_result["answer"]
        assert answer_result["sources"]

        print(
            "\nAll document manager tests passed!"
        )


if __name__ == "__main__":
    main()
