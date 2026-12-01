import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingEngine:
    """
    Generate semantic embeddings for document chunks
    and user queries using Sentence Transformers.
    """

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        print(f"Loading embedding model: {model_name}")

        self.model = SentenceTransformer(model_name)

        self.embedding_dimension = (
            self.model.get_embedding_dimension()
        )

        print("Embedding model loaded successfully!")
        print(
            "Embedding dimensions:",
            self.embedding_dimension
        )

    def generate_embeddings(self, texts):
        """
        Generate normalized embeddings for multiple texts.
        """

        if not texts:
            raise ValueError("No texts provided for embedding.")

        if not all(
            isinstance(text, str) and text.strip()
            for text in texts
        ):
            raise ValueError(
                "All inputs must be non-empty strings."
            )

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return np.asarray(embeddings, dtype=np.float32)

    def generate_query_embedding(self, query):
        """
        Generate an embedding for a single user query.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return np.asarray(
            embedding,
            dtype=np.float32
        )
