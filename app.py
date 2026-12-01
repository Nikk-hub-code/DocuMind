import streamlit as st
from pathlib import Path

from config.settings import (
    APP_NAME,
    UPLOAD_DIR,
    VECTOR_DB_DIR
)

from core.document_manager import DocumentManager


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📚",
    layout="wide"
)

st.title("📚 DocuMind")
st.caption("AI-powered Document Intelligence System")

st.divider()


# --------------------------------------------------
# DOCUMENT MANAGER INITIALIZATION
# --------------------------------------------------

if "document_manager" not in st.session_state:

    st.session_state.document_manager = DocumentManager()

manager = st.session_state.document_manager


# --------------------------------------------------
# LOAD EXISTING KNOWLEDGE BASE
# --------------------------------------------------

if "index_loaded" not in st.session_state:

    st.session_state.index_loaded = False

    index_path = VECTOR_DB_DIR / "faiss.index"
    metadata_path = VECTOR_DB_DIR / "metadata.json"

    if index_path.exists() and metadata_path.exists():

        try:
            with st.spinner("Loading existing knowledge base..."):

                manager.load_index()

            st.session_state.index_loaded = True

        except Exception as error:

            st.error(f"Unable to load knowledge base: {error}")


# --------------------------------------------------
# SIDEBAR: DOCUMENT UPLOAD
# --------------------------------------------------

with st.sidebar:

    st.header("📂 Document Management")

    uploaded_files = st.file_uploader(
        "Upload PDF documents",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("Process Documents", use_container_width=True):

        if not uploaded_files:

            st.warning("Please upload at least one PDF.")

        else:

            try:

                saved_count = 0

                for uploaded_file in uploaded_files:

                    safe_filename = Path(uploaded_file.name).name

                    file_path = UPLOAD_DIR / safe_filename

                    file_path.write_bytes(uploaded_file.getvalue())

                    saved_count += 1

                with st.spinner("Processing documents..."):

                    summary = manager.ingest_directory(UPLOAD_DIR)

                st.session_state.index_loaded = True

                st.success("Documents processed successfully!")

                st.write("**Ingestion Summary**")

                st.write(f"PDF files: {summary['pdf_count']}")
                st.write(f"Pages: {summary['page_count']}")
                st.write(f"Chunks: {summary['chunk_count']}")
                st.write(
                    f"Embedding dimension: "
                    f"{summary['embedding_dimension']}"
                )

            except Exception as error:

                st.error(f"Document processing failed: {error}")


# --------------------------------------------------
# MAIN AREA: DOCUMENT INFORMATION
# --------------------------------------------------

st.header("📑 Indexed Documents")

if st.session_state.index_loaded:

    documents = manager.list_indexed_documents()

    if documents:

        for document in documents:

            with st.expander(document["filename"]):

                st.write(
                    f"Pages: {document['page_count']}"
                )

                st.write(
                    f"Chunks: {document['chunk_count']}"
                )

                st.write(
                    f"Page numbers: {document['pages']}"
                )

    else:

        st.info("No documents are currently indexed.")

else:

    st.info(
        "No knowledge base loaded. Upload and process PDF documents "
        "from the sidebar."
    )


# --------------------------------------------------
# QUESTION ANSWERING
# --------------------------------------------------

st.divider()

st.header("💬 Ask Your Documents")

question = st.text_input(
    "Enter your question",
    placeholder="Example: Which programming languages are mentioned?"
)

if st.button("Get Answer", type="primary"):

    if not question.strip():

        st.warning("Please enter a question.")

    elif not st.session_state.index_loaded:

        st.warning("Please process or load documents first.")

    else:

        try:

            with st.spinner("Searching documents and generating answer..."):

                result = manager.ask(question)

            st.subheader("Answer")

            st.write(result["answer"])

            st.subheader("Sources")

            if result["sources"]:

                for source in result["sources"]:

                    st.write(
                        f"📄 {source['source']} "
                        f"| Page {source['page_number']}"
                    )

            else:

                st.info("No relevant sources were found.")

        except Exception as error:

            st.error(f"Unable to generate answer: {error}")