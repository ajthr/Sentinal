import os
from langchain_google_genai import ChatGoogleGenerativeAI
from src.core.config import settings, prompts
from src.rag.retriever import retrieve_context
from src.utils import logger

log = logger.get_logger(__name__)

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=settings.llm.get('chat_model', settings.llm['model']),
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.3 # Lower temperature for more grounded answers
)

async def chat_with_bot(message: str, history: list = None) -> str:
    """
    Process a user message and return a grounded response from the bot.
    """
    if history is None:
        history = []
        
    log.info(f"Processing chat message: {message}")
    
    # 1. Retrieve RAG context
    # We query assuming the message is the query. 
    # In a more advanced system, we might summarize history first.
    context = retrieve_context(paper_id=None, query=message)  # paper_id=None to search all papers
    
    # 2. Format Prompt
    prompt_tpl = prompts['chat_rag']['user']
    formatted_prompt = prompt_tpl.format(
        question=message,
        context=context if context else "No relevant context found."
    )
    
    # 3. Construct Message Chain
    messages = [
        ("system", prompts['chat_rag']['system'])
    ]
    
    # Add history (simplified)
    # Be careful with context window limits in production
    for msg in history[-10:]: # Keep last 10 messages
        if msg.get('send_by') == 'user':
            messages.append(("human", msg.get('message')))
        else:
            messages.append(("ai", msg.get('message')))
            
    # Add current turn
    messages.append(("human", formatted_prompt))
    
    # 4. Generate Response
    response = await llm.ainvoke(messages)
    
    return response.content

def get_history() -> list:
    # Placeholder for getting history if persistent storage is implemented
    return []
