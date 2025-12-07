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

def test_get_llm_openai(mock_settings, mocker):
    mock_settings.llm = {'provider': 'openai'}
    mock_settings.openai = {'model': 'gpt-4', 'api_key': 'sk-test'}
    mocker.patch("src.core.llm.settings", mock_settings)
    
    # Mock ChatOpenAI
    mock_cls = mocker.patch("src.core.llm.ChatOpenAI")
    
    llm = LLMFactory.get_llm()
    
    mock_cls.assert_called_once()
    assert llm == mock_cls.return_value

def test_get_llm_anthropic(mock_settings, mocker):
    mock_settings.llm = {'provider': 'anthropic'}
    mock_settings.anthropic = {'model': 'claude-3', 'api_key': 'sk-ant-test'}
    mocker.patch("src.core.llm.settings", mock_settings)
    
    # Mock ChatAnthropic
    mock_cls = mocker.patch("src.core.llm.ChatAnthropic")
    
    llm = LLMFactory.get_llm()
    
    mock_cls.assert_called_once()
    assert llm == mock_cls.return_value

def test_get_llm_ollama(mock_settings, mocker):
    mock_settings.llm = {'provider': 'ollama'}
    mock_settings.ollama = {'model': 'llama3', 'base_url': 'http://localhost:11434'}
    mocker.patch("src.core.llm.settings", mock_settings)
    
    # Mock ChatOllama
    mock_cls = mocker.patch("src.core.llm.ChatOllama")
    
    llm = LLMFactory.get_llm()
    
    mock_cls.assert_called_once()
    assert llm == mock_cls.return_value

def test_get_llm_invalid(mock_settings, mocker):
    mock_settings.llm = {'provider': 'invalid'}
    mocker.patch("src.core.llm.settings", mock_settings)
    
    import pytest
    with pytest.raises(ValueError, match="Unsupported LLM provider"):
        LLMFactory.get_llm()
