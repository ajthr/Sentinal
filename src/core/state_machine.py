from langgraph.graph import StateGraph, END
from src.core.models import ResearchState
from src.modules import researcher, writer, publisher
from src.rag import vector_store, chunking, embeddings
from src.utils import logger, quality_check

log = logger.get_logger(__name__)

def define_workflow():
    workflow = StateGraph(ResearchState)
    
    # Add Nodes
    workflow.add_node("download", researcher.download_node)
    workflow.add_node("extract", researcher.extract_node)
    workflow.add_node("chunk_embed", rag_process_node)
    workflow.add_node("generate", writer.generate_node)
    workflow.add_node("review", quality_check.review_node)
    workflow.add_node("publish", publisher.publish_node)
    workflow.add_node("fail", fail_node)

    # Set Entry Point
    workflow.set_entry_point("download")

    # Add Edges
    workflow.add_edge("download", "extract")
    workflow.add_edge("extract", "chunk_embed")
    workflow.add_edge("chunk_embed", "generate")
    workflow.add_edge("generate", "review")
    
    workflow.add_conditional_edges(
        "review",
        quality_gate,
        {
            "approved": "publish",
            "rejected": "fail" 
        }
    )
    
    workflow.add_edge("publish", END)
    workflow.add_edge("fail", END)
    
    return workflow.compile()

def rag_process_node(state: ResearchState):
    try:
        chunks = chunking.chunk_text(state.extracted_text)
        state.chunks = chunks
        vector_store.add_documents(state.paper.id, chunks)
        return state
    except Exception as e:
        log.error(f"RAG process failed: {e}")
        return {"current_step": "failed"}

def fail_node(state: ResearchState):
    log.error(f"Workflow failed for paper {state.paper.arxiv_id}")
    return state

def quality_gate(state: ResearchState):
    if state.quality_report and state.quality_report.get('decision') == 'publish':
        return "approved"
    return "rejected"
