# Technology Stack & Build System

## Architecture

**Microservices Architecture** with Docker containerization:
- **Backend**: FastAPI (Python) - OCR processing, RAG, and AI chat API
- **Frontend**: Gradio (Python) - Web interface for file upload and chat
- **Orchestration**: Docker Compose for service coordination

## Tech Stack

### Backend (FastAPI)
- **Framework**: FastAPI 0.104.1 with Uvicorn ASGI server
- **OCR**: Tesseract + EasyOCR for text extraction
- **PDF Processing**: PyMuPDF (fitz) for PDF parsing
- **ML/AI**: 
  - Sentence Transformers (all-MiniLM-L6-v2) for embeddings
  - FAISS for vector similarity search
  - GROQ API (Llama 3.1) for chat responses
- **Configuration**: Pydantic BaseSettings for environment management

### Frontend (Gradio)
- **Framework**: Gradio for rapid web UI development
- **HTTP Client**: Requests library for backend communication
- **File Handling**: Multipart form data for PDF uploads

### Infrastructure
- **Containerization**: Docker with multi-stage builds
- **Networking**: Docker bridge network for service communication
- **Storage**: Volume mounts for persistent PDF storage
- **Health Checks**: Built-in health monitoring for services

## Common Commands

### Development Setup
```bash
# Windows
start.bat

# Linux/Mac  
chmod +x start.sh && ./start.sh

# Manual Docker Compose
docker-compose up --build
```

### Testing
```bash
# Windows
test-setup.bat

# Linux/Mac
chmod +x test-setup.sh && ./test-setup.sh

# Run tests inside containers (preferred)
docker-compose exec backend pytest
```

### Service Management
```bash
# Start specific service
docker-compose up backend
docker-compose up frontend

# View logs
docker-compose logs -f [service-name]

# Rebuild after changes
docker-compose up --build [service-name]

# Clean rebuild
docker-compose build --no-cache
```

### Environment Configuration
- Copy `.env.example` to `.env`
- Set `GROQ_API_KEY` for AI functionality
- Optional: Set `TESSERACT_CMD` for custom Tesseract path

## Service Ports
- **Backend API**: http://localhost:8080 (with /docs for Swagger)
- **Frontend UI**: http://localhost:7860
- **Health Check**: http://localhost:8080/health