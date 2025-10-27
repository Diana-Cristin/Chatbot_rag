"""
API Routes.
FastAPI route handlers for the PDF chat application.
"""

import logging
from fastapi import FastAPI, UploadFile, Query, HTTPException
from typing import Dict, Any

from services.document_service import DocumentService
from services.rag_service import RAGService
from services.ai_service import AIService
from services.prompts import MessageBuilder
from config.app_config import get_config

logger = logging.getLogger(__name__)


class APIRoutes:
    """Container for all API routes."""
    
    def __init__(self, app: FastAPI):
        """
        Initialize API routes.
        
        Args:
            app: FastAPI application instance
        """
        self.app = app
        self.config = get_config()
        
        # Initialize services with configuration
        self.document_service = DocumentService(self.config.document.content_dir)
        self.rag_service = RAGService(self.config.rag.model_name)
        self.ai_service = AIService(self.config.ai.model_name, self.config.ai.temperature)
        
        # Register routes
        self._register_routes()
        
        logger.info("API routes initialized with configuration")

    def _register_routes(self):
        """Register all API routes."""
        
        @self.app.on_event("startup")
        async def startup_event():
            """Initialize the application by preloading existing documents."""
            logger.info("Starting PDF Chat Backend...")
            logger.info("Preloading existing documents...")
            try:
                # Preload documents
                doc_infos = self.document_service.preload_existing_documents()
                
                # Create search index if documents were loaded
                if doc_infos:
                    all_texts = self.document_service.get_all_document_texts()
                    if all_texts:
                        self.rag_service.create_index(all_texts)
                        logger.info("Search index created successfully")
                
                logger.info("Application startup completed successfully")
            except Exception as e:
                logger.error(f"Error during startup: {str(e)}")
                # Don't fail startup, just log the error

        @self.app.get("/health")
        async def health_check():
            """Health check endpoint."""
            return {"status": "healthy", "service": "pdf-chat-backend"}

        @self.app.get("/documents")
        async def list_documents():
            """List all processed documents."""
            doc_list = self.document_service.list_documents()
            rag_stats = self.rag_service.get_index_stats()
            
            return {
                **doc_list,
                "index_status": "ready" if rag_stats["index_ready"] else "not_ready",
                "total_chunks": rag_stats["total_chunks"]
            }

        @self.app.post("/upload_pdf")
        async def upload_pdf(file: UploadFile):
            """Upload and process a new PDF document."""
            if not file.filename.lower().endswith('.pdf'):
                raise HTTPException(status_code=400, detail="Only PDF files are allowed")
            
            try:
                # Save uploaded file
                file_content = file.file.read()
                pdf_path = self.document_service.save_uploaded_file(file_content, file.filename)
                
                # Process the PDF
                doc_info = self.document_service.process_and_store_document(pdf_path)
                
                if doc_info.status != "success":
                    raise HTTPException(status_code=500, detail="Failed to process PDF")
                
                # Recreate index with all documents (including existing ones)
                all_texts = self.document_service.get_all_document_texts()
                self.rag_service.update_index(all_texts)
                
                return {
                    "status": "PDF procesado exitosamente",
                    "filename": doc_info.filename,
                    "text_length": doc_info.text_length,
                    "processing_method": doc_info.processing_method,
                    "total_documents": len(all_texts)
                }
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Error processing uploaded PDF {file.filename}: {str(e)}")
                raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

        @self.app.post("/chat")
        async def chat(q: str = Query(...)):
            """Chat with the processed documents with strict relevance filtering."""
            # Validate index availability
            rag_stats = self.rag_service.get_index_stats()
            if not rag_stats["index_ready"]:
                doc_stats = self.document_service.get_stats()
                if doc_stats["total_documents"] == 0:
                    raise HTTPException(
                        status_code=400, 
                        detail="No documents available. Please upload a PDF or ensure documents are preloaded."
                    )
                else:
                    raise HTTPException(
                        status_code=500,
                        detail="Search index not available. Please try again."
                    )
            
            if not q.strip():
                raise HTTPException(status_code=400, detail="Query cannot be empty")
            
            try:
                # Search for relevant context with similarity filtering
                search_result = self.rag_service.search_similar_chunks(
                    q, 
                    k=self.config.rag.max_search_results, 
                    similarity_threshold=self.config.rag.similarity_threshold
                )
                context = self.rag_service.get_context_from_chunks(search_result.chunks)
                
                # Log context quality for debugging
                logger.info(f"Query: {q}")
                logger.info(f"Found {len(search_result.chunks)} relevant chunks")
                logger.info(f"Context length: {len(context)} characters")
                
                # Generate response with enhanced guardrails
                ai_response = self.ai_service.generate_response(q, context)
                
                # Build response with context quality information
                doc_stats = self.document_service.get_stats()
                context_summary = MessageBuilder.build_context_summary(
                    len(search_result.chunks), 
                    doc_stats["total_documents"]
                )
                
                return {
                    "response": ai_response.content,
                    "response_validated": ai_response.is_valid,
                    "model_used": ai_response.model_used,
                    "validation_details": ai_response.validation_details,
                    **context_summary
                }
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Error in chat endpoint: {str(e)}")
                raise HTTPException(status_code=500, detail="Error processing chat request")

        @self.app.get("/context_preview")
        async def context_preview(q: str = Query(...)):
            """Preview the context that would be used for a query without generating a response."""
            rag_stats = self.rag_service.get_index_stats()
            if not rag_stats["index_ready"]:
                raise HTTPException(status_code=400, detail="No search index available")
            
            if not q.strip():
                raise HTTPException(status_code=400, detail="Query cannot be empty")
            
            try:
                search_result = self.rag_service.search_similar_chunks(
                    q, 
                    k=self.config.rag.max_search_results, 
                    similarity_threshold=self.config.rag.similarity_threshold
                )
                
                doc_stats = self.document_service.get_stats()
                
                return {
                    "query": q,
                    "context_chunks": search_result.chunks,
                    "chunk_distances": search_result.distances,
                    "chunks_found": len(search_result.chunks),
                    "total_documents": doc_stats["total_documents"],
                    "context_available": len(search_result.chunks) > 0,
                    "similarity_threshold_used": self.config.rag.similarity_threshold
                }
            except Exception as e:
                logger.error(f"Error in context preview: {str(e)}")
                raise HTTPException(status_code=500, detail="Error retrieving context preview")

        @self.app.get("/service_status")
        async def service_status():
            """Get status of all services."""
            try:
                doc_stats = self.document_service.get_stats()
                rag_stats = self.rag_service.get_index_stats()
                ai_info = self.ai_service.get_service_info()
                
                return {
                    "document_service": {
                        "status": "ready",
                        **doc_stats
                    },
                    "rag_service": {
                        "status": "ready" if rag_stats["index_ready"] else "no_index",
                        **rag_stats
                    },
                    "ai_service": {
                        **ai_info
                    },
                    "overall_status": "ready" if rag_stats["index_ready"] and ai_info["api_configured"] else "not_ready"
                }
            except Exception as e:
                logger.error(f"Error getting service status: {str(e)}")
                raise HTTPException(status_code=500, detail="Error retrieving service status")

        @self.app.post("/test_ai_connection")
        async def test_ai_connection():
            """Test AI service connection."""
            try:
                result = self.ai_service.test_connection()
                return result
            except Exception as e:
                logger.error(f"Error testing AI connection: {str(e)}")
                raise HTTPException(status_code=500, detail="Error testing AI connection")

        @self.app.get("/config")
        async def get_app_config():
            """Get current application configuration."""
            from config.app_config import get_env_info
            try:
                return {
                    "status": "success",
                    "config": get_env_info(),
                    "services_initialized": True
                }
            except Exception as e:
                logger.error(f"Error getting configuration: {str(e)}")
                raise HTTPException(status_code=500, detail="Error retrieving configuration")


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.
    
    Returns:
        Configured FastAPI application
    """
    app = FastAPI(
        title="PDF Chat Backend",
        description="Backend service for PDF document chat with RAG",
        version="1.0.0"
    )
    
    # Initialize routes
    APIRoutes(app)
    
    return app