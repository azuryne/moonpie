"""
LLM factory with provider switching.

Supports OpenAI and Ollama via the same ChatOpenAI client
since Ollama exposes an OpenAI-compatible API.
"""

import logging
from langchain_openai import ChatOpenAI 
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage 
from app.config import settings

logger = logging.getLogger(__name__)

def get_llm(streaming: bool = True) -> ChatOpenAI: 
    """
    Returns LLM based on LLM_PROVIDER in env

    LLM_PROVIDER=openai -> OpenAI API 
    LLM_PROVIDER=ollam -> Local Ollama (llama3, mistral etc)
    """
    provider = settings.LLM_PROVIDER.lower()

    if provider == "ollama": 
        if not settings.OLLAMA_BASE_URL: 
            raise ValueError("OLLAMA_BASE_URL is required when LLM_PROVIDER=ollama")
        
        logger.info(
            f"Using Ollama: model={settings.LLM_MODEL}, base_url={settings.OLLAMA_BASE_URL}"
            f"base_url={settings.OLLAMA_BASE_URL}"
        )
        return ChatOpenAI(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.LLM_MODEL,
            api_key="ollama", 
            streaming=streaming,
        )
    
    if provider == "openai":
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")

        logger.info(f"Using OpenAI: model={settings.LLM_MODEL}")
        return ChatOpenAI(
            model=settings.LLM_MODEL,
            api_key=settings.OPENAI_API_KEY,
            streaming=streaming,
        )

    if provider == "groq":
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is required when LLM_PROVIDER=groq")

        logger.info(f"Using Groq: model={settings.LLM_MODEL}")
        return ChatOpenAI(
                base_url=settings.GROQ_BASE_URL,
                model=settings.LLM_MODEL,
                api_key=settings.GROQ_API_KEY,
                streaming=streaming,
            )

    raise ValueError(
            f"Unknown LLM_PROVIDER: '{provider}'. Use 'openai' or 'ollama'."
        )