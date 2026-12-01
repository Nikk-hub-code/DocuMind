import numpy as np
import tempfile

from core.pdf_processor import PDFProcessor
from core.text_splitter import DocumentChunker
from core.embedding_engine import EmbeddingEngine
from core.vector_store import VectorStore


def test_vector_store():

    # Step 1: Extract PDF text
    processor = PDFProcessor("data/uploads/sample.pdf")
    pages = processor.extract_pages()

    # Step 2: Generate chunks
    chunker = DocumentChunker(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = chunker.split_pages(pages)

    # Step 3: Generate embeddings
    embedding_engine = EmbeddingEngine()

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = embedding_engine.generate_embeddings(texts)

    # Step 4: Initialize vector store
    vector_store = VectorStore(
        embedding_dimension=embedding_engine.embedding_dimension
    )

    # Step 5: Add document chunks
    vector_store.add_documents(
        documents=chunks,
        embeddings=embeddings
    )

    print("\nVector Store Creation Successful!")

    print("Total vectors:", vector_store.index.ntotal)
    print("Embedding dimension:", vector_store.index.d)

    assert vector_store.index.ntotal == len(chunks)

    # Step 6: Generate query embedding
    query = "Which AI and machine learning projects have I developed?"

    query_embedding = (
        embedding_engine.generate_query_embedding(query)
    )

    # Step 7: Search relevant chunks
    results = vector_store.search(
        query_embedding=query_embedding,
        top_k=3
    )

    print("\nSemantic Search Results:")

    for rank, result in enumerate(results, start=1):

        print(f"\nResult {rank}")
        print("Chunk ID:", result["chunk_id"])
        print("Page:", result["page_number"])
        print("Source:", result["source"])
        print(
            "Similarity Score:",
            round(result["similarity_score"], 4)
        )
        print("Text:")
        print(result["text"][:500])

    assert len(results) == 3

    assert all(
        0.0 <= result["similarity_score"] <= 1.0
        for result in results
    )

    print("\nSemantic search validation passed!")

    # Step 8: Test saving and loading
    with tempfile.TemporaryDirectory() as temp_dir:

        vector_store.save(temp_dir)

        loaded_store = VectorStore.load(temp_dir)

        assert loaded_store.index.ntotal == len(chunks)

        assert loaded_store.documents == chunks

        loaded_results = loaded_store.search(
            query_embedding=query_embedding,
            top_k=3
        )

        assert len(loaded_results) == 3

        assert [
            result["chunk_id"] for result in loaded_results
        ] == [
            result["chunk_id"] for result in results
        ]

    print("\nSave and load validation passed!")


if __name__ == "__main__":
    test_vector_store()
