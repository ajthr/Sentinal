import pytest
from unittest.mock import Mock, patch, call
from src.modules import publisher
from src.core.models import ResearchState, Paper

def test_publish_node_git_push():
    """Verify publish_node writes file and calls git push."""
    mock_state = Mock(spec=ResearchState)
    mock_state.paper = Mock(spec=Paper)
    mock_state.paper.arxiv_id = "1234.5678"
    mock_state.blog_content = "# Test Post"
    
    with patch("src.modules.publisher.open", new_callable=Mock) as mock_open:
        with patch("src.modules.publisher.os.makedirs") as mock_makedirs:
            with patch("src.modules.publisher.push_to_github") as mock_push:
                # Mock file context manager
                mock_file = Mock()
                mock_open.return_value.__enter__.return_value = mock_file
                
                publisher.publish_node(mock_state)
                
                # Check file write
                mock_file.write.assert_called_with("# Test Post")
                
                # Check push call
                mock_push.assert_called_with("1234.5678.md")

def test_push_to_github():
    """Verify git operations."""
    with patch("src.modules.publisher.Repo") as MockRepo:
        mock_repo = MockRepo.return_value
        # Mock remotes existence
        mock_repo.remotes = [Mock()] 
        
        publisher.push_to_github("test.md")
        
        mock_repo.index.add.assert_called()
        mock_repo.index.commit.assert_called()
        mock_repo.remote.return_value.push.assert_called()
