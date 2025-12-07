import os
from git import Repo
from src.core.config import settings
from src.core.models import ResearchState
from src.utils import logger

log = logger.get_logger(__name__)

BLOG_ROOT = "blog"
CONTENT_DIR = os.path.join(BLOG_ROOT, settings.github['content_path'])

def publish_node(state: ResearchState):
    try:
        # Save file locally
        filename = f"{state.paper.arxiv_id}.md"
        filepath = os.path.join(CONTENT_DIR, filename)
        
        os.makedirs(CONTENT_DIR, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(state.blog_content)
            
        log.info(f"Blog post saved to {filepath}")
        
        # Git Push (Assuming the 'blog' folder is init as a repo)
        push_to_github(filename)
        
        return state
    except Exception as e:
        log.error(f"Publishing failed: {e}")
        raise e

def push_to_github(filename):
    try:
        repo = Repo(BLOG_ROOT)
        
        # Check if remote exists, if not, skip push (dev mode)
        if not repo.remotes:
            log.warning("No remote configured for git repo. Skipping push.")
            return

        repo.index.add([os.path.join(settings.github['content_path'], filename)])
        repo.index.commit(f"Publish post: {filename}")
        origin = repo.remote(name='origin')
        origin.push()
        log.info("Pushed to GitHub.")
    except Exception as e:
        log.error(f"Git operation failed: {e}")
