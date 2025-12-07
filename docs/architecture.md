# Architecture

This document provides a comprehensive overview of Sentinal's architecture, components, and workflows.

## System Overview

Sentinal is designed as a modular, autonomous research agent with three main pipelines:

1. **Ingestion Pipeline** - Downloads, processes, and indexes research papers
2. **Blog Generation Pipeline** - Creates technical blog posts using RAG
3. **Chat Interface** - Provides interactive Q&A with grounded responses

## High-Level Architecture

```mermaid
graph TB
    subgraph External
        ArXiv[ArXiv API]
        User[User]
    end
    
    subgraph Sentinal System
        Scheduler[APScheduler]
        API[FastAPI Server]
        
        subgraph Ingestion
            Download[Paper Download]
            Extract[PDF Extraction]
            Chunk[Text Chunking]
            Embed[Embedding Generator]
        end
        
        subgraph Storage
            VectorDB[(ChromaDB<br/>Vector Store)]
            FileSystem[(Local Storage)]
        end
        
        subgraph Generation
            RAG[RAG System]
            Summarizer[Gemini Summarizer]
            QualityCheck[Quality Review]
        end
        
        subgraph Publishing
            Hugo[Hugo Generator]
            Git[Git Push]
        end
        
        subgraph Chat
            ChatAPI[Chat Endpoint]
            Retriever[Vector Retrieval]
            LLM[Gemini LLM]
        end
    end
    
    ArXiv -->|Fetch Papers| Download
    Download --> Extract
    Extract --> Chunk
    Chunk --> Embed
    Embed --> VectorDB
    
    Scheduler -->|Trigger| Download
    Scheduler -->|Trigger| RAG
    
    RAG --> Retriever
    Retriever --> VectorDB
    VectorDB --> Summarizer
    Summarizer --> QualityCheck
    QualityCheck --> Hugo
    Hugo --> FileSystem
    FileSystem --> Git
    
    User -->|Query| API
    API --> ChatAPI
    ChatAPI --> Retriever
    Retriever --> LLM
    LLM -->|Response| User
```

## Core Components

### 1. Vector Database (ChromaDB)

**Purpose**: Stores document embeddings for semantic search and retrieval.

**Key Features**:
- Persistent storage of paper embeddings
- Fast similarity search
- Metadata storage (paper ID, title, authors, etc.)
- Collection-based organization

**Location**: `src/core/database.py`

**Configuration**:
```python
CHROMA_DB_PATH = "data/chroma_db"
COLLECTION_NAME = "research_papers"
```

### 2. LLM Integration (Gemini)

**Purpose**: Powers summarization, blog generation, and chat responses.

**Models Used**:
- `gemini-1.5-flash` - Fast generation for summaries and chat
- `gemini-1.5-pro` (optional) - Higher quality for complex analysis

**Key Operations**:
- **Summarization**: Generates technical blog posts from papers
- **Chat**: Provides grounded answers using retrieved context
- **Quality Review**: Evaluates generated content

**Location**: `src/modules/writing.py`, `src/rag/generation.py`

### 3. Scheduler (APScheduler)

**Purpose**: Automates recurring tasks without manual intervention.

**Scheduled Tasks**:
- Daily ArXiv paper ingestion (configurable time)
- Weekly blog generation
- Database maintenance

**Location**: `src/scheduler/manager.py`

**Configuration**:
```python
# Run ingestion daily at 2 AM
scheduler.add_job(ingest_papers, 'cron', hour=2)

# Generate blog weekly on Sundays at 10 AM  
scheduler.add_job(generate_blog, 'cron', day_of_week='sun', hour=10)
```

### 4. FastAPI Server

**Purpose**: Provides REST API for chat and system management.

**Endpoints**:
- `GET /chat` - Web interface
- `POST /api/v1/chat` - Chat API
- `GET /api/v1/papers` - Paper search (optional)

**Location**: `main.py`, `src/api/routes.py`

**Server Configuration**:
```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Data Flow Diagrams

### Ingestion Pipeline

```mermaid
sequenceDiagram
    participant Scheduler
    participant ArXiv
    participant Downloader
    participant Extractor
    participant Chunker
    participant Embedder
    participant ChromaDB

    Scheduler->>Downloader: Trigger daily ingestion
    Downloader->>ArXiv: Query new papers (cs.AI)
    ArXiv-->>Downloader: Return PDF URLs
    Downloader->>Downloader: Download PDFs
    Downloader->>Extractor: Extract text from PDFs
    Extractor->>Chunker: Send full text
    Chunker->>Chunker: Split into chunks (512 tokens)
    Chunker->>Embedder: Send chunks
    Embedder->>Embedder: Generate embeddings
    Embedder->>ChromaDB: Store embeddings + metadata
    ChromaDB-->>Scheduler: Ingestion complete
