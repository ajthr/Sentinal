from src.core.llm import LLMFactory
from langchain_core.language_models import BaseChatModel

def test_get_llm_default(mock_settings, mocker):
    # Mock settings.llm to return gemini
    mock_settings.llm = {'provider': 'gemini', 'model': 'gemini-pro'}
    mocker.patch("src.core.llm.settings", mock_settings)
    
    # Mock ChatGoogleGenerativeAI
    mock_cls = mocker.patch("src.core.llm.ChatGoogleGenerativeAI")
    
    llm = LLMFactory.get_llm()
    assert llm == mock_cls.return_value

def test_get_llm_invalid(mock_settings, mocker):
    mock_settings.llm = {'provider': 'invalid'}
    mocker.patch("src.core.llm.settings", mock_settings)
    
    import pytest
    with pytest.raises(ValueError, match="Unsupported LLM provider"):
        LLMFactory.get_llm()
