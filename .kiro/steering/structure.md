# Project Structure & Organization

## Root Directory Layout

```
├── BACKEND/                 # FastAPI backend service
├── FRONTEND/               # Gradio frontend service  
├── .kiro/                  # Kiro AI assistant configuration
├── docker-compose.yml     # Service orchestration
├── .env / .env.example    # Environment configuration
├── start.sh / start.bat   # Cross-platform startup scripts
├── test-setup.sh/bat      # Testing scripts
└── README.md / SETUP.md   # Documentation
```

## Backend Structure (BACKEND/)

```
BACKEND/
├── api/                    # FastAPI route handlers
├── config/                 # Configuration management
│   └── settings.py        # Pydantic settings classes
├── models/                 # Data models and schemas
│   ├── document.py        # Document-related models
│   └── response.py        # API response models
├── services/               # Business logic layer
│   ├── ocr_service.py     # OCR processing services
│   └── exceptions.py      # Custom exception classes
├── tests/                  # Unit and integration tests
│   ├── test_models.py     # Model validation tests
│   └── test_ocr_service.py # OCR service tests
├── utils/                  # Utility functions
├── content/                # PDF upload storage (created at runtime)
├── index.py               # Main application entry point
├── requirements.txt       # Python dependencies
└── Dockerfile            # Container build instructions
```

## Frontend Structure (FRONTEND/)

```
FRONTEND/
├── components/            # Reusable UI components
├── config/               # Frontend configuration
│   └── settings.py      # Gradio app settings
├── services/             # API communication layer
├── index.py             # Main Gradio application
├── requirements.txt     # Python dependencies
└── Dockerfile          # Container build instructions
```

## Code Organization Patterns

### Backend Patterns
- **Layered Architecture**: API → Services → Models → Utils
- **Dependency Injection**: Settings injected via Pydantic
- **Error Handling**: Custom exceptions in services layer
- **Configuration**: Environment-based settings with validation
- **Testing**: Comprehensive unit tests with mocks and fixtures

### Frontend Patterns
- **Component-Based**: Reusable Gradio components
- **Service Layer**: Abstracted backend communication
- **Configuration**: Environment-aware settings
- **Error Handling**: User-friendly error messages

## File Naming Conventions

- **Python Files**: snake_case (e.g., `ocr_service.py`)
- **Classes**: PascalCase (e.g., `OCRService`, `DocumentChunk`)
- **Functions/Variables**: snake_case (e.g., `extract_text`, `chunk_size`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `DEFAULT_CHUNK_SIZE`)
- **Test Files**: `test_` prefix (e.g., `test_ocr_service.py`)

## Import Organization

Follow PEP 8 import ordering:
1. Standard library imports
2. Third-party imports  
3. Local application imports

Example:
```python
import os
from typing import List

from fastapi import FastAPI
from pydantic import BaseModel

from services.ocr_service import OCRService
from models.document import DocumentChunk
```

## Configuration Management

- **Environment Variables**: Use `.env` files for local development
- **Pydantic Settings**: Centralized configuration with validation
- **Docker Environment**: Override settings in docker-compose.yml
- **Secrets**: Never commit API keys or sensitive data

## Testing Structure

- **Unit Tests**: Test individual functions and classes
- **Integration Tests**: Test service interactions
- **Docker Testing**: Run tests inside containers for consistency
- **Test Data**: Use fixtures and mocks for reproducible tests