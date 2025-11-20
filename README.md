# Sentinal - Autonomous Research Agent

Sentinal is an autonomous AI agent that monitors ArXiv for new AI research, generates technical blog posts using Gemini (RAG), and publishes them to a Hugo static site.

## Features

- **Automated Research Monitoring**: Tracks ArXiv for new papers in AI/ML
- **RAG-Based Generation**: Uses retrieval-augmented generation for accurate, grounded content
- **State Machine Workflow**: LangGraph-powered pipeline with quality gates
- **Scheduled Execution**: APScheduler for automated daily runs
- **Vector Database**: ChromaDB for semantic search and retrieval

## Architecture

The system uses a state machine workflow:
1. Download papers from ArXiv
2. Extract and chunk text
3. Generate embeddings and store in vector DB
4. Generate blog post using RAG
5. Quality review
6. Publish to Hugo site

## Setup

1. **Prerequisites**: Python 3.10+

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configuration**:
   - Copy `.env.example` to `.env`
   - Add your `GOOGLE_API_KEY` (Gemini)

4. **Initialize Database**:
   ```bash
   python -c "from src.core.database import init_database; init_database()"
   ```

## Usage

Start the agent:
```bash
python main.py
```

The API server will start on `http://localhost:8000`
