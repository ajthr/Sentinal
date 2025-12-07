from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

class Paper(BaseModel):
    id: Optional[int] = None
    arxiv_id: str
    title: str
    authors: List[str]
    abstract: str
    pdf_url: str
    status: str = "pending"
    fetch_date: datetime = Field(default_factory=datetime.now)
    published_date: datetime
    retry_count: int = 0
    error_message: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.now)

class BlogPost(BaseModel):
    id: Optional[int] = None
    paper_id: int
    file_path: str
    version: int = 1
    quality_score: float = 0.0
    last_updated: datetime = Field(default_factory=datetime.now)
    is_published: bool = False

class ResearchState(BaseModel):
    """LangGraph State"""
    paper: Paper
    pdf_path: Optional[str] = None
    extracted_text: Optional[str] = None
    chunks: Optional[List[str]] = None
    blog_content: Optional[str] = None
    quality_report: Optional[dict] = None
    current_step: str = "init"
