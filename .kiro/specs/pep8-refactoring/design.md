# Design Document: PEP 8 Refactoring

## Overview

This design outlines the comprehensive refactoring of the existing Python codebase to achieve full PEP 8 compliance while implementing modular architecture, object-oriented principles, complete type annotations, and Google-style documentation. The refactoring will transform the current monolithic structure into a well-organized, maintainable, and professionally documented codebase.

## Architecture

### Current Architecture Issues
- Monolithic structure with all functionality in single files
- Missing type annotations
- Inconsistent naming conventions
- Poor import organization
- Lack of proper documentation
- Mixed responsibilities within functions
- Global state management

### Target Architecture

```
BACKEND/
├── __init__.py
├── main.py                 # FastAPI app entry point
├── config/
│   ├── __init__.py
│   └── settings.py         # Configuration management
├── models/
│   ├── __init__.py
│   ├── document.py         # Document data models
│   └── response.py         # API response models
├── services/
│   ├── __init__.py
│   ├── ocr_service.py      # OCR processing service
│   ├── rag_service.py      # RAG functionality service
│   └── llm_service.py      # LLM integration service
├── api/
│   ├── __init__.py
│   └── endpoints.py        # API route handlers
└── utils/
    ├── __init__.py
    └── text_processing.py  # Text utility functions

FRONTEND/
├── __init__.py
├── main.py                 # Gradio app entry point
├── components/
│   ├── __init__.py
│   ├── pdf_uploader.py     # PDF upload component
│   └── chat_interface.py   # Chat interface component
├── services/
│   ├── __init__.py
│   └── backend_client.py   # Backend API client
└── config/
    ├── __init__.py
    └── settings.py         # Frontend configuration
```

## Components and Interfaces

### Backend Components

#### 1. Configuration Management (`config/settings.py`)
```python
from typing import Optional
from pydantic import BaseSettings

class Settings(BaseSettings):
    """Application configuration settings."""
    
    groq_api_key: str
    tesseract_cmd: Optional[str] = None
    port: int = 8080
    backend_url: str = "http://localhost:8080"
    
    class Config:
        env_file = ".env"
```

#### 2. OCR Service (`services/ocr_service.py`)
```python
from abc import ABC, abstractmethod
from typing import List, Protocol
from PIL import Image

class OCRProcessor(Protocol):
    """Protocol for OCR processing implementations."""
    
    def extract_text_from_image(self, image: Image.Image) -> str:
        """Extract text from a PIL Image."""
        ...

class OCRService:
    """Service for handling OCR operations on PDF documents."""
    
    def __init__(self, tesseract_processor: OCRProcessor, 
                 easyocr_processor: OCRProcessor) -> None:
        """Initialize OCR service with processors."""
        ...
    
    def extract_text_from_pdf(self, pdf_path: str, 
                             method: str = "tesseract") -> str:
        """Extract text from PDF using specified OCR method."""
        ...
```

#### 3. RAG Service (`services/rag_service.py`)
```python
from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer

class RAGService:
    """Service for Retrieval-Augmented Generation operations."""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2') -> None:
        """Initialize RAG service with embedding model."""
        ...
    
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create embeddings for a list of texts."""
        ...
    
    def search_similar_chunks(self, query: str, k: int = 3) -> List[str]:
        """Search for similar text chunks based on query."""
        ...
```

#### 4. LLM Service (`services/llm_service.py`)
```python
from typing import List, Dict, Any
from groq import Groq

class LLMService:
    """Service for Large Language Model interactions."""
    
    def __init__(self, api_key: str, model: str = "llama-3.1-8b-instant") -> None:
        """Initialize LLM service with API credentials."""
        ...
    
    def generate_response(self, prompt: str, context: str, 
                         temperature: float = 0.5) -> str:
        """Generate response using LLM with given context."""
        ...
```

### Frontend Components

