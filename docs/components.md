# DocuMind — Component Documentation

This document describes the internal components of DocuMind, their responsibilities, and how they interact to implement document ingestion, semantic retrieval, and Retrieval-Augmented Generation (RAG).

## 1. Application Layer

### `app.py`

**Purpose:** Provides the Streamlit user interface.

Responsibilities:
- Accept PDF uploads.
- Trigger document ingestion.
- Display indexed documents.
- Support document deletion.
- Accept natural-language questions.
- Display generated answers and source references.

Main dependencies:
- Streamlit
- DocumentManager
- Application settings
- File utilities

### `core/document_manager.py`

**Purpose:** Coordinates document ingestion, persistence, retrieval, and deletion.

Responsibilities:
- Initialize and manage the embedding engine.
- Ingest PDF directories.
- Load previously saved vector indexes.
- Maintain an indexed-document registry.
- Execute semantic retrieval.
- Execute RAG question answering.
- Delete documents and rebuild the index.

Main methods:

| Method | Responsibility |
|---|---|
| `_get_embedding_engine()` | Initializes the embedding engine when needed |
| `ingest_directory()` | Processes documents and creates a vector index |
| `load_index()` | Restores a saved vector index |
| `list_indexed_documents()` | Returns indexed document information |
| `delete_document()` | Deletes a PDF and rebuilds the index |
| `retrieve()` | Retrieves relevant document chunks |
| `ask()` | Generates answers using the RAG pipeline |

## 2. Document Processing Layer

### `core/pdf_processor.py`

**Purpose:** Extracts text from PDF documents.

Technology: PyMuPDF

Responsibilities:
- Validate PDF paths and file extensions.
- Detect unsupported encrypted or empty PDFs.
- Extract text page by page.
- Preserve page numbers and source filenames.
- Handle PDFs without extractable text.

Output:

A list of page records containing:
- `page_number`
- `text`
- `source`

### `core/text_splitter.py`

**Purpose:** Divides extracted document text into smaller chunks.

Technology: LangChain RecursiveCharacterTextSplitter

Configuration:
- Chunk size: 800 characters
- Chunk overlap: 150 characters

Responsibilities:
- Split extracted page text.
- Preserve source filenames.
- Preserve page numbers.
- Assign chunk identifiers.

Output:

A list of document chunks containing:
- `chunk_id`
- `text`
- `page_number`
- `source`

### `core/ingestion_pipeline.py`

**Purpose:** Coordinates the complete document ingestion process.

Responsibilities:
1. Identify PDF files in the upload directory.
2. Extract text using PDFProcessor.
3. Generate chunks using DocumentChunker.
4. Generate embeddings using EmbeddingEngine.
5. Store vectors and metadata using VectorStore.
6. Persist the index and metadata.

Output:
- PDF count
- Page count
- Chunk count
- Embedding dimension
- Index and metadata paths

## 3. Embedding and Vector Search Layer

### `core/embedding_engine.py`

**Purpose:** Converts text into numerical vector representations.

Technology: Sentence Transformers

Model: `sentence-transformers/all-MiniLM-L6-v2`

Responsibilities:
- Load the pretrained embedding model.
- Generate document embeddings.
- Generate query embeddings.
- Normalize embeddings.
- Return NumPy float32 arrays.

Embedding dimension: 384

### `core/vector_store.py`

**Purpose:** Provides vector storage and semantic similarity search.

Technology: FAISS

Index type: `IndexFlatIP`

Responsibilities:
- Initialize the vector index.
- Add document embeddings.
- Store document metadata.
- Search for similar vectors.
- Return similarity scores.
- Save and load persistent indexes.

The embedding vectors are normalized before inner-product search. Consequently, inner product corresponds to cosine similarity for these vectors.

Persistent files:
- `faiss.index`
- `metadata.json`

## 4. Retrieval-Augmented Generation Layer

### `core/rag_pipeline.py`

**Purpose:** Connects semantic retrieval with Gemini answer generation.

Technology: Google Gemini API

Responsibilities:

1. Convert the user's question into an embedding.
2. Retrieve matching document chunks from FAISS.
3. Filter results using a configurable similarity threshold.
4. Construct a prompt containing retrieved document context.
5. Send the prompt to Gemini.
6. Return the generated answer and source references.

Main methods:

| Method | Responsibility |
|---|---|
| `retrieve()` | Retrieves and filters relevant chunks |
| `build_prompt()` | Constructs a context-aware prompt |
| `generate_answer()` | Calls the Gemini API |
| `ask()` | Coordinates the complete question-answering process |

## 5. Utility Layer

### `utils/file_utils.py`

**Purpose:** Provides file hashing and duplicate detection.

Algorithm: SHA-256

Responsibilities:
- Calculate file-content hashes.
- Compare uploaded content with existing files.
- Identify duplicate PDF uploads.
- Return the matching existing filename.

This avoids processing identical PDF content multiple times when the original file is already present in the upload directory.

## 6. Configuration Layer

### `config/settings.py`

**Purpose:** Centralizes application configuration.

Responsibilities:
- Load environment variables using python-dotenv.
- Configure the Gemini API key and model.
- Define application directories.
- Initialize required storage directories.
- Validate required configuration.

Environment variables:
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `APP_NAME`

## 7. Testing Layer

The `tests/` directory contains automated tests for individual components and workflows.

| Test module | What it validates |
|---|---|
| `test_pdf_processor.py` | PDF extraction and validation |
| `test_text_splitter.py` | Text chunking |
| `test_embedding_engine.py` | Embedding generation |
| `test_vector_store.py` | FAISS storage and retrieval |
| `test_rag_pipeline.py` | RAG retrieval and answer generation |
| `test_ingestion_pipeline.py` | Document ingestion and persistence |
| `test_document_manager.py` | Multi-document management |
| `test_document_deletion.py` | Document deletion and index rebuilding |
| `test_file_utils.py` | File hashing and duplicate detection |
| `test_similarity_threshold.py` | Similarity filtering |
| `test_gemini_connection.py` | Gemini API connectivity |

Run the tests using:

```bash
python -m pytest -v
```

## 8. Component Interaction Summary

The major application components interact as follows:

**Document ingestion:**

`app.py` → `DocumentManager` → `DocumentIngestionPipeline` → `PDFProcessor` → `DocumentChunker` → `EmbeddingEngine` → `VectorStore`

**Question answering:**

`app.py` → `DocumentManager` → `RAGPipeline` → `EmbeddingEngine` → `VectorStore` → `Gemini API` → Answer and sources

**Document deletion:**

`app.py` → `DocumentManager` → Delete PDF → Rebuild index using remaining documents

## 9. Design Principles

DocuMind follows several practical software engineering principles:

- Separation of concerns: Each module handles a specific responsibility.
- Modularity: Components can be tested independently.
- Reusability: Processing and retrieval components can be reused.
- Persistence: Vector indexes and metadata survive application restarts.
- Configuration management: API credentials are stored outside source code.
- Testability: Core functionality is covered by automated tests.