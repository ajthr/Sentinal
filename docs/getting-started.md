# Getting Started

This guide will help you get Sentinal up and running quickly.

## Prerequisites

Before you begin, ensure you have:

- **Python 3.10 or higher** - [Download Python](https://www.python.org/downloads/)
- **Git** - [Download Git](https://git-scm.com/downloads)
- **Hugo Extended** - [Download Hugo](https://gohugo.io/installation/) (for blog generation)
- **Google API Key** - [Get Gemini API Key](https://ai.google.dev/)

### System Requirements

- **OS**: Windows, macOS, or Linux
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB for application and dependencies
- **Network**: Internet connection for ArXiv API and Gemini

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/sentinal.git
cd sentinal
```

### Step 2: Set Up Python Environment

**Using venv (recommended)**:
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

**Using conda**:
```bash
conda create -n sentinal python=3.10
conda activate sentinal
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Copy example (if available)
cp .env.example .env

# Or create manually
touch .env
```

Add your configuration to `.env`:

```env
# Required: Google Gemini API Key
GOOGLE_API_KEY=your_gemini_api_key_here

# Optional: ArXiv Settings
ARXIV_CATEGORIES=cs.AI,cs.LG,cs.CL
MAX_PAPERS_PER_RUN=10

# Optional: Database
CHROMA_DB_PATH=data/chroma_db
COLLECTION_NAME=research_papers

# Optional: Logging
LOG_LEVEL=INFO
LOG_FILE=logs/sentinal.log
```

### Step 5: Initialize Folders

**On Windows (PowerShell)**:
```powershell
.\setup_sentinal.ps1
```

**On macOS/Linux**:
```bash
mkdir -p data logs blog docs/showcase/papers docs/showcase/blog_posts
```

### Step 6: Set Up Hugo (Optional but Recommended)

See the detailed [Hugo Setup Guide](hugo-setup.md) for complete instructions.

**Quick setup**:
```bash
# Install Hugo Extended
# See https://gohugo.io/installation/

# Verify installation
hugo version

# Download a theme
git clone https://github.com/theNewDynamic/gohugo-theme-ananke.git blog/themes/ananke
```

## First Run

### 1. Start the Server

```bash
python main.py
```

You should see:
```
INFO: Sentinal Agent Starting...
INFO: Starting API server and Background Scheduler
INFO: Uvicorn running on http://0.0.0.0:8000
```

### 2. Access the Chat Interface

Open your browser and navigate to:
```
http://localhost:8000/chat
```

### 3. Test the Chat (Optional)

Try asking a question:
```
"What papers are available about transformers?"
```

**Note**: The chat will only work after you've ingested some papers (see next section).

## Ingesting Your First Papers

### Manual Ingestion

Run the ingestion script:

```python
from src.modules.research import ArxivResearcher
from src.core.database import get_database

# Initialize
db = get_database()
researcher = ArxivResearcher()

# Download recent papers
papers = researcher.fetch_recent_papers(
    categories=["cs.AI"], 
    max_results=5
)

# Process and store
for paper in papers:
    researcher.process_paper(paper, db)
```

### Using Example Papers

Test with the included sample PDFs:

```python
from src.rag.embeddings import EmbeddingGenerator
from src.core.database import get_database
import os

db = get_database()
embedder = EmbeddingGenerator()

# Process example papers
example_dir = "docs/showcase/papers"
for filename in os.listdir(example_dir):
    if filename.endswith('.pdf'):
        filepath = os.path.join(example_dir, filename)
        # Process PDF...
```

## Generating Your First Blog Post

Once you have papers ingested:

```python
from src.modules.writing import BlogWriter
from src.core.database import get_database

db = get_database()
writer = BlogWriter()

# Generate a blog post
blog_post = writer.generate_post(
    topic="Recent advances in transformer architectures",
    db=db
)

# Save to file
with open(f"blog/content/posts/{blog_post.title}.md", "w") as f:
    f.write(blog_post.content)
```

## Verification

### Check Installation

```bash
# Verify Python dependencies
pip list | grep -E "fastapi|chromadb|langchain|google-generativeai"

# Check folder structure
ls -la data/ logs/ blog/

# Test database connection
python -c "from src.core.database import init_database; init_database(); print('Database OK')"
```

### Check Logs

```bash
# View logs
tail -f logs/sentinal.log

# On Windows:
Get-Content logs/sentinal.log -Wait
```

## Common Issues

### Issue: `ModuleNotFoundError`

**Solution**: Ensure virtual environment is activated and dependencies installed:
```bash
pip install -r requirements.txt
```

### Issue: `GOOGLE_API_KEY not found`

**Solution**: Create `.env` file with your API key:
```env
GOOGLE_API_KEY=your_key_here
```

### Issue: ChromaDB initialization error

**Solution**: Ensure data folder exists and has write permissions:
```bash
mkdir -p data/chroma_db
chmod 755 data/chroma_db  # On Unix-like systems
```

### Issue: Port 8000 already in use

**Solution**: Change the port in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8080)  # Use different port
```

## Next Steps

Now that you have Sentinal running:

1. **Read the [Usage Guide](usage.md)** - Learn detailed usage patterns
2. **Configure Hugo** - Set up your blog with the [Hugo Setup Guide](hugo-setup.md)
3. **Explore Examples** - Check out [Examples](examples.md) for sample outputs
4. **Set Up Automation** - Configure scheduled tasks (see [Configuration](configuration.md))

## Quick Reference Commands

```bash
# Start server
python main.py

# Activate environment
source venv/bin/activate  # Unix
venv\Scripts\activate      # Windows

# View logs
tail -f logs/sentinal.log

# Run tests (if available)
pytest tests/

# Build Hugo site
cd blog && hugo && cd ..

# Preview Hugo site
cd blog && hugo server && cd ..
```

---

**Need help?** Check the [Configuration Guide](configuration.md) or [Architecture](architecture.md) documentation.
