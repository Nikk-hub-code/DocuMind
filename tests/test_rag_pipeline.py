from config.settings import UPLOAD_DIR

from core.pdf_processor import PDFProcessor
from core.text_splitter import DocumentChunker
from core.embedding_engine import EmbeddingEngine
from core.vector_store import VectorStore
from core.rag_pipeline import RAGPipeline


def main():

    pdf_path = UPLOAD_DIR / "sample.pdf"

    # 1. Extract PDF text
    processor = PDFProcessor(str(pdf_path))
    pages = processor.extract_pages()

    print("\nPDF extraction completed.")

    # 2. Split text into chunks
    chunker = DocumentChunker(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = chunker.split_pages(pages)

    print("Total chunks:", len(chunks))

    # 3. Generate embeddings
    embedding_engine = EmbeddingEngine()

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = embedding_engine.generate_embeddings(
        texts
    )

    # 4. Create FAISS vector store
    vector_store = VectorStore(
        embedding_dimension=(
            embedding_engine.embedding_dimension
        )
    )

    vector_store.add_documents(
        chunks,
        embeddings
    )

    # 5. Initialize RAG pipeline
    rag = RAGPipeline(
        vector_store=vector_store,
        embedding_engine=embedding_engine
    )

    # 6. Ask a question
    question = (
        "Which programming languages and backend "
        "frameworks are mentioned in the resume?"
    )

    print("\nUser Question:")
    print(question)

    result = rag.ask(
        question,
        top_k=3
    )

    # 7. Display answer
    print("\n" + "=" * 50)
    print("DOCUMIND ANSWER")
    print("=" * 50)

    print(result["answer"])

    # 8. Display source references
    print("\nSOURCE REFERENCES")

    for source in result["sources"]:
        print(
            f"File: {source['source']} | "
            f"Page: {source['page_number']}"
        )

    # 9. Display retrieved chunks
    print("\nRETRIEVED CHUNKS:")

    for doc in result["retrieved_chunks"]:
        print(
            f"Chunk: {doc['chunk_id']} | "
            f"Similarity: "
            f"{doc['similarity_score']:.4f}"
        )

    assert result["answer"]
    assert result["sources"]
    assert result["retrieved_chunks"]

    print("\nRAG pipeline test passed!")


if __name__ == "__main__":
    main()
