import pytest
from src.modules.researcher import ArxivResearcher
from src.core.database import exists_in_database
from src.core.models import Paper
from tests.unit.test_database import test_db # Reuse fixture logic or import
from datetime import datetime

# Redefine fixture since it's in another test file (or move to conftest)
# Moving common fixtures to conftest is better practice, but for now specific here
@pytest.fixture
def managed_db(mocker, tmp_path):
    db_path = str(tmp_path / "integration.db")
    mocker.patch("src.core.database.DB_PATH", db_path)
    from src.core.database import init_database
    init_database()
    return db_path

def test_researcher_fetch_flow(mocker, managed_db):
    # Mock arxiv.Search
    mock_result = mocker.MagicMock()
    mock_result.entry_id = "http://arxiv.org/abs/1234.5678"
    mock_result.title = "Integration Test Paper"
    mock_result.authors = [mocker.MagicMock(name="Author")]
    mock_result.authors[0].name = "Test Author"
    mock_result.summary = "Abstract"
    mock_result.pdf_url = "http://pdf"
    mock_result.published = datetime.now()
    
    mock_client = mocker.MagicMock()
    mock_client.results.return_value = [mock_result]
    
    mocker.patch("arxiv.Client", return_value=mock_client)
    mocker.patch("arxiv.Search")
    
    researcher = ArxivResearcher()
    papers = researcher.fetch_recent_papers(categories=["cs.AI"], max_results=1)
    
    assert len(papers) == 1
    assert papers[0].arxiv_id == "1234.5678"
    
    # Process paper (insert to DB)
    researcher.process_paper(papers[0], None) # DB param unused in current impl? uses global?
    # Checking definition of process_paper in researcher.py would clarify
    
    # Verify in DB
    assert exists_in_database("1234.5678")
