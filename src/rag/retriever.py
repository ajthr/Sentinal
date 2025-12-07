from src.rag import vector_store

def retrieve_context(paper_id: int, query: str) -> str:
    # Simple semantic search for now
    results = vector_store.query_similar(query)
    
    context = []
    if results['documents']:
        for doc in results['documents'][0]:
            context.append(doc)
            
    return "\n\n".join(context)
