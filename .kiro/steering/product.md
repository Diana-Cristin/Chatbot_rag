# Product Overview

## PDF Chat Application

A full-stack application that enables users to upload PDF documents and interact with their content through natural language chat using OCR and AI technologies.

### Core Features

- **PDF Upload & Processing**: Upload PDF files and extract text using OCR (Tesseract + EasyOCR)
- **Intelligent Chat**: Ask questions about PDF content using RAG (Retrieval-Augmented Generation)
- **Multi-language OCR**: Supports Spanish text extraction with fallback options
- **Real-time Processing**: Immediate feedback on upload status and chat responses

### Key Technologies

- **OCR**: Tesseract and EasyOCR for text extraction from PDF images
- **AI**: GROQ API with Llama 3.1 model for intelligent responses
- **RAG**: FAISS vector search with sentence transformers for context retrieval
- **Embeddings**: all-MiniLM-L6-v2 model for semantic text understanding

### User Workflow

1. Upload PDF document via web interface
2. System processes PDF and extracts text using OCR
3. Text is chunked and indexed for semantic search
4. User asks questions about the document content
5. System retrieves relevant context and generates AI responses

### Business Value

Enables users to quickly extract insights from PDF documents without manual reading, making document analysis more efficient and accessible.