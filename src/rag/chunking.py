from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.core.config import settings

splitter = RecursiveCharacterTextSplitter(
    chunk_size=settings.rag['chunk_size'],
    chunk_overlap=settings.rag['chunk_overlap']
)

def chunk_text(text: str) -> list[str]:
    return splitter.split_text(text)
