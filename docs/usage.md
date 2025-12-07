# Usage Guide

Detailed instructions for using Sentinal's various features and workflows.

## Table of Contents

1. [Running the Ingestion Pipeline](#running-the-ingestion-pipeline)
2. [Generating Blog Posts](#generating-blog-posts)
3. [Using the Chat Interface](#using-the-chat-interface)
4. [Database Management](#database-management)
5. [Monitoring and Logs](#monitoring-and-logs)

## Running the Ingestion Pipeline

The ingestion pipeline downloads papers from ArXiv, extracts text, chunks content, and stores embeddings.

### Automated (Scheduled) Ingestion

Sentinal runs ingestion automatically based on the schedule configured in your environment:

```env
ENABLE_SCHEDULER=true
INGESTION_CRON_HOUR=2  # Runs daily at 2 AM
```

Check the scheduler status:
```python
from src.scheduler.manager import get_scheduler

scheduler = get_scheduler()
scheduler.print_jobs()
```

### Manual Ingestion

#### Option 1: Using the API (Recommended)

```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{"categories": ["cs.AI"], "max_results": 10}'
```

#### Option 2: Using Python Scripts

```python
from src.modules.research import ArxivResearcher
from src.core.database import get_database

# Initialize components
db = get_database()
researcher = ArxivResearcher()

# Fetch recent papers
papers = researcher.fetch_recent_papers(
    categories=["cs.AI", "cs.LG"],
    max_results=10,
    days_back=7
)

print(f"Found {len(papers)} papers")

# Process each paper
for paper in papers:
    print(f"Processing: {paper.title}")
    researcher.process_paper(paper, db)
    
print("Ingestion complete!")
```

#### Option 3: Process Local PDFs

```python
from src.utils.pdf_extractor import extract_text_from_pdf
from src.rag.chunking import chunk_text
from src.rag.embeddings import EmbeddingGenerator
from src.core.database import get_database

# Initialize
db = get_database()
embedder = EmbeddingGenerator()

# Process a PDF
pdf_path = "docs/showcase/papers/2512.04013v1.pdf"
text = extract_text_from_pdf(pdf_path)
chunks = chunk_text(text, chunk_size=512)

# Generate and store embeddings
for i, chunk in enumerate(chunks):
    embedding = embedder.generate_embedding(chunk)
    db.add_document(
        document_id=f"custom_paper_{i}",
        text=chunk,
        embedding=embedding,
        metadata={"source": pdf_path, "chunk_index": i}
    )
```

### Monitoring Ingestion

```python
# Check ingestion status
from src.core.database import get_database

db = get_database()
collection = db.get_collection()

# Get statistics
print(f"Total documents: {collection.count()}")
print(f"Collections: {db.list_collections()}")
```

## Generating Blog Posts

### Automated Blog Generation

Configure scheduled generation:

```env
BLOG_GENERATION_CRON_DAY=0  # Sunday
BLOG_GENERATION_CRON_HOUR=10  # 10 AM
```

### Manual Blog Generation

#### Option 1: Generate from Topic

```python
from src.modules.writing import BlogWriter
from src.core.database import get_database

db = get_database()
writer = BlogWriter()

# Generate blog post
blog_post = writer.generate_post(
    topic="Recent advances in transformer architectures",
    db=db,
    max_tokens=2048
)

# Review the post
print(f"Title: {blog_post.title}")
print(f"Content preview: {blog_post.content[:200]}...")
print(f"Quality score: {blog_post.quality_score}")

# Save if quality is good
if blog_post.quality_score >= 0.8:
    output_path = f"blog/content/posts/{blog_post.slug}.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(blog_post.to_markdown())
    print(f"Saved to: {output_path}")
```

#### Option 2: Generate from Specific Paper

```python
# Generate blog post about a specific paper
paper_id = "2512.04013v1"

blog_post = writer.generate_from_paper(
    paper_id=paper_id,
    db=db
)
```

### Quality Review Process

Blog posts undergo automated quality review:

```python
from src.utils.quality_check import check_quality

# Check quality metrics
quality_report = check_quality(blog_post.content)

print(f"Readability: {quality_report.readability_score}")
print(f"Technical depth: {quality_report.technical_score}")
print(f"Citation coverage: {quality_report.citation_score}")
print(f"Overall: {quality_report.overall_score}")

# Review feedback
if quality_report.overall_score < 0.8:
    print("Issues found:")
    for issue in quality_report.issues:
        print(f"- {issue}")
```

### Publishing Workflow

```bash
# 1. Generate Hugo content
cd blog
hugo

# 2. Preview locally
hugo server
# Visit http://localhost:1313

# 3. Build for production
hugo --minify

# 4. Commit and push
git add content/posts/
git commit -m "Add new blog post: <title>"
git push origin main
```

## Using the Chat Interface

### Web Interface

1. Start the server:
```bash
python main.py
```

2. Open browser:
```
http://localhost:8000/chat
```

3. Ask questions:
```
"What are the main innovations in the attention mechanism?"
"Compare transformer and LSTM architectures"
"Explain the self-attention mechanism"
```

### API Usage

#### Send Chat Message

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the transformer architecture?",
    "conversation_id": "optional-conversation-id"
  }'
```

Response:
```json
{
  "response": "The transformer architecture is...",
  "citations": [
    {"paper_id": "...", "title": "...", "relevance": 0.95}
  ],
  "conversation_id": "abc-123"
}
```

#### Python Client

```python
import requests

def ask_question(question, conversation_id=None):
    url = "http://localhost:8000/api/v1/chat"
    payload = {
        "message": question,
        "conversation_id": conversation_id
    }
    
    response = requests.post(url, json=payload)
    data = response.json()
    
    print(f"Answer: {data['response']}")
    print(f"\nCitations:")
    for citation in data['citations']:
        print(f"- {citation['title']}")
    
    return data['conversation_id']

# Use it
conv_id = ask_question("What is self-attention?")
conv_id = ask_question("How does it differ from RNNs?", conv_id)
```

### Multi-Turn Conversations

The chat maintains conversation context:

```python
from src.api.routes import chat_endpoint

# First question
response1 = chat_endpoint({
    "message": "What are transformers?",
    "conversation_id": None
})

# Follow-up (uses context)
response2 = chat_endpoint({
    "message": "How do they compare to RNNs?",
    "conversation_id": response1["conversation_id"]
})
```

## Database Management

### View Database Contents

```python
from src.core.database import get_database

db = get_database()
collection = db.get_collection()

# Get all documents
results = collection.get(limit=10)

print(f"Total documents: {len(results['documents'])}")
for i, doc in enumerate(results['documents']):
    print(f"{i+1}. {doc[:100]}...")
```

### Search Database

```python
# Semantic search
query = "transformer architecture"
results = collection.query(
    query_texts=[query],
    n_results=5
)

print(f"Top {len(results['documents'][0])} results for: {query}")
for doc, distance in zip(results['documents'][0], results['distances'][0]):
    print(f"Distance: {distance:.3f}")
    print(f"Text: {doc[:200]}...")
    print()
```

### Rebuild Embeddings

If you need to regenerate all embeddings:

```python
from src.rag.embeddings import EmbeddingGenerator
from src.core.database import get_database, init_database

# Backup current database
import shutil
shutil.copytree("data/chroma_db", "data/chroma_db_backup")

# Reinitialize database
init_database(reset=True)

# Reprocess all papers
# (Use ingestion pipeline with your paper sources)
```

### Clean Database

Remove old or low-quality entries:

```python
# Remove documents by metadata
db.delete_where({"quality_score": {"$lt": 0.5}})

# Remove specific paper
db.delete_where({"paper_id": "2512.04013v1"})

# Clear entire collection (careful!)
db.delete_collection()
init_database()
```

### Backup and Restore

```bash
# Backup
tar -czf chroma_backup_$(date +%Y%m%d).tar.gz data/chroma_db

# Restore
tar -xzf chroma_backup_20231208.tar.gz
```

## Monitoring and Logs

### Log Locations

```
logs/
├── sentinal.log          # Main application log
├── ingestion.log         # Ingestion pipeline logs
├── generation.log        # Blog generation logs
└── api.log              # API request logs
```

### View Real-Time Logs

```bash
# All logs
tail -f logs/sentinal.log

# Specific module
tail -f logs/ingestion.log

# Filter for errors
grep ERROR logs/sentinal.log

# Last 100 lines
tail -n 100 logs/sentinal.log
```

### Log Levels

Configure in `.env`:
```env
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Understanding Log Output

```
2024-12-08 05:30:00 INFO [ingestion] Starting ArXiv fetch for cs.AI
2024-12-08 05:30:05 INFO [ingestion] Found 15 new papers
2024-12-08 05:30:10 INFO [embeddings] Generating embeddings for paper 1/15
2024-12-08 05:31:00 INFO [database] Stored 342 chunks in ChromaDB
2024-12-08 05:31:00 INFO [ingestion] Ingestion complete
```

### Performance Monitoring

```python
import time
from src.core.database import get_database

# Measure query performance
db = get_database()
start = time.time()

results = db.query("transformer architecture", top_k=10)

elapsed = time.time() - start
print(f"Query time: {elapsed:.3f}s")
```

### Health Checks

```bash
# Check if server is running
curl http://localhost:8000/health

# Check database
python -c "from src.core.database import get_database; db = get_database(); print('DB OK')"

# Check API key
python -c "from src.core.config import get_config; print('API Key:', 'SET' if get_config().google_api_key else 'NOT SET')"
```

## Common Workflows

### Daily Research Monitoring

```bash
# Morning routine
python main.py  # Start server
# Check http://localhost:8000/chat for new papers
```

### Weekly Blog Generation

```bash
# Sunday morning
python scripts/generate_weekly_blog.py
cd blog && hugo server  # Preview
cd blog && hugo && git push  # Publish
```

### Ad-hoc Research

```python
# Quick question about a topic
from src.api.routes import chat_endpoint

response = chat_endpoint({
    "message": "Latest developments in vision transformers?"
})
print(response["response"])
```

---

**Next**: Set up your blog with the [Hugo Setup Guide](hugo-setup.md).
