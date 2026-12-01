
import numpy as np

from core.pdf_processor import PDFProcessor
from core.text_splitter import DocumentChunker
from core.embedding_engine import EmbeddingEngine


def test_embedding_generation():

    # Step 1: Extract PDF text
    processor = PDFProcessor("data/uploads/sample.pdf")
    pages = processor.extract_pages()

    # Step 2: Generate chunks
    chunker = DocumentChunker(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = chunker.split_pages(pages)

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    # Step 3: Initialize embedding engine
    embedding_engine = EmbeddingEngine()

    # Step 4: Generate document embeddings
    embeddings = embedding_engine.generate_embeddings(texts)

    print("\nEmbedding Generation Successful!")

    print("Total chunks:", len(chunks))
    print("Embedding shape:", embeddings.shape)
    print(
        "Embedding dimensions:",
        embedding_engine.embedding_dimension
    )

    print("\nFirst chunk embedding:")
    print(embeddings[0])

    # Step 5: Validate embeddings
    assert embeddings.shape == (
        len(chunks),
        384
    )

    assert embeddings.dtype == np.float32

    assert np.isfinite(embeddings).all()

    # Verify normalized vectors
    norms = np.linalg.norm(embeddings, axis=1)

    assert np.allclose(norms, 1.0, atol=1e-5)

    print("\nEmbedding validation passed!")

    # Step 6: Test query embedding
    query = "What programming languages are mentioned?"

    query_embedding = (
        embedding_engine.generate_query_embedding(query)
    )

    print("\nQuery embedding shape:", query_embedding.shape)

    assert query_embedding.shape == (1, 384)

    print("\nQuery embedding validation passed!")


if __name__ == "__main__":
    test_embedding_generation()
