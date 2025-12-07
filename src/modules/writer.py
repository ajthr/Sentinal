import os
from langchain_google_genai import ChatGoogleGenerativeAI
from src.core.config import settings, prompts
from src.core.models import ResearchState
from src.rag.retriever import retrieve_context
from src.utils import logger

log = logger.get_logger(__name__)

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=settings.llm['model'],
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=settings.llm['temperature']
)

def generate_node(state: ResearchState):
    log.info(f"Generating blog for {state.paper.title}")
    
    context = retrieve_context(state.paper.id, query=state.paper.title)
    
    prompt_tpl = prompts['blog_generation']['user']
    formatted_prompt = prompt_tpl.format(
        title=state.paper.title,
        authors=", ".join(state.paper.authors),
        abstract=state.paper.abstract,
        arxiv_id=state.paper.arxiv_id,
        publish_date=state.paper.published_date,
        retrieved_context=context
    )
    
    messages = [
        ("system", prompts['blog_generation']['system']),
        ("human", formatted_prompt)
    ]
    
    response = llm.invoke(messages)
    content = response.content
    
    # Add Hugo Frontmatter
    final_content = add_frontmatter(content, state.paper)
    state.blog_content = final_content
    return state

def add_frontmatter(content: str, paper) -> str:
    # Remove markdown code fences if LLM added them
    content = content.replace("```markdown", "").replace("```", "")
    
    date_str = paper.published_date.strftime("%Y-%m-%dT%H:%M:%S+00:00")
    frontmatter = f"""+++
title = "{paper.title}"
date = {date_str}
draft = false
tags = ["AI", "Research", "ArXiv"]
authors = {paper.authors}
+++

"""
    return frontmatter + content
