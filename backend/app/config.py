"""
SymbioLink Backend — Application Settings
Uses pydantic-settings for typed, validated config loaded from .env
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Firebase
    firebase_service_account_path: str = Field(
        default="./serviceAccountKey.json",
        description="Path to Firebase service account JSON key",
    )
    firebase_project_id: str = Field(
        default="symbiolink-ef050",
        description="Firebase project ID",
    )

    # Ollama
    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_llm_model: str = Field(default="qwen3:4b")
    ollama_embed_model: str = Field(default="bge-small-en:latest")

    # OpenAlex
    openalex_email: str = Field(
        default="",
        description="Email for OpenAlex polite pool (optional but recommended)",
    )
    openalex_base_url: str = Field(default="https://api.openalex.org")
    openalex_max_results: int = Field(default=10)

    # BM25 / retrieval
    bm25_top_k: int = Field(default=10, description="Top BM25 results to keep")
    embed_top_k: int = Field(default=5, description="Top embedding similarity results")

    # Ranking weights (must sum to 1.0 — labelled as MVP heuristic)
    weight_material_compat: float = Field(default=0.30)
    weight_process_compat: float = Field(default=0.25)
    weight_transformation_evidence: float = Field(default=0.20)
    weight_application_evidence: float = Field(default=0.15)
    weight_evidence_quality: float = Field(default=0.10)

    # App
    app_env: str = Field(default="development")
    offline_demo: bool = False
    log_level: str = Field(default="INFO")


# Singleton settings instance
settings = Settings()
