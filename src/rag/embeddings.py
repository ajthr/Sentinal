from sentence_transformers import SentenceTransformer
from src.core.config import settings

# Using local SentenceTransformers as per spec
model = SentenceTransformer(settings.rag['embedding_model'])

def generate_embedding(text: str):
    return model.encode(text).tolist()
