import pytest
import os
import yaml
from src.core.config import load_config, Settings

def test_load_config_defaults(mocker, tmp_path):
    # Mock CONFIG_DIR
    config_file = tmp_path / "config.yaml"
    config_data = {
        'service': {},
        'scheduler': {},
        'arxiv': {},
        'rag': {},
        'llm': {},
        'cost_control': {},
        'quality': {},
        'github': {'repo_url': 'http://git'},
        'database': {},
        'api': {}
    }
    with open(config_file, "w") as f:
        yaml.dump(config_data, f)
        
    mocker.patch("src.core.config.CONFIG_DIR", tmp_path)
    
    config = load_config()
    assert isinstance(config, Settings)
    assert config.github['repo_url'] == 'http://git'

def test_load_config_env_override(mocker, tmp_path):
    config_file = tmp_path / "config.yaml"
    config_data = {
        'service': {},
        'scheduler': {},
        'arxiv': {},
        'rag': {},
        'llm': {},
        'cost_control': {},
        'quality': {},
        'github': {'repo_url': 'http://git'},
        'database': {},
        'api': {}
    }
    with open(config_file, "w") as f:
        yaml.dump(config_data, f)
    
    mocker.patch("src.core.config.CONFIG_DIR", tmp_path)
    mocker.patch.dict(os.environ, {"GITHUB_REPO_URL": "http://override"})
    
    config = load_config()
    assert config.github['repo_url'] == 'http://override'
