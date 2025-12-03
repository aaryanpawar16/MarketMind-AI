from langchain_ollama import ChatOllama
from app.core.config import settings

def get_llm(temperature: float = 0, json_mode: bool = False):
    """
    Factory function to get a configured LLM instance.
    
    Args:
        temperature (float): Creativity (0 = precise, 1 = creative)
        json_mode (bool): If True, forces the model to output JSON (Ollama specific feature)
    
    Returns:
        ChatOllama: A LangChain chat model instance
    """
    fmt = "json" if json_mode else None
    
    llm = ChatOllama(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.LLM_MODEL,
        temperature=temperature,
        format=fmt
    )
    
    return llm

# Create a default instance for general use
default_llm = get_llm()