# Configuration

Complete configuration reference for Sentinal.

## Environment Variables

Sentinal uses environment variables for configuration. Create a `.env` file in the project root.

### Required Variables

```env
# Google Gemini API Key (Required)
GOOGLE_API_KEY=your_gemini_api_key_here
```

**How to get an API key**:
1. Visit [Google AI Studio](https://ai.google.dev/)
2. Click "Get API Key"
3. Create a new API key
4. Copy and paste into `.env`

### ArXiv Configuration

```env
# ArXiv categories to monitor (comma-separated)
ARXIV_CATEGORIES=cs.AI,cs.LG,cs.CL,cs.CV

# Maximum papers to fetch per run
MAX_PAPERS_PER_RUN=20

# Days to look back for new papers
ARXIV_LOOKBACK_DAYS=7

# Minimum paper score threshold (0.0-1.0)
MIN_PAPER_SCORE=0.7
```

**Available ArXiv categories**:
- `cs.AI` - Artificial Intelligence
- `cs.LG` - Machine Learning
- `cs.CL` - Computation and Language (NLP)
- `cs.CV` - Computer Vision
- `cs.NE` - Neural and Evolutionary Computing
- `cs.RO` - Robotics
- See [ArXiv categories](https://arxiv.org/category_taxonomy) for full list

### Database Configuration

```env
# ChromaDB storage path
CHROMA_DB_PATH=data/chroma_db

# Collection name for papers
COLLECTION_NAME=research_papers

# Embedding model
EMBEDDING_MODEL=models/embedding-001

# Chunk size for text splitting
CHUNK_SIZE=512
CHUNK_OVERLAP=50
```

### LLM Configuration

```env
# Gemini model for generation
GEMINI_MODEL=gemini-1.5-flash

# Alternative models:
# GEMINI_MODEL=gemini-1.5-pro  # Higher quality, slower
# GEMINI_MODEL=gemini-1.0-pro  # Legacy model

# Temperature for generation (0.0-1.0)
GENERATION_TEMPERATURE=0.7

# Max tokens for blog posts
MAX_BLOG_TOKENS=2048

# Max tokens for chat responses
MAX_CHAT_TOKENS=1024
```

### Scheduler Configuration

```env
# Enable automated scheduling
ENABLE_SCHEDULER=true

# Ingestion schedule (cron format)
INGESTION_CRON_HOUR=2
INGESTION_CRON_MINUTE=0

# Blog generation schedule
BLOG_GENERATION_CRON_DAY=0  # Sunday
BLOG_GENERATION_CRON_HOUR=10
```

### Logging Configuration

```env
# Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=INFO

# Log file path
LOG_FILE=logs/sentinal.log

# Log rotation
LOG_MAX_BYTES=10485760  # 10MB
LOG_BACKUP_COUNT=5
```

### Blog Publishing Configuration

```env
# Hugo blog directory
HUGO_BLOG_DIR=blog

# Hugo content path
HUGO_CONTENT_PATH=blog/content/posts

# Git auto-commit
GIT_AUTO_COMMIT=true

# Git remote (optional)
GIT_REMOTE_URL=https://github.com/yourusername/blog.git
GIT_BRANCH=main
```

### API Configuration

```env
# API host
API_HOST=0.0.0.0

# API port
API_PORT=8000

# CORS origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# Enable API docs
ENABLE_API_DOCS=true
```

## Configuration File

For more advanced configuration, you can use `config/config.yaml`:

```yaml
# config/config.yaml
arxiv:
  categories:
    - cs.AI
    - cs.LG
    - cs.CL
  max_results: 20
  lookback_days: 7
  
database:
  path: data/chroma_db
  collection: research_papers
  
llm:
  provider: gemini
  model: gemini-1.5-flash
  temperature: 0.7
  max_tokens:
    blog: 2048
    chat: 1024
    
rag:
  chunk_size: 512
  chunk_overlap: 50
  top_k_results: 5
  
scheduler:
  enabled: true
  ingestion:
    cron: "0 2 * * *"  # Daily at 2 AM
  blog_generation:
    cron: "0 10 * * 0"  # Sundays at 10 AM
    
logging:
  level: INFO
  file: logs/sentinal.log
  rotation:
    max_bytes: 10485760
    backup_count: 5
```

## Model Selection

### Gemini Model Comparison

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| `gemini-1.5-flash` | ⚡⚡⚡ | ⭐⭐ | 💰 | Chat, quick summaries |
| `gemini-1.5-pro` | ⚡ | ⭐⭐⭐ | 💰💰💰 | Detailed analysis, blog posts |
| `gemini-1.0-pro` | ⚡⚡ | ⭐⭐ | 💰💰 | Legacy applications |

**Recommendation**: Use `gemini-1.5-flash` for development and chat, upgrade to `gemini-1.5-pro` for production blog generation if quality is critical.

## ArXiv Category Selection

Choose categories based on your research interests:

### Popular Combinations

**AI/ML Focus**:
```env
ARXIV_CATEGORIES=cs.AI,cs.LG,cs.NE
```

**NLP Focus**:
```env
ARXIV_CATEGORIES=cs.CL,cs.AI,cs.LG
```

**Computer Vision**:
```env
ARXIV_CATEGORIES=cs.CV,cs.AI,cs.LG
```

**Broad AI Coverage**:
```env
ARXIV_CATEGORIES=cs.AI,cs.LG,cs.CL,cs.CV,cs.NE,cs.RO
```

## RAG Configuration

### Chunking Strategy

```env
# Smaller chunks = more precise retrieval, less context
CHUNK_SIZE=256
CHUNK_OVERLAP=25

# Larger chunks = more context, less precise
CHUNK_SIZE=1024
CHUNK_OVERLAP=100
```

**Recommendation**: 
- Small documents (abstracts): 256-512 tokens
- Full papers: 512-1024 tokens

### Retrieval Parameters

```env
# Number of chunks to retrieve
TOP_K_RESULTS=5

# Similarity threshold (0.0-1.0)
SIMILARITY_THRESHOLD=0.7
```

## Quality Control Settings

```env
# Minimum quality score for blog posts (0.0-1.0)
MIN_QUALITY_SCORE=0.8

# Enable human-in-the-loop approval
HUMAN_APPROVAL_REQUIRED=false

# Maximum retries for generation
MAX_GENERATION_RETRIES=3
```

## Performance Tuning

### For Faster Ingestion

```env
CHUNK_SIZE=1024  # Larger chunks = fewer embeddings
MAX_PAPERS_PER_RUN=10  # Limit papers per run
```

### For Better Quality

```env
GEMINI_MODEL=gemini-1.5-pro  # Better model
GENERATION_TEMPERATURE=0.5  # More focused outputs
TOP_K_RESULTS=10  # More context for generation
```

### For Cost Optimization

```env
GEMINI_MODEL=gemini-1.5-flash  # Cheaper model
MAX_BLOG_TOKENS=1024  # Shorter outputs
TOP_K_RESULTS=3  # Less context retrieval
```

## Security Best Practices

### 1. Protect API Keys

```bash
# Never commit .env file
echo ".env" >> .gitignore

# Use environment variables in production
export GOOGLE_API_KEY=your_key_here
```

### 2. File Permissions

```bash
# Restrict .env access (Unix-like systems)
chmod 600 .env
```

### 3. API Rate Limits

```env
# Respect ArXiv rate limits
ARXIV_REQUESTS_PER_SECOND=3

# Implement backoff
REQUEST_RETRY_DELAY=60
```

## Example Configurations

### Development Setup

```env
GOOGLE_API_KEY=your_key
ARXIV_CATEGORIES=cs.AI
MAX_PAPERS_PER_RUN=5
GEMINI_MODEL=gemini-1.5-flash
LOG_LEVEL=DEBUG
ENABLE_SCHEDULER=false
GIT_AUTO_COMMIT=false
```

### Production Setup

```env
GOOGLE_API_KEY=your_key
ARXIV_CATEGORIES=cs.AI,cs.LG,cs.CL
MAX_PAPERS_PER_RUN=20
GEMINI_MODEL=gemini-1.5-pro
LOG_LEVEL=INFO
ENABLE_SCHEDULER=true
GIT_AUTO_COMMIT=true
GIT_REMOTE_URL=https://github.com/yourusername/blog.git
MIN_QUALITY_SCORE=0.85
```

## Configuration Validation

Test your configuration:

```python
from src.core.config import get_config

config = get_config()
print(f"API Key configured: {'✓' if config.google_api_key else '✗'}")
print(f"ArXiv categories: {config.arxiv_categories}")
print(f"Database path: {config.chroma_db_path}")
```

---

**Next**: Learn how to use Sentinal with the [Usage Guide](usage.md).
