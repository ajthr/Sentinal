# Development Guide

Guide for developers who want to contribute to or extend Sentinal.

## Development Setup

### Clone and Configure

```bash
# Clone repository
git clone https://github.com/yourusername/sentinal.git
cd sentinal

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt
```

### Development Dependencies

Create `requirements-dev.txt`:
```
pytest==7.4.0
pytest-cov==4.1.0
black==23.7.0
isort==5.12.0
flake8==6.0.0
mypy==1.4.1
pre-commit==3.3.3
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

Create `.pre-commit-config.yaml`:
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.7.0
    hooks:
      - id: black
        language_version: python3.10
  
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
  
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: ['--max-line-length=100']
```

## Project Structure

### Detailed Module Breakdown

```
sentinal/
├── src/
│   ├── __init__.py
│   ├── core/               # Core functionality
│   │   ├── config.py      # Configuration management
│   │   ├── database.py    # ChromaDB interface
│   │   └── models.py      # Data models (Pydantic)
│   │
│   ├── modules/            # Main business logic
│   │   ├── research.py    # ArXiv integration
│   │   ├── writing.py     # Blog generation
│   │   ├── publishing.py  # Hugo publishing
│   │   └── workflow.py    # LangGraph orchestration
│   │
│   ├── rag/               # RAG components
│   │   ├── chunking.py    # Text splitting
│   │   ├── embeddings.py  # Embedding generation
│   │   ├── retrieval.py   # Vector search
│   │   └── generation.py  # LLM generation
│   │
│   ├── scheduler/          # Task scheduling
│   │   ├── manager.py     # APScheduler setup
│   │   └── jobs.py        # Job definitions
│   │
│   ├── api/               # FastAPI endpoints
│   │   ├── routes.py      # Route handlers
│   │   └── models.py      # Request/response schemas
│   │
│   └── utils/             # Utilities
│       ├── logger.py      # Logging setup
│       ├── pdf_extractor.py  # PDF processing
│       └── quality_check.py  # Quality validation
│
├── tests/                  # Test suite
│   ├── test_research.py
│   ├── test_writing.py
│   └── test_rag.py
│
├── docs/                   # Documentation
├── blog/                   # Hugo site
├── main.py                # Entry point
└── requirements.txt       # Dependencies
```

## Code Style Guidelines

### Python Style (PEP 8)

```python
# Good: Clear function names, type hints
def generate_blog_post(
    topic: str,
    max_tokens: int = 2048,
    quality_threshold: float = 0.8
) -> BlogPost:
    """Generate a blog post about the given topic.
    
    Args:
        topic: The topic to write about
        max_tokens: Maximum tokens for generation
        quality_threshold: Minimum quality score
        
    Returns:
        BlogPost object with generated content
        
    Raises:
        ValueError: If topic is empty
        GenerationError: If generation fails
    """
    if not topic:
        raise ValueError("Topic cannot be empty")
    
    # Implementation...
    pass

# Bad: No type hints, unclear names
def gen(t, mt=2048):
    if not t:
        return None
    # ...
```

### Code Formatting

```bash
# Format code with Black
black src/ tests/

# Sort imports with isort
isort src/ tests/

# Check linting
flake8 src/ tests/
```

### Type Checking

```bash
# Run mypy
mypy src/
```

## Adding New Features

### Example: Add New LLM Provider

**1. Create provider module**:
```python
# src/rag/providers/openai_provider.py
from typing import List
from openai import OpenAI

class OpenAIProvider:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
    
    def generate(self, prompt: str, max_tokens: int = 1024) -> str:
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens
        )
        return response.choices[0].message.content
```

**2. Update configuration**:
```python
# src/core/config.py
class Config:
    # ... existing fields ...
    llm_provider: str = "gemini"  # or "openai"
    openai_api_key: Optional[str] = None
```

**3. Add to generation module**:
```python
# src/rag/generation.py
def get_llm_provider(config: Config):
    if config.llm_provider == "gemini":
        return GeminiProvider(config.google_api_key)
    elif config.llm_provider == "openai":
        return OpenAIProvider(config.openai_api_key)
    else:
        raise ValueError(f"Unknown provider: {config.llm_provider}")
```

**4. Write tests**:
```python
# tests/test_openai_provider.py
import pytest
from src.rag.providers.openai_provider import OpenAIProvider

def test_openai_generation():
    provider = OpenAIProvider(api_key="test-key")
    response = provider.generate("Hello")
    assert isinstance(response, str)
    assert len(response) > 0
```

### Example: Add New API Endpoint

