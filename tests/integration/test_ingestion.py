import pytest
from src.modules.researcher import search_arxiv
from src.core.database import exists_in_database
from unittest.mock import MagicMock
from datetime import datetime

# Reuse fixture provided by other test files via conftest if available, 
# or redefine here for isolation.
@pytest.fixture
def managed_db(mocker, tmp_path):
    db_path = str(tmp_path / "integration_fixed.db")
    mocker.patch("src.core.database.DB_PATH", db_path)
    from src.core.database import init_database
    init_database()
    return db_path

def test_researcher_fetch_flow(mocker, managed_db):
    # Mock settings
    mocker.patch("src.modules.researcher.settings.arxiv", {'max_results_per_run': 1})
    mocker.patch("src.modules.researcher.keywords", {'primary_keywords': ['test']})
    
    # Mock arxiv.Search result
    mock_result = MagicMock()
    mock_result.get_short_id.return_value = "1234.5678"
    mock_result.title = "Integration Test Paper"
    mock_result.authors = [MagicMock(name="Author")]
    mock_result.authors[0].name = "Test Author"
    mock_result.summary = "Abstract"
    mock_result.pdf_url = "http://pdf"
    mock_result.published = datetime.now()
    
    mock_client = MagicMock()
    mock_client.results.return_value = [mock_result]
    
    mocker.patch("src.modules.researcher.arxiv.Client", return_value=mock_client)
    mocker.patch("src.modules.researcher.arxiv.Search")
    
    # Run Search
    papers = search_arxiv()
    
    assert len(papers) == 1
    assert papers[0].arxiv_id == "1234.5678"
    
    # Verify in DB
    assert exists_in_database("1234.5678")
