import arxiv
import requests
import os
from src.core.config import settings, keywords
from src.core.models import Paper, ResearchState
from src.core.database import insert_paper, exists_in_database, update_paper_status
from src.utils import logger, pdf_extractor

log = logger.get_logger(__name__)

def search_arxiv():
    client = arxiv.Client()
    search_query = " OR ".join([f'"{k}"' for k in keywords['primary_keywords']])
    
    search = arxiv.Search(
        query=search_query,
        max_results=settings.arxiv['max_results_per_run'],
        sort_by=getattr(arxiv.SortCriterion, "SubmittedDate")
    )

    new_papers = []
    for result in client.results(search):
        if not exists_in_database(result.get_short_id()):
            paper = Paper(
                arxiv_id=result.get_short_id(),
                title=result.title,
                authors=[a.name for a in result.authors],
                abstract=result.summary,
                pdf_url=result.pdf_url,
                published_date=result.published
            )
            pid = insert_paper(paper)
            paper.id = pid
            new_papers.append(paper)
    
    return new_papers

def download_node(state: ResearchState):
    try:
        response = requests.get(state.paper.pdf_url)
        path = f"data/downloads/{state.paper.arxiv_id}.pdf"
        os.makedirs("data/downloads", exist_ok=True)
        with open(path, "wb") as f:
            f.write(response.content)
        state.pdf_path = path
        update_paper_status(state.paper.id, "downloaded")
        return state
    except Exception as e:
        update_paper_status(state.paper.id, "failed", str(e))
        raise e

def extract_node(state: ResearchState):
    text = pdf_extractor.extract_text(state.pdf_path)
    state.extracted_text = text
    return state
    