```python
# src/api/routes.py
from fastapi import APIRouter, HTTPException
from src.api.models import SummaryRequest, SummaryResponse

router = APIRouter()

@router.post("/summarize", response_model=SummaryResponse)
async def summarize_paper(request: SummaryRequest):
    """Generate a summary for a paper."""
    try:
        # Get paper from database
        paper = get_paper(request.paper_id)
        
        # Generate summary
        summary = generate_summary(paper.full_text)
        
        return SummaryResponse(
            paper_id=request.paper_id,
            summary=summary,
            word_count=len(summary.split())
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

## Testing

### Running Tests
For detailed test architecture and setup, see [tests/README.md](../tests/README.md).

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_research.py

# Run with verbose output
pytest -v

# Run tests matching pattern
pytest -k "test_arxiv"
```

### Writing Tests

```python
# tests/test_research.py
import pytest
from src.modules.research import ArxivResearcher

@pytest.fixture
def researcher():
    return ArxivResearcher()

def test_fetch_papers(researcher):
    papers = researcher.fetch_recent_papers(
        categories=["cs.AI"],
        max_results=5
    )
    assert len(papers) <= 5
    assert all(hasattr(p, 'title') for p in papers)

def test_process_paper(researcher, tmp_path):
    # Create temporary database
    db_path = tmp_path / "test_db"
    # ... test implementation
```

### Test Coverage

Aim for >80% code coverage:

```bash
# Generate coverage report
pytest --cov=src --cov-report=html tests/

# View report
open htmlcov/index.html
```

## Debugging

### Using Python Debugger

```python
# Add breakpoint in code
import pdb; pdb.set_trace()

# Or use built-in breakpoint (Python 3.7+)
breakpoint()

# Debug commands:
# n - next line
# s - step into
# c - continue
# p variable - print variable
# q - quit
```

### Logging for Debugging

```python
from src.utils import logger

log = logger.get_logger(__name__)

def complex_function():
    log.debug("Starting complex function")
    log.info(f"Processing {len(items)} items")
    log.warning("This might be slow")
    log.error("Something went wrong")
```

## Contributing

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes and commit
git add .
git commit -m "Add: New feature description"

# Push to remote
git push origin feature/new-feature

# Create pull request on GitHub
```

### Commit Message Format

```
Type: Short description (50 chars max)

Longer description if needed (wrap at 72 chars)

Types: Add, Fix, Update, Remove, Refactor, Docs, Test
```

Examples:
```
Add: Support for OpenAI as LLM provider
Fix: Handle PDF extraction errors gracefully
Update: Improve chunking algorithm for better context
Docs: Add API reference documentation
```

### Pull Request Guidelines

1. **Write clear description** of what the PR does
2. **Reference issues** if applicable (#123)
3. **Add tests** for new features
4. **Update documentation** if needed
5. **Ensure CI passes** (tests, linting)
6. **Request review** from maintainers

### Code Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests are included and passing
- [ ] Documentation is updated
- [ ] No breaking changes (or documented)
- [ ] Performance considerations addressed
- [ ] Security implications considered

## Advanced Topics

### Extending the RAG Pipeline

```python
# Custom chunking strategy
from src.rag.chunking import TextChunker

class SemanticChunker(TextChunker):
    def chunk(self, text: str) -> List[str]:
        # Implement semantic chunking
        # based on sentence embeddings
        pass
```

### Custom Quality Checks

```python
# src/utils/quality_check.py
def check_technical_accuracy(content: str) -> float:
    """Custom quality check for technical accuracy."""
    # Implement your logic
    score = 0.0
    # ...
    return score
```

### Database Migrations

```python
# scripts/migrate_database.py
from src.core.database import get_database

def migrate_v1_to_v2():
    """Migrate database from v1 to v2 schema."""
    db = get_database()
    
    # Get all documents
    docs = db.get_all_documents()
    
    # Update schema
    for doc in docs:
        doc.metadata['version'] = 'v2'
        db.update_document(doc)
```

## Performance Optimization

### Profiling

```python
import cProfile
import pstats

# Profile a function
profiler = cProfile.Profile()
profiler.enable()

# Your code here
result = expensive_function()

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # Top 10 functions
```

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_embedding(text: str):
    """Cache embeddings to avoid recomputation."""
    return embedder.generate(text)
```

## Resources

- **Python Best Practices**: [The Hitchhiker's Guide to Python](https://docs.python-guide.org/)
- **FastAPI**: [FastAPI Documentation](https://fastapi.tiangolo.com/)
- **LangChain**: [LangChain Docs](https://python.langchain.com/)
- **Testing**: [pytest Documentation](https://docs.pytest.org/)

---

**Ready to contribute?** Check the [GitHub Issues](https://github.com/yourusername/sentinal/issues) for good first issues!
