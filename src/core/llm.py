from typing import Optional
import os
from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_community.chat_models import ChatOllama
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
        elif provider == "openai":
            return ChatOpenAI(
                model=settings.openai.get('model', 'gpt-3.5-turbo'),
                api_key=settings.openai.get('api_key') or os.getenv("OPENAI_API_KEY"),
                temperature=settings.llm.get('temperature', 0)
            )
        elif provider == "anthropic":
            return ChatAnthropic(
                model_name=settings.anthropic.get('model', 'claude-3-opus-20240229'),
                anthropic_api_key=settings.anthropic.get('api_key') or os.getenv("ANTHROPIC_API_KEY"),
                temperature=settings.llm.get('temperature', 0)
            )
        elif provider == "ollama":
            return ChatOllama(
                model=settings.ollama.get('model', 'llama3'),
                base_url=settings.ollama.get('base_url', 'http://localhost:11434'),
                temperature=settings.llm.get('temperature', 0)
            )
        elif provider == "huggingface":
            from langchain_community.llms import HuggingFaceEndpoint
            from langchain_community.chat_models import ChatHuggingFace
            
            llm = HuggingFaceEndpoint(
                repo_id=settings.huggingface.get('repo_id', 'mistralai/Mistral-7B-Instruct-v0.2'),
                huggingfacehub_api_token=settings.huggingface.get('api_key') or os.getenv("HUGGINGFACEHUB_API_TOKEN"),
                temperature=settings.llm.get('temperature', 0.1)
            )
            return ChatHuggingFace(llm=llm)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

# Convenience accessor
def get_llm() -> BaseChatModel:
    return LLMFactory.get_llm()
