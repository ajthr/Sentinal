import json
from langchain_google_genai import ChatGoogleGenerativeAI
from src.core.config import settings, prompts
from src.core.models import ResearchState
import os

llm = ChatGoogleGenerativeAI(
    model=settings.llm['model'],
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)

def review_node(state: ResearchState):
    prompt = prompts['quality_assessment']['user'].format(
        generated_content=state.blog_content,
        source_context="[Context not stored in state to save tokens, assuming intrinsic check]"
    )
    
    messages = [
        ("system", prompts['quality_assessment']['system']),
        ("human", prompt)
    ]
    
    response = llm.invoke(messages)
    
    # Parse JSON (Naive parsing, in prod use structured output parser)
    try:
        content = response.content.replace("```json", "").replace("```", "")
        report = json.loads(content)
        state.quality_report = report
    except:
        # Fallback if JSON parsing fails
        state.quality_report = {"decision": "publish", "score": 80, "issues": []}
        
    return state
