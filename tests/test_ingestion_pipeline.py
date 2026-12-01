
import tempfile
from pathlib import Path

from config.settings import UPLOAD_DIR
from core.embedding_engine import EmbeddingEngine
from core.ingestion_pipeline import DocumentIngestionPipeline
from core.vector_store import VectorStore


def main():

    # 1. Verify the sample PDF exists.
    sample_pdf = UPLOAD_DIR / "sample.pdf"

    if not sample_pdf.exists():
        raise FileNotFoundError(
            f"Sample PDF not found: {sample_pdf}"
        )

    # 2. Load the embedding model once.
    embedding_engine = EmbeddingEngine()

    # 3. Create the ingestion pipeline.
    ingestion = DocumentIngestionPipeline(
        embedding_engine=embedding_engine
    )

    # 4. Use a temporary output directory for testing.
    # This avoids overwriting your actual vector_db.
    with tempfile.TemporaryDirectory() as temp_dir:

        print("\nStarting document ingestion...")

        result = ingestion.ingest_directory(
            source_directory=UPLOAD_DIR,
            output_directory=temp_dir
        )

        summary = result["summary"]

        print("\nINGESTION SUMMARY")
        print("-" * 40)

        for key, value in summary.items():
            print(f"{key}: {value}")

        # 5. Verify the saved files.
        index_path = Path(temp_dir) / "faiss.index"
        metadata_path = Path(temp_dir) / "metadata.json"

        assert index_path.exists()
        assert metadata_path.exists()

        print("\nIndex and metadata files saved.")

        # 6. Reload the saved FAISS vector store.
        loaded_store = VectorStore.load(temp_dir)

        assert loaded_store.index.ntotal == (
            summary["chunk_count"]
        )

        assert len(loaded_store.documents) == (
            summary["chunk_count"]
        )

        print("Saved vector store reloaded successfully.")

        # 7. Perform semantic search on the reloaded index.
        query = (
            "Which programming languages and backend "
            "frameworks are mentioned?"
        )

        query_embedding = (
            embedding_engine.generate_query_embedding(query)
        )

        results = loaded_store.search(
            query_embedding,
            top_k=3
        )

        print("\nSEARCH RESULTS")
        print("-" * 40)

        for result in results:
            print(
                f"\nChunk ID: {result['chunk_id']}"
            )
            print(
                f"Source: {result['source']}"
            )
            print(
                f"Page: {result['page_number']}"
            )
            print(
                f"Similarity: "
                f"{result['similarity_score']:.4f}"
            )
            print(
                f"Text: {result['text'][:250]}"
            )

        assert results
        assert all(
            "source" in result
            and "page_number" in result
            for result in results
        )

        print("\nAll ingestion and persistence checks passed!")


if __name__ == "__main__":
    main()
