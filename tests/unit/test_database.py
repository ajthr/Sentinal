import pytest
import sqlite3
from src.core.database import init_database, insert_paper, exists_in_database, update_paper_status
from src.core.models import Paper
from datetime import datetime

# Fixture to use in-memory DB is already in conftest via mock_settings?
# No, database.py uses DB_PATH global which comes from settings.database['sqlite_path']
# If we mocked settings in conftest, verify if it affects the module import.
# Since python modules are cached, we might need to patch DB_PATH directly.

@pytest.fixture
def test_db(mocker, tmp_path):
    db_path = str(tmp_path / "test.db")
    mocker.patch("src.core.database.DB_PATH", db_path)
    init_database()
    return db_path

def test_insert_paper(test_db):
    paper = Paper(
        arxiv_id="111.222",
        title="Test",
        authors=["Me"],
        abstract="Desc",
        pdf_url="http://x",
        published_date=datetime.now()
    )
    
    row_url = insert_paper(paper)
    assert row_url > 0
    assert exists_in_database("111.222")

def test_exists_in_database_false(test_db):
    assert not exists_in_database("999.999")

def test_insert_duplicate(test_db):
    paper = Paper(
        arxiv_id="111.222",
        title="Test",
        authors=["Me"],
        abstract="Desc",
        pdf_url="http://x",
        published_date=datetime.now()
    )
    insert_paper(paper)
    row_id = insert_paper(paper) # Second insert
    assert row_id == -1

def test_update_status(test_db):
    paper = Paper(
        arxiv_id="111.222",
        title="Test",
        authors=["Me"],
        abstract="Desc",
        pdf_url="http://x",
        published_date=datetime.now()
    )
    pid = insert_paper(paper)
    
    update_paper_status(pid, "processed", "no error")
    
    conn = sqlite3.connect(test_db)
    c = conn.cursor()
    c.execute("SELECT status, error_message FROM papers WHERE id=?", (pid,))
    row = c.fetchone()
    conn.close()
    
    assert row[0] == "processed"
    assert row[1] == "no error"
