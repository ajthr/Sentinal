from fastapi import APIRouter, HTTPException, BackgroundTasks

from src.scheduler import jobs
from src.utils import logger
import sqlite3
from src.core.config import settings

router = APIRouter()
log = logger.get_logger(__name__)

from src.core.config import settings
import yaml

@router.get("/health")
async def health_check():
    return {"status": "active", "service": settings.service['name']}

@router.get("/config")
async def get_config():
    """Returns the current raw configuration from file."""
    try:
        with open("config/config.yaml", "r") as f:
            config_data = yaml.safe_load(f)
        return config_data
    except Exception as e:
        log.error(f"Error reading config: {e}")
        raise HTTPException(status_code=500, detail="Could not read configuration")

@router.post("/config")
async def update_config(new_config: dict):
    """Updates the configuration file."""
    try:
        # Validate critical fields if necessary
        with open("config/config.yaml", "w") as f:
            yaml.dump(new_config, f, default_flow_style=False)
        
        # Trigger a hot-reload of settings if possible, or just acknowledge
        # For simplicity, we write to file. The app might need restart for some values.
        return {"status": "success", "message": "Configuration updated. Some changes may require restart."}
    except Exception as e:
        log.error(f"Error writing config: {e}")
        raise HTTPException(status_code=500, detail="Could not write configuration")

@router.get("/papers")
async def list_papers(limit: int = 10, status: str = None):
    # Simple direct DB query for the API
    conn = sqlite3.connect(settings.database['sqlite_path'])
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    query = "SELECT * FROM papers"
    params = []
    
    if status:
        query += " WHERE status = ?"
        params.append(status)
        
    query += " ORDER BY fetch_date DESC LIMIT ?"
    params.append(limit)
    
    c.execute(query, params)
    rows = [dict(row) for row in c.fetchall()]
    conn.close()
    return rows

@router.post("/trigger/research")
async def trigger_research(background_tasks: BackgroundTasks):
    log.info("Manual research trigger received via API")
    background_tasks.add_task(jobs.run_research_pipeline)
    return {"message": "Research pipeline triggered in background"}

# Chat Endpoints

from pydantic import BaseModel
from typing import List, Optional
from src.modules import chat

class ChatMessage(BaseModel):
    send_by: str
    message: str
    Timestamp: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage]

@router.post("/bot/chat")
async def chat_bot(request: ChatRequest):
    # Convert Pydantic models to dicts for the chat module if needed, 
    # or update chat module to accept objects. 
    # For now, converting to list of dicts to match chat.py expectation
    history_dicts = [msg.model_dump() for msg in request.history]
    
    response_text = await chat.chat_with_bot(request.message, history_dicts)
    
    return {"bot_response": response_text}

@router.get("/bot/history")
async def get_chat_history():
    return chat.get_history()
