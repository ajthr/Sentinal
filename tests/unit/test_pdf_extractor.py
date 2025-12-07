import pytest
from src.utils.pdf_extractor import extract_text
from unittest.mock import MagicMock

def test_extract_text_success(mocker, sample_pdf_path):
    # Mock pdfplumber
    mock_pdf = MagicMock()
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Extracted text content"
    mock_pdf.pages = [mock_page]
    mock_pdf.__enter__.return_value = mock_pdf
    
    mocker.patch("pdfplumber.open", return_value=mock_pdf)
    
    text = extract_text(sample_pdf_path)
    assert text == "Extracted text content"

def test_extract_text_multiple_pages(mocker, sample_pdf_path):
    mock_pdf = MagicMock()
    p1 = MagicMock()
    p1.extract_text.return_value = "Page 1 "
    p2 = MagicMock()
    p2.extract_text.return_value = "Page 2"
    
    mock_pdf.pages = [p1, p2]
    mock_pdf.__enter__.return_value = mock_pdf
    
    mocker.patch("pdfplumber.open", return_value=mock_pdf)
    
    text = extract_text(sample_pdf_path)
    assert text == "Page 1 Page 2"

def test_extract_text_failure(mocker, sample_pdf_path):
    mocker.patch("pdfplumber.open", side_effect=Exception("File corrupted"))
    
    # Needs to handle exception and log error, returning empty string
    mock_logger = mocker.patch("src.utils.logger.get_logger")
    
    text = extract_text(sample_pdf_path)
    assert text == ""
