from src.modules import researcher
from src.core.state_machine import define_workflow
from src.utils import logger

log = logger.get_logger(__name__)

def run_research_pipeline():
    log.info("Starting scheduled research pipeline")
    
    # 1. Discover
    new_papers = researcher.search_arxiv()
    
    if not new_papers:
        log.info("No new papers found.")
        return

    # 2. Process each paper through LangGraph
    workflow = define_workflow()
    
    for paper in new_papers:
        log.info(f"Processing paper: {paper.arxiv_id}")
        initial_state = {"paper": paper}
        workflow.invoke(initial_state)
