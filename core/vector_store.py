import json
from pathlib import Path

import faiss
import numpy as np


class VectorStore:
    """
    Store document embeddings using FAISS
    and retrieve relevant document chunks.
    """

    def __init__(self, embedding_dimension):

        if embedding_dimension <= 0:
            raise ValueError(
                "Embedding dimension must be positive."
            )

        self.embedding_dimension = embedding_dimension

        # Inner product on normalized vectors = cosine similarity
        self.index = faiss.IndexFlatIP(embedding_dimension)

        # Keep document information in the same order as FAISS vectors
        self.documents = []

    def add_documents(self, documents, embeddings):
        """
        Add document chunks and their embeddings to FAISS.
        """

        if not documents:
            raise ValueError("No documents provided.")

        if len(documents) != len(embeddings):
            raise ValueError(
                "Number of documents and embeddings must match."
            )

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        if embeddings.ndim != 2:
            raise ValueError(
                "Embeddings must be a two-dimensional array."
            )

        if embeddings.shape[1] != self.embedding_dimension:
            raise ValueError(
                "Embedding dimension does not match FAISS index."
            )

        if not np.isfinite(embeddings).all():
            raise ValueError(
                "Embeddings contain invalid numerical values."
            )

        if any(not isinstance(doc, dict) for doc in documents):
            raise ValueError(
                "Every document must be a dictionary."
            )

        # Work on a copy so the caller's embeddings remain unchanged
        embeddings = np.ascontiguousarray(embeddings.copy())

        # Normalize vectors for cosine similarity
        faiss.normalize_L2(embeddings)

        # Add vectors to the FAISS index
        self.index.add(embeddings)

        # Preserve corresponding document metadata
        self.documents.extend(documents)

        print(f"Successfully added {len(documents)} documents.")

    def search(self, query_embedding, top_k=3):
        """
        Find the most similar document chunks for a query.
        """

        if self.index.ntotal == 0:
            raise ValueError("Vector store is empty.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        if query_embedding.shape != (
            1,
            self.embedding_dimension
        ):
            raise ValueError(
                "Query embedding has an incorrect shape."
            )

        if not np.isfinite(query_embedding).all():
            raise ValueError(
                "Query embedding contains invalid values."
            )

        query_embedding = np.ascontiguousarray(
            query_embedding.copy()
        )

        faiss.normalize_L2(query_embedding)

        # Search for the top matching vectors
        scores, indices = self.index.search(
            query_embedding,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index == -1:
                continue

            document = self.documents[int(index)].copy()

            document["similarity_score"] = float(score)

            results.append(document)

        return results

    def save(self, directory="vector_db"):
        """
        Save the FAISS index and document metadata.
        """

        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)

        index_path = directory / "faiss.index"
        metadata_path = directory / "metadata.json"

        faiss.write_index(
            self.index,
            str(index_path)
        )

        metadata = {
            "embedding_dimension": self.embedding_dimension,
            "documents": self.documents
        }

        with open(metadata_path, "w", encoding="utf-8") as file:
            json.dump(
                metadata,
                file,
                ensure_ascii=False,
                indent=4
            )

        print("Vector store saved successfully!")

    @classmethod
    def load(cls, directory="vector_db"):
        """
        Load a previously saved FAISS index and metadata.
        """

        directory = Path(directory)

        index_path = directory / "faiss.index"
        metadata_path = directory / "metadata.json"

        if not index_path.exists():
            raise FileNotFoundError(
                f"FAISS index not found: {index_path}"
            )

        if not metadata_path.exists():
            raise FileNotFoundError(
                f"Metadata file not found: {metadata_path}"
            )

        with open(metadata_path, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        store = cls(
            embedding_dimension=metadata["embedding_dimension"]
        )

        store.index = faiss.read_index(str(index_path))
        store.documents = metadata["documents"]

        if store.index.d != store.embedding_dimension:
            raise ValueError(
                "Saved FAISS index has an incorrect dimension."
            )

        if store.index.ntotal != len(store.documents):
            raise ValueError(
                "FAISS index and metadata document counts do not match."
            )

        print("Vector store loaded successfully!")

        return store
