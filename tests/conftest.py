import pytest
import os
import sys
from pathlib import Path

# Add src to python path
sys.path.append(str(Path(__file__).parent.parent))

@pytest.fixture
def mock_settings(mocker):
    """Mock the settings object to prevent loading real config files."""
    mock_conf = mocker.patch('src.core.config.settings')
    mock_conf.rag = {'chunk_size': 512, 'chunk_overlap': 50}
    mock_conf.database = {'sqlite_path': ':memory:'}
    return mock_conf

@pytest.fixture
def sample_text():
    return "This is a sample text used for testing chunking and embedding generation. " * 10

@pytest.fixture
def sample_pdf_path(tmp_path):
    pdf = tmp_path / "test.pdf"
    pdf.write_bytes(b"%PDF-1.4 sample content")
    return str(pdf)
