from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "llama3.2"
    embed_model: str = "nomic-embed-text"
    chroma_persist_dir: str = "data/chroma_db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()