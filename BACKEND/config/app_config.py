"""
Application Configuration.
Centralized configuration management for the PDF Chat Backend.
"""

import os
from typing import Optional
from dataclasses import dataclass


@dataclass
class RAGConfig:
    """Configuration for RAG service."""
    model_name: str = 'all-MiniLM-L6-v2'
    chunk_size: int = 500
    similarity_threshold: float = 1.5
    max_search_results: int = 5


@dataclass
class AIConfig:
    """Configuration for AI service."""
    model_name: str = "llama-3.1-8b-instant"
    temperature: float = 0.1
    max_tokens: Optional[int] = None
    api_key_env_var: str = "GROQ_API_KEY"


@dataclass
class DocumentConfig:
    """Configuration for document service."""
    content_dir: str = "./content"
    allowed_extensions: tuple = ('.pdf',)
    default_ocr_method: str = "tesseract"
    ocr_languages: list = None
    
    def __post_init__(self):
        if self.ocr_languages is None:
            self.ocr_languages = ['es']


@dataclass
class AppConfig:
    """Main application configuration."""
    # Server settings
    host: str = "0.0.0.0"
    port: int = 8080
    debug: bool = False
    
    # Service configurations
    rag: RAGConfig = None
    ai: AIConfig = None
    document: DocumentConfig = None
    
    # Logging
    log_level: str = "INFO"
    
    def __post_init__(self):
        if self.rag is None:
            self.rag = RAGConfig()
        if self.ai is None:
            self.ai = AIConfig()
        if self.document is None:
            self.document = DocumentConfig()
        
        # Override with environment variables
        self.port = int(os.getenv("PORT", self.port))
        self.debug = os.getenv("DEBUG", "false").lower() == "true"
        self.log_level = os.getenv("LOG_LEVEL", self.log_level)
        
        # RAG overrides
        self.rag.model_name = os.getenv("RAG_MODEL_NAME", self.rag.model_name)
        self.rag.chunk_size = int(os.getenv("RAG_CHUNK_SIZE", self.rag.chunk_size))
        self.rag.similarity_threshold = float(os.getenv("RAG_SIMILARITY_THRESHOLD", self.rag.similarity_threshold))
        
        # AI overrides
        self.ai.model_name = os.getenv("AI_MODEL_NAME", self.ai.model_name)
        self.ai.temperature = float(os.getenv("AI_TEMPERATURE", self.ai.temperature))
        
        # Document overrides
        self.document.content_dir = os.getenv("CONTENT_DIR", self.document.content_dir)
        self.document.default_ocr_method = os.getenv("DEFAULT_OCR_METHOD", self.document.default_ocr_method)


# Global configuration instance
config = AppConfig()


def get_config() -> AppConfig:
    """
    Get the global configuration instance.
    
    Returns:
        AppConfig instance
    """
    return config


def update_config(**kwargs):
    """
    Update configuration values.
    
    Args:
        **kwargs: Configuration values to update
    """
    global config
    for key, value in kwargs.items():
        if hasattr(config, key):
            setattr(config, key, value)


def get_env_info() -> dict:
    """
    Get environment information for debugging.
    
    Returns:
        Dictionary with environment information
    """
    return {
        "port": config.port,
        "debug": config.debug,
        "log_level": config.log_level,
        "content_dir": config.document.content_dir,
        "rag_model": config.rag.model_name,
        "ai_model": config.ai.model_name,
        "ai_temperature": config.ai.temperature,
        "chunk_size": config.rag.chunk_size,
        "similarity_threshold": config.rag.similarity_threshold,
        "groq_api_configured": bool(os.getenv(config.ai.api_key_env_var))
    }