```

### Blog Generation Workflow

```mermaid
stateDiagram-v2
    [*] --> FetchContext
    FetchContext --> GenerateDraft: Retrieved relevant chunks
    GenerateDraft --> QualityReview: Draft created
    QualityReview --> Revise: Quality < threshold
    QualityReview --> Publish: Quality ≥ threshold
    Revise --> GenerateDraft: Feedback provided
    Publish --> HugoGenerate: Approved
    HugoGenerate --> GitCommit: MD file created
    GitCommit --> [*]: Published
```

### Chat Pipeline

```mermaid
graph LR
    A[User Query] --> B[Retrieve Context]
    B --> C[ChromaDB Search]
    C --> D[Top-K Chunks]
    D --> E[Build Prompt]
    E --> F[Gemini LLM]
    F --> G[Grounded Response]
    G --> H[Return to User]
    
    D -.Citations.-> G
```

## Module Breakdown

### `src/core/`
- **`config.py`** - Configuration management, environment variables
- **`database.py`** - ChromaDB initialization and management
- **`models.py`** - Data models (Paper, BlogPost, etc.)

### `src/modules/`
- **`research.py`** - ArXiv API integration, paper downloading
- **`writing.py`** - Blog post generation using Gemini
- **`publishing.py`** - Hugo site generation and Git publishing
- **`workflow.py`** - LangGraph state machine orchestration

### `src/rag/`
- **`chunking.py`** - Text splitting strategies
- **`embeddings.py`** - Embedding generation
- **`retrieval.py`** - Vector similarity search
- **`generation.py`** - LLM-based response generation

### `src/scheduler/`
- **`manager.py`** - APScheduler configuration
- **`jobs.py`** - Scheduled job definitions

### `src/api/`
- **`routes.py`** - FastAPI endpoint definitions
- **`models.py`** - API request/response schemas

### `src/utils/`
- **`logger.py`** - Centralized logging
- **`pdf_extractor.py`** - PDF text extraction
- **`quality_check.py`** - Content quality validation

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Language** | Python 3.10+ | Core development |
| **Web Framework** | FastAPI | REST API server |
| **LLM** | Google Gemini | Text generation and chat |
| **Vector DB** | ChromaDB | Embedding storage and retrieval |
| **Embeddings** | Google Embeddings | Document vectorization |
| **Scheduler** | APScheduler | Automated task execution |
| **Static Site** | Hugo | Blog generation |
| **PDF Processing** | PyPDF2 / pdfplumber | Text extraction |
| **State Management** | LangGraph | Workflow orchestration |
| **Frontend** | HTML/CSS/JS | Chat interface |

## Design Principles

### 1. Modularity
Each component is self-contained and can be updated independently.

### 2. RAG-First Approach
All content generation is grounded in retrieved context to ensure factual accuracy.

### 3. Quality Gates
Blog posts undergo automated quality review before publishing.

### 4. Automation
Minimal manual intervention required for daily operations.

### 5. Extensibility
Easy to add new:
- ArXiv categories
- LLM providers
- Publishing targets
- Analysis features

## Security Considerations

- **API Keys**: Stored in environment variables, never committed
- **Data Privacy**: Papers are publicly available from ArXiv
- **Rate Limiting**: Respects ArXiv API guidelines
- **Input Validation**: All user inputs sanitized
- **Access Control**: (Future) Authentication for admin endpoints

## Performance Characteristics

- **Ingestion**: ~5-10 papers/minute (depends on PDF size)
- **Embedding**: ~100 chunks/minute with Google Embeddings
- **Blog Generation**: 2-5 minutes per post (includes quality review)
- **Chat Response**: 1-3 seconds (depends on query complexity)
- **Vector Search**: <100ms for similarity search

## Scaling Considerations

### Current Architecture (Single Node)
- Suitable for: Personal use, small teams, prototyping
- Limits: ~1000 papers, single concurrent user

### Future Scalability
- **Database**: Migrate to Pinecone/Weaviate for production
- **Compute**: Containerize with Docker for cloud deployment
- **Caching**: Add Redis for query caching
- **Queue**: Use Celery for async job processing

---

**Next**: Learn how to [configure Sentinal](configuration.md) for your needs.
