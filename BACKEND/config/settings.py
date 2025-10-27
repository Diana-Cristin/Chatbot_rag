"""Application configuration settings using Pydantic BaseSettings."""

from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application configuration settings.
    
    This class handles loading configuration from environment variables
    and provides validation for required settings.
    
    Attributes:
        groq_api_key: API key for Groq LLM service
        tesseract_cmd: Path to Tesseract OCR executable
        port: Port number for the FastAPI server
        backend_url: URL of the backend service
        content_dir: Directory for storing uploaded files
        chunk_size: Size of text chunks for RAG processing
        embedding_model: Name of the sentence transformer model
        llm_model: Name of the LLM model to use
        temperature: Temperature setting for LLM responses
        max_search_results: Maximum number of search results to return
    
    Examples:
        >>> settings = Settings()
        >>> print(settings.port)
        8080
        >>> print(settings.groq_api_key)
        'your_api_key_here'
    """
    
    # Required settings
    groq_api_key: str
    
    # Optional settings with defaults
    tesseract_cmd: Optional[str] = None
    port: int = 8080
    backend_url: str = "http://localhost:8080"
    content_dir: str = "./content"
    chunk_size: int = 500
    embedding_model: str = "all-MiniLM-L6-v2"
    llm_model: str = "llama-3.1-8b-instant"
    temperature: float = 0.5
    max_search_results: int = 3
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()