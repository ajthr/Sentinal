import pytest
from src.utils.quality_check import review_node
from src.core.models import ResearchState, Paper
from unittest.mock import MagicMock
from datetime import datetime

@pytest.fixture
def mock_state():
    paper = Paper(
        arxiv_id="1234.5678",
        title="Test Paper",
        authors=["Author A"],
        abstract="Test abstract",
        pdf_url="http://test.url",
        published_date=datetime.now()
    )
    return ResearchState(
        paper=paper,
        blog_content="This is a generated blog post."
    )

def test_review_node_success(mocker, mock_state):
    # Mock LLM response
    mock_response = MagicMock()
    mock_response.content = '```json\n{"decision": "publish", "score": 90, "issues": []}\n```'
    
    mock_llm = MagicMock()
    mock_llm.invoke.return_value = mock_response
    
    mocker.patch("src.utils.quality_check.llm", mock_llm)
    
    # Mock prompts
    mocker.patch("src.utils.quality_check.prompts", {
        'quality_assessment': {
            'user': "User prompt {generated_content}",
            'system': "System prompt"
        }
    })
    
    new_state = review_node(mock_state)
    
    assert new_state.quality_report is not None
    assert new_state.quality_report['score'] == 90
    assert new_state.quality_report['decision'] == "publish"

def test_review_node_parse_failure(mocker, mock_state):
    # Mock LLM response with bad JSON
    mock_response = MagicMock()
    mock_response.content = 'Not a JSON'
    
    mock_llm = MagicMock()
    mock_llm.invoke.return_value = mock_response
    
    mocker.patch("src.utils.quality_check.llm", mock_llm)
    # Mock prompts
    mocker.patch("src.utils.quality_check.prompts", {
        'quality_assessment': {
            'user': "User prompt",
            'system': "System prompt"
        }
    })
    
    new_state = review_node(mock_state)
    
    # Should use fallback
    assert new_state.quality_report is not None
    assert new_state.quality_report['score'] == 80
    assert new_state.quality_report['decision'] == "publish"
