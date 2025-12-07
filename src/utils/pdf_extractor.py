import pdfplumber
from src.utils import logger

log = logger.get_logger(__name__)

def extract_text(pdf_path: str) -> str:
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    except Exception as e:
        log.error(f"PDF extraction failed for {pdf_path}: {e}")
        return ""
