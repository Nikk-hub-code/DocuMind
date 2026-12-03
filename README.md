# DocuMind — AI-Powered Document Intelligence System

DocuMind is a Retrieval-Augmented Generation (RAG) based document intelligence application that allows users to upload PDF documents, perform semantic searches, and ask natural-language questions about their documents.

It combines document processing, text chunking, semantic embeddings, vector search, and Large Language Model (LLM) generation to provide context-aware answers with source references.

## Key Features

- **PDF Processing:** Extract text and page information from PDF documents using PyMuPDF.
- **Text Chunking:** Divide extracted text into smaller overlapping chunks for efficient retrieval.
- **Semantic Embeddings:** Convert text into numerical vector representations using Sentence Transformers.
- **Vector Search:** Store and retrieve document embeddings using FAISS.
- **RAG-Based Question Answering:** Retrieve relevant document content and provide it to Gemini for answer generation.
- **Multi-Document Support:** Upload and search across multiple PDF documents.
- **Duplicate Detection:** Identify duplicate PDF content using SHA-256 hashing.
- **Document Management:** Delete documents and rebuild the vector index.
- **Similarity Filtering:** Filter retrieved chunks using a configurable similarity threshold.
- **Persistent Storage:** Save and reload the FAISS index and document metadata.
- **Source References:** Display source document names and page numbers with generated answers.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| PDF Processing | PyMuPDF |
| Text Chunking | LangChain Text Splitters |
| Embedding Model | Sentence Transformers |
| Embedding Model Name | all-MiniLM-L6-v2 |
| Vector Database | FAISS |
| Generative AI | Google Gemini API |
| Numerical Processing | NumPy |
| Configuration Management | python-dotenv |
| Testing | Pytest |

## System Architecture

DocuMind consists of two primary workflows:

1. Document ingestion: Processing PDFs and storing their embeddings.
2. Question answering: Retrieving relevant document chunks and generating answers using Gemini.

## RAG Workflow

**Document Ingestion**

1. User uploads PDF documents.
2. PyMuPDF extracts text from PDF pages.
3. Extracted text is divided into overlapping chunks.
4. Sentence Transformers generates embeddings.
5. FAISS stores the embeddings for semantic retrieval.
6. Document metadata and vector index are persisted locally.

**Question Answering**

1. User submits a natural-language question.
2. The question is converted into an embedding.
3. FAISS retrieves the most similar document chunks.
4. A similarity threshold filters low-scoring results.
5. Relevant chunks are added to the Gemini prompt.
6. Gemini generates a context-grounded answer.
7. The application displays the answer with source document and page references.

## Project Structure

```text
DocuMind/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── config/
│   └── settings.py
│
├── core/
│   ├── pdf_processor.py
│   ├── text_splitter.py
│   ├── embedding_engine.py
│   ├── vector_store.py
│   ├── rag_pipeline.py
│   ├── ingestion_pipeline.py
│   └── document_manager.py
│
├── utils/
│   └── file_utils.py
│
├── data/
│   └── uploads/
│
├── vector_db/
│
├── docs/
│   ├── system_architecture.md
│   ├── rag_workflow.md
│   ├── components.md
│   ├── installation.md
│   ├── system_architecture.png
│   └── rag_workflow.png
│
└── tests/
    ├── test_pdf_processor.py
    ├── test_gemini_connection.py
    ├── test_text_splitter.py
    ├── test_embedding_engine.py
    ├── test_vector_store.py
    ├── test_rag_pipeline.py
    ├── test_ingestion_pipeline.py
    ├── test_document_manager.py
    ├── test_file_utils.py
    ├── test_document_deletion.py
    └── test_similarity_threshold.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Nikk-hub-code/DocuMind
cd DocuMind
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
APP_NAME=DocuMind
```

Never commit your actual API key.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

## Storage

DocuMind currently uses local persistent storage:

- `data/uploads/` stores uploaded PDF files.
- `vector_db/faiss.index` stores the FAISS vector index.
- `vector_db/metadata.json` stores document metadata.

The embedding model is loaded locally through Sentence Transformers. Gemini is accessed through its API for answer generation.

## Current Limitations

- Scanned PDFs without extractable text are not supported by the current PDF processor.
- OCR functionality is not currently implemented.
- The application currently rebuilds the vector index when documents are deleted or new documents are ingested.
- Answer quality depends on document quality, retrieval relevance, similarity threshold, and LLM generation.
- Gemini API access requires an internet connection and a valid API key.

## Future Improvements

Potential enhancements include:

- OCR support for scanned documents.
- Improved retrieval and reranking.
- Better confidence and relevance evaluation.
- Streaming AI responses.
- Advanced document analytics.
- More comprehensive automated integration testing.

## Project Goal

The goal of DocuMind is to demonstrate practical implementation of Generative AI, Retrieval-Augmented Generation, semantic search, vector databases, document processing, and LLM

## System Architecture

![DocuMind System Architecture](docs/system_architecture.png)

See [System Architecture Documentation](docs/system_architecture.md).

## RAG Workflow

DocuMind implements Retrieval-Augmented Generation through two stages:

1. **Document Ingestion:** PDF extraction, text chunking, embedding generation, and vector storage.
2. **Question Answering:** Query embedding, semantic retrieval, similarity filtering, contextual prompt construction, and Gemini response generation.

![RAG Workflow](docs/rag_workflow.png)

See [RAG Workflow Documentation](docs/rag_workflow.md).

## Component Documentation

For a detailed explanation of the internal modules, their responsibilities, and their interactions, see [Component Documentation](docs/components.md).

## Installation Guide

For detailed setup instructions, environment configuration, and troubleshooting, see the [Installation Guide](docs/installation.md).