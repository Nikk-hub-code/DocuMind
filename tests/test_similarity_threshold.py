import pytest

from core.rag_pipeline import RAGPipeline


class MockEmbeddingEngine:

    def generate_query_embedding(self, question):
        return [[0.1, 0.2, 0.3]]


class MockVectorStore:

    def search(self, query_embedding, top_k=3):

        return [
            {
                "chunk_id": 1,
                "text": "Python and Django are mentioned.",
                "similarity_score": 0.39
            },
            {
                "chunk_id": 2,
                "text": "FastAPI is mentioned.",
                "similarity_score": 0.25
            },
            {
                "chunk_id": 3,
                "text": "Unrelated information.",
                "similarity_score": 0.097
            }
        ]


def test_similarity_filtering():

    pipeline = RAGPipeline.__new__(RAGPipeline)

    pipeline.vector_store = MockVectorStore()
    pipeline.embedding_engine = MockEmbeddingEngine()
    pipeline.min_similarity_score = 0.20

    results = pipeline.retrieve(
        "Which programming languages are mentioned?"
    )

    assert len(results) == 2

    assert all(
        result["similarity_score"] >= 0.20
        for result in results
    )

    print("Similarity filtering test passed!")


def test_irrelevant_question_filtering():

    pipeline = RAGPipeline.__new__(RAGPipeline)

    pipeline.vector_store = MockVectorStore()
    pipeline.embedding_engine = MockEmbeddingEngine()
    pipeline.min_similarity_score = 0.50

    results = pipeline.retrieve(
        "What is my father's name?"
    )

    assert len(results) == 0

    print("Irrelevant question filtering test passed!")


def test_invalid_threshold():

    with pytest.raises(ValueError):

        RAGPipeline(
            vector_store=MockVectorStore(),
            embedding_engine=MockEmbeddingEngine(),
            min_similarity_score=1.5
        )


if __name__ == "__main__":
    print("Run tests using pytest.")