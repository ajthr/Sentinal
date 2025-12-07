import sqlite3
import json
from datetime import datetime
from src.core.config import settings
from src.core.models import Paper, BlogPost

DB_PATH = settings.database['sqlite_path']

def init_database():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS papers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arxiv_id TEXT UNIQUE,
        title TEXT,
        authors TEXT,
        abstract TEXT,
        pdf_url TEXT,
        status TEXT,
        fetch_date TIMESTAMP,
        published_date TIMESTAMP,
        retry_count INTEGER,
        error_message TEXT,
        updated_at TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS blog_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paper_id INTEGER,
        file_path TEXT,
        version INTEGER,
        quality_score REAL,
        last_updated TIMESTAMP,
        is_published BOOLEAN,
        FOREIGN KEY(paper_id) REFERENCES papers(id)
    )''')
    
    conn.commit()
    conn.close()

def insert_paper(paper: Paper) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''INSERT INTO papers 
            (arxiv_id, title, authors, abstract, pdf_url, status, fetch_date, published_date, retry_count, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (paper.arxiv_id, paper.title, json.dumps(paper.authors), paper.abstract, 
             paper.pdf_url, paper.status, paper.fetch_date, paper.published_date, 
             paper.retry_count, paper.updated_at))
        paper_id = c.lastrowid
        conn.commit()
        return paper_id
    except sqlite3.IntegrityError:
        return -1 # Already exists
    finally:
        conn.close()

def exists_in_database(arxiv_id: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT 1 FROM papers WHERE arxiv_id = ?", (arxiv_id,))
    exists = c.fetchone() is not None
    conn.close()
    return exists

def update_paper_status(paper_id: int, status: str, error: str = None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE papers SET status = ?, error_message = ?, updated_at = ? WHERE id = ?",
              (status, error, datetime.now(), paper_id))
    conn.commit()
    conn.close()
