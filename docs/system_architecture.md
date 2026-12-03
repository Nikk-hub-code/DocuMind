```mermaid

flowchart TB
    U["User"] --> UI["Streamlit Application"]

    UI --> DM["Document Manager"]

    subgraph ING["Document Ingestion Pipeline"]
        PDF["PDF Processor<br/>PyMuPDF"]
        CH["Text Chunker<br/>LangChain"]
        EMB["Embedding Engine<br/>Sentence Transformers"]
        VS["FAISS Vector Store"]
        META["Document Metadata"]
        
        PDF --> CH
        CH --> EMB
        EMB --> VS
        VS --> META
    end

    DM --> ING

    subgraph QA["Question Answering Pipeline"]
        Q["User Question"]
        QE["Query Embedding"]
        RET["Semantic Retrieval<br/>FAISS"]
        FIL["Similarity Threshold Filter"]
        PROMPT["Context + Question Prompt"]
        GEM["Gemini API"]
        ANS["Generated Answer"]
        
        Q --> QE
        QE --> RET
        RET --> FIL
        FIL --> PROMPT
        PROMPT --> GEM
        GEM --> ANS
    end

    DM --> QA
    VS -. "Stored Vectors" .-> RET
    META -. "Source and Page Metadata" .-> ANS

    ANS --> UI
    UI --> U

    FU["File Utilities<br/>SHA-256 Duplicate Detection"] -. "Upload Validation" .-> UI
    STORE[("Local Storage<br/>PDF Uploads + FAISS Index + Metadata JSON")]
    VS --> STORE
    META --> STORE
```