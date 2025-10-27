# PDF Chat Application

A full-stack application that allows users to upload PDF documents and chat with their content using OCR and AI.

## Architecture

- **Backend**: FastAPI application with OCR capabilities (Tesseract + EasyOCR) and RAG (Retrieval-Augmented Generation)
- **Frontend**: Gradio web interface for file upload and chat

## Prerequisites

- Docker and Docker Compose
- GROQ API key (for AI responses)

## Local Development Setup

1. **Clone the repository and navigate to the project directory**

2. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your GROQ API key:
   ```
   GROQ_API_KEY=your_actual_groq_api_key_here
   ```

3. **Build and run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

4. **Access the applications**:
   - Frontend (Gradio UI): http://localhost:7860
   - Backend API docs: http://localhost:8080/docs

## Usage

1. Open the frontend at http://localhost:7860
2. Upload a PDF file using the file upload component
3. Wait for the "PDF procesado" confirmation
4. Start chatting about the PDF content in the chat interface

## Services

### Backend (Port 8080)
- FastAPI application with OCR and RAG capabilities
- Processes PDF files and extracts text using Tesseract OCR
- Creates vector embeddings for semantic search
- Provides chat API powered by GROQ AI

### Frontend (Port 7860)
- Gradio web interface
- File upload for PDF documents
- Chat interface for interacting with document content

## Development

To run individual services:

```bash
# Backend only
docker-compose up backend

# Frontend only (requires backend to be running)
docker-compose up frontend
```

## Troubleshooting

- Make sure your GROQ API key is correctly set in the `.env` file
- If you encounter OCR issues, the backend includes both Tesseract and EasyOCR for text extraction
- Check the logs with `docker-compose logs [service-name]` for debugging

## Environment Variables

- `GROQ_API_KEY`: Required for AI chat responses
- `PORT`: Override default ports (8080 for backend, 7860 for frontend)
- `BACKEND_URL`: Frontend configuration for backend connection (automatically set in Docker Compose)