#### 1. Backend Client (`services/backend_client.py`)
```python
from typing import Optional, List, Tuple
import requests

class BackendClient:
    """Client for communicating with the backend API."""
    
    def __init__(self, base_url: str, timeout: int = 120) -> None:
        """Initialize backend client with configuration."""
        ...
    
    def upload_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Upload PDF file to backend for processing."""
        ...
    
    def send_chat_message(self, message: str) -> str:
        """Send chat message to backend and return response."""
        ...
```

#### 2. Chat Interface (`components/chat_interface.py`)
```python
from typing import List, Tuple, Optional
import gradio as gr

class ChatInterface:
    """Gradio-based chat interface component."""
    
    def __init__(self, backend_client: BackendClient) -> None:
        """Initialize chat interface with backend client."""
        ...
    
    def create_interface(self) -> gr.Blocks:
        """Create and configure the Gradio interface."""
        ...
```

## Data Models

### Document Models (`models/document.py`)
```python
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

class DocumentChunk(BaseModel):
    """Represents a chunk of text from a document."""
    
    content: str
    chunk_id: int
    document_id: str
    embedding: Optional[List[float]] = None

class ProcessedDocument(BaseModel):
    """Represents a processed PDF document."""
    
    filename: str
    content: str
    chunks: List[DocumentChunk]
    processed_at: datetime
    ocr_method: str
```

### API Response Models (`models/response.py`)
```python
from pydantic import BaseModel
from typing import Optional

class UploadResponse(BaseModel):
    """Response model for PDF upload endpoint."""
    
    status: str
    filename: str
    message: Optional[str] = None

class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    
    response: str
    context_used: Optional[str] = None
```

## Error Handling

### Exception Hierarchy
```python
class PDFChatException(Exception):
    """Base exception for PDF chat application."""
    pass

class OCRException(PDFChatException):
    """Exception raised during OCR processing."""
    pass

class RAGException(PDFChatException):
    """Exception raised during RAG operations."""
    pass

class LLMException(PDFChatException):
    """Exception raised during LLM interactions."""
    pass
```

### Error Handling Strategy
- Use specific exception types for different error categories
- Implement proper logging with structured messages
- Return user-friendly error messages in API responses
- Maintain error context for debugging purposes

## Testing Strategy

### Unit Testing
- Test individual service methods with mocked dependencies
- Test data model validation and serialization
- Test utility functions with various input scenarios
- Use pytest fixtures for common test data

### Integration Testing
- Test API endpoints with real backend services
- Test OCR processing with sample PDF files
- Test RAG functionality with known document sets
- Test LLM integration with mock responses

### Code Quality Tools
- Use `black` for code formatting
- Use `isort` for import sorting
- Use `flake8` for PEP 8 compliance checking
- Use `mypy` for type checking
- Use `pylint` for additional code quality checks

## Implementation Approach

### Phase 1: Backend Refactoring
1. Create modular directory structure
2. Extract configuration management
3. Implement service classes with proper interfaces
4. Add comprehensive type annotations
5. Add Google-style docstrings
6. Implement proper error handling

### Phase 2: Frontend Refactoring
1. Create component-based structure
2. Extract backend client functionality
3. Implement proper error handling
4. Add type annotations and docstrings
5. Improve user interface organization

### Phase 3: Documentation and Validation
1. Create architecture documentation
2. Add comprehensive docstrings with examples
3. Run code quality tools and fix issues
4. Validate PEP 8 compliance
5. Test functionality preservation

## Design Decisions and Rationale

### Service-Oriented Architecture
- **Decision**: Separate OCR, RAG, and LLM functionality into distinct services
- **Rationale**: Improves testability, maintainability, and allows for easier swapping of implementations

### Protocol-Based Interfaces
- **Decision**: Use Python protocols for defining service interfaces
- **Rationale**: Provides type safety while maintaining flexibility for different implementations

### Pydantic Models
- **Decision**: Use Pydantic for data validation and serialization
- **Rationale**: Provides automatic validation, serialization, and integrates well with FastAPI

### Dependency Injection
- **Decision**: Use constructor injection for service dependencies
- **Rationale**: Improves testability and makes dependencies explicit

### Configuration Management
- **Decision**: Use Pydantic BaseSettings for configuration
- **Rationale**: Provides type-safe configuration with automatic environment variable loading