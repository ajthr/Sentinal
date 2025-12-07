import chromadb
from src.core.config import settings
from src.rag.embeddings import generate_embedding

client = chromadb.PersistentClient(path=settings.database['chromadb_path'])
collection = client.get_or_create_collection(name="research_papers")

def add_documents(paper_id: int, chunks: list[str]):
    ids = [f"{paper_id}_{i}" for i in range(len(chunks))]
    embeddings = [generate_embedding(c) for c in chunks]
    metadatas = [{"paper_id": paper_id, "chunk_index": i} for i in range(len(chunks))]
    
    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

def query_similar(query_text: str, n_results: int = 5):
    query_emb = generate_embedding(query_text)
    return collection.query(
        query_embeddings=[query_emb],
        n_results=n_results
    )
