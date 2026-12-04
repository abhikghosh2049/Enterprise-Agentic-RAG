from langchain_ollama import ChatOllama, OllamaEmbeddings
from app.core.config import settings


def get_llm(temperature: float = 0.0) -> ChatOllama:
    """Returns a deterministic ChatOllama instance using llama3.2."""
    return ChatOllama(
        model=settings.llm_model,
        base_url=settings.ollama_base_url,
        temperature=temperature,
        validate_model_on_init=True,
    )


def get_embeddings() -> OllamaEmbeddings:
    """Returns local Ollama embeddings for ChromaDB."""
    return OllamaEmbeddings(
        model=settings.embed_model,
        base_url=settings.ollama_base_url,
    )