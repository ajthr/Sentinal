import os
import yaml
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

CONFIG_DIR = Path("config")

class Settings(BaseModel):
    service: dict
    scheduler: dict
    arxiv: dict
    rag: dict
    llm: dict
    openai: dict
    anthropic: dict
    ollama: dict
    huggingface: dict
    cost_control: dict
    quality: dict
    github: dict
    database: dict
    api: dict

def load_config() -> Settings:
    config_path = CONFIG_DIR / "config.yaml"
    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)
    
    # Override with ENV vars
    config_data['github']['repo_url'] = os.getenv("GITHUB_REPO_URL", config_data['github']['repo_url'])
    
    return Settings(**config_data)

def load_keywords():
    with open(CONFIG_DIR / "keywords.yaml", "r") as f:
        return yaml.safe_load(f)

def load_prompts():
    with open(CONFIG_DIR / "prompts.yaml", "r") as f:
        return yaml.safe_load(f)

settings = load_config()
keywords = load_keywords()
prompts = load_prompts()
