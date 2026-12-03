# DocuMind — Installation and Configuration Guide

This guide explains how to install, configure, and run DocuMind locally.

## 1. Prerequisites

Before installing DocuMind, ensure that you have:

- Python 3.10 or later
- pip (Python package manager)
- Git
- A Google Gemini API key
- An internet connection for downloading dependencies and accessing the Gemini API

## 2. Clone the Repository

Clone the project:

```bash
git clone https://github.com/Nikk-hub-code/DocuMind
```

Navigate to the project directory:

```bash
cd DocuMind
```


## 3. Create a Virtual Environment

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

For macOS or Linux:

```bash
source venv/bin/activate
```

## 4. Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install project dependencies:

```bash
pip install -r requirements.txt
```

The main dependencies include:

| Package | Purpose |
|---|---|
| Streamlit | Web application interface |
| PyMuPDF | PDF text extraction |
| LangChain Text Splitters | Document chunking |
| Sentence Transformers | Text embeddings |
| FAISS CPU | Vector indexing and similarity search |
| Google GenAI SDK | Gemini API integration |
| python-dotenv | Environment variable management |
| pytest | Automated testing |

## 5. Configure Gemini API

DocuMind uses Google's Gemini API for answer generation.

### Step 1: Obtain an API key

Generate an API key through Google AI Studio:

https://aistudio.google.com/apikey

### Step 2: Create the environment file

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
APP_NAME=DocuMind
```

Replace the placeholder with your own API key.

**Important:** Never commit `.env` or expose your API key publicly.

## 6. Run the Application

After installing dependencies and configuring the API key, launch DocuMind:

```bash
streamlit run app.py
```

Streamlit will provide a local URL in the terminal. Open that URL in your browser.

## 7. Using DocuMind

### Document ingestion

1. Open the application.
2. Upload one or more PDF documents.
3. Allow DocuMind to process the documents.
4. The application extracts text, creates chunks, generates embeddings, and stores them in the FAISS index.

### Ask questions

1. Enter a question related to the uploaded documents.
2. DocuMind converts the question into an embedding.
3. FAISS retrieves relevant document chunks.
4. The similarity threshold filters less relevant results.
5. Gemini generates an answer using the retrieved context.
6. The application displays the answer and source references.

### Manage documents

Use the document management section to view indexed documents and delete documents when required.

## 8. Run Automated Tests

Execute the test suite:

```bash
python -m pytest -v
```

This runs the automated tests for document processing, embeddings, vector search, RAG, ingestion, and document management.

## 9. Storage and Generated Files

DocuMind maintains local application data.

| Location | Purpose |
|---|---|
| `data/uploads/` | Uploaded PDF documents |
| `vector_db/` | Persistent FAISS index and metadata |
| `.env` | Local API configuration |

These directories may be created automatically when the application initializes.

## 10. Troubleshooting

### Gemini API key error

- Confirm that `.env` exists in the project root.
- Check that `GEMINI_API_KEY` is set correctly.
- Restart the application after changing environment variables.

### Dependency installation errors

- Confirm that your virtual environment is activated.
- Upgrade pip.
- Install dependencies again using `pip install -r requirements.txt`.

### No relevant information found

- Ensure that the PDF contains extractable text.
- Confirm that the document was successfully indexed.
- Ask a question related to the document's actual content.
- Check whether the similarity threshold is filtering out the retrieved results.

### FAISS index loading issues

- Confirm that the `vector_db/` directory contains the saved index and metadata.
- Avoid manually modifying generated index files.
- Re-ingest the documents if the saved index is missing or corrupted.

## 11. Security Notes

- Keep API credentials in environment variables.
- Never upload `.env` to GitHub.
- Do not commit private documents or generated user data.
- Review uploaded documents before sharing the project publicly.

## 12. Next Steps

After successfully running DocuMind, explore the system architecture, RAG workflow, and component documentation to understand the internal implementation.