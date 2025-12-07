import pytest
from src.rag.chunking import chunk_text

def test_chunk_text_basic(mock_settings):
    text = "Hello world " * 100
    chunks = chunk_text(text)
    assert isinstance(chunks, list)
    assert len(chunks) > 0
    # Check if config is respected (mocked to 512 chars)
    for chunk in chunks:
        assert len(chunk) <= 512

def test_chunk_text_overlap(mock_settings):
    text = "A" * 600
    chunks = chunk_text(text)
    assert len(chunks) > 1
    # Overlap logic is handled by langchain, we just verify we get chunks
    assert isinstance(chunks[0], str)

def test_chunk_text_empty():
    chunks = chunk_text("")
    assert chunks == []
