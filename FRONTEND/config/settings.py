"""Frontend configuration settings using Pydantic BaseSettings."""

from pydantic import BaseSettings


class FrontendSettings(BaseSettings):
    """Frontend application configuration settings.
    
    This class handles loading frontend-specific configuration from
    environment variables and provides validation.
    
    Attributes:
        backend_url: URL of the backend API service
        port: Port number for the Gradio frontend server
        title: Title for the Gradio interface
        show_api: Whether to show the Gradio API documentation
        server_name: Server name for Gradio (0.0.0.0 for all interfaces)
        request_timeout: Timeout for backend API requests in seconds
    
    Examples:
        >>> settings = FrontendSettings()
        >>> print(settings.backend_url)
        'http://localhost:8080'
        >>> print(settings.port)
        7860
    """
    
    # Backend connection settings
    backend_url: str = "http://localhost:8080"
    request_timeout: int = 120
    
    # Gradio server settings
    port: int = 7860
    server_name: str = "0.0.0.0"
    show_api: bool = False
    
    # UI settings
    title: str = "Chat sobre tu PDF"
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        env_prefix = "FRONTEND_"


# Global frontend settings instance
frontend_settings = FrontendSettings()