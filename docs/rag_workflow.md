```mermaid

flowchart TB

    subgraph ING["1. Document Ingestion Workflow"]

        A["Upload PDF Documents"]
        B["PDF Processor<br/>PyMuPDF"]
        C["Extract Text with Page Numbers"]
        D["Text Chunker<br/>Chunk Size: 800<br/>Overlap: 150"]
        E["Embedding Engine<br/>all-MiniLM-L6-v2"]
        F["Generate 384-Dimensional Vectors"]
        G[("FAISS Vector Index")]
        H[("Metadata JSON")]

        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        D --> H
    end

    subgraph QA["2. Question Answering Workflow"]

        I["User Enters Question"]
        J["Generate Query Embedding"]
        K["FAISS Semantic Search"]
        L["Retrieve Top-K Chunks"]
        M{"Similarity Score<br/>Above Threshold?"}
        N["Build Contextual Prompt"]
        O["Gemini API"]
        P["Generate Answer"]
        Q["Display Answer with Sources"]
        R["Fallback Response:<br/>No Relevant Information Found"]

        I --> J
        J --> K
        G --> K
        K --> L
        L --> M
        M -->|Yes| N
        M -->|No| R
        N --> O
        O --> P
        P --> Q
        R --> Q
    end

    H -. "Source and Page Metadata" .-> Q

```