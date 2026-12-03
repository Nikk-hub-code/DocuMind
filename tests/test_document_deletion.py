import shutil

import pytest

from core.document_manager import DocumentManager
from core.embedding_engine import EmbeddingEngine


def test_delete_document_and_rebuild(tmp_path):

    upload_dir = tmp_path / "uploads"
    vector_dir = tmp_path / "vector_db"

    upload_dir.mkdir()

    sample_pdf = (
        "data/uploads/sample.pdf"
    )

    shutil.copy(
        sample_pdf,
        upload_dir / "resume_one.pdf"
    )

    shutil.copy(
        sample_pdf,
        upload_dir / "resume_two.pdf"
    )

    embedding_engine = EmbeddingEngine()

    manager = DocumentManager(
        vector_db_dir=vector_dir,
        embedding_engine=embedding_engine
    )

    manager.ingest_directory(upload_dir)

    result = manager.delete_document(
        "resume_one.pdf",
        upload_dir
    )

    assert result["deleted"] == "resume_one.pdf"
    assert result["remaining_documents"] == 1
    assert result["index_rebuilt"] is True

    assert not (upload_dir / "resume_one.pdf").exists()

    documents = manager.list_indexed_documents()

    assert len(documents) == 1
    assert documents[0]["filename"] == "resume_two.pdf"

    print("Document deletion and index rebuilding passed!")


def test_delete_last_document(tmp_path):

    upload_dir = tmp_path / "uploads"
    vector_dir = tmp_path / "vector_db"

    upload_dir.mkdir()

    shutil.copy(
        "data/uploads/sample.pdf",
        upload_dir / "resume.pdf"
    )

    embedding_engine = EmbeddingEngine()

    manager = DocumentManager(
        vector_db_dir=vector_dir,
        embedding_engine=embedding_engine
    )

    manager.ingest_directory(upload_dir)

    result = manager.delete_document(
        "resume.pdf",
        upload_dir
    )

    assert result["remaining_documents"] == 0
    assert result["index_rebuilt"] is False

    assert manager.vector_store is None
    assert manager.rag_pipeline is None

    assert not (vector_dir / "faiss.index").exists()
    assert not (vector_dir / "metadata.json").exists()

    print("Last document deletion test passed!")


def test_delete_nonexistent_document(tmp_path):

    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()

    manager = DocumentManager(
        vector_db_dir=tmp_path / "vector_db"
    )

    with pytest.raises(FileNotFoundError):

        manager.delete_document(
            "missing.pdf",
            upload_dir
        )

    print("Missing document validation passed!")


if __name__ == "__main__":

    print("Run these tests using pytest.")