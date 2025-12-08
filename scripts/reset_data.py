import shutil
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

DATA_DIR = Path("data")
BLOG_POSTS_DIR = Path("blog/content/posts")

def reset_data():
    """Wipes the data directory and recreates structure."""
    if DATA_DIR.exists():
        print(f"🗑️  Deleting {DATA_DIR.absolute()}...")
        try:
            shutil.rmtree(DATA_DIR)
            print("   Deleted.")
        except Exception as e:
            print(f"   Error deleting data dir: {e}")
    else:
        print("   Data dir does not exist.")

    # Recreate structure
    print("✨ Recreating directory structure...")
    DATA_DIR.mkdir(exist_ok=True)
    (DATA_DIR / "chromadb").mkdir(exist_ok=True)
    (DATA_DIR / "downloads").mkdir(exist_ok=True)
    (DATA_DIR / "sentinal.db").touch() # Empty DB file? No, sqlite creates it.
    
    print("✅ Data reset complete.")
    
    # Check about Blog Posts
    if BLOG_POSTS_DIR.exists():
        count = len(list(BLOG_POSTS_DIR.glob("*.md")))
        if count > 0:
            print(f"\n⚠️  Found {count} blog posts in {BLOG_POSTS_DIR}.")
            print("   Note: Clearning DB means these posts are 'forgotten' but files remain.")
            choice = input(f"   Do you want to delete these blog posts too? (y/N): ")
            if choice.lower() == 'y':
                shutil.rmtree(BLOG_POSTS_DIR)
                BLOG_POSTS_DIR.mkdir(parents=True, exist_ok=True)
                print("   Blog posts deleted.")

if __name__ == "__main__":
    print("WARNING: This will delete the entire 'data/' directory (Databases, Vectors, PDFs).")
    confirm = input("Are you sure you want to proceed? (y/N): ")
    
    if confirm.lower() == 'y':
        reset_data()
    else:
        print("Operation cancelled.")
