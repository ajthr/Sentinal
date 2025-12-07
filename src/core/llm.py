from typing import Optional
import os
from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from src.core.config import settings

class LLMFactory:
    @staticmethod
    def get_llm(provider: Optional[str] = None) -> BaseChatModel:
        provider = provider or settings.llm.get('provider', 'gemini')
        
        if provider == "gemini":
            return ChatGoogleGenerativeAI(
                model=settings.llm['model'],
                google_api_key=os.getenv("GOOGLE_API_KEY"),
                temperature=settings.llm.get('temperature', 0)
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

# Convenience accessor
def get_llm() -> BaseChatModel:
    return LLMFactory.get_llm()
