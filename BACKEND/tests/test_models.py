"""Unit tests for data models.

This module contains tests for the Pydantic models used in the
PDF chat application, including document and response models.
"""

import pytest
from datetime import datetime
from typing import List

from pydantic import ValidationError

from models.document import DocumentChunk, ProcessedDocument
from models.response import ChatResponse, ErrorResponse, UploadResponse


class TestDocumentChunk:
    """Test cases for DocumentChunk model."""
    
    def test_valid_document_chunk(self):
        """Test creating a valid DocumentChunk."""
        chunk = DocumentChunk(
            content="This is a test chunk of text.",
            chunk_id=1,
            document_id="doc_123"
        )
        
        assert chunk.content == "This is a test chunk of text."
        assert chunk.chunk_id == 1
        assert chunk.document_id == "doc_123"
        assert chunk.embedding is None
    
    def test_document_chunk_with_embedding(self):
        """Test DocumentChunk with embedding vector."""
        embedding = [0.1, 0.2, 0.3, 0.4, 0.5]
        chunk = DocumentChunk(
            content="Text with embedding",
            chunk_id=0,
            document_id="doc_456",
            embedding=embedding
        )
        
        assert chunk.embedding == embedding
    
    def test_content_validation_empty(self):
        """Test that empty content raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            DocumentChunk(
                content="",
                chunk_id=1,
                document_id="doc_123"
            )
        
        assert "String should have at least 1 character" in str(exc_info.value)
    
    def test_content_validation_whitespace_only(self):
        """Test that whitespace-only content raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            DocumentChunk(
                content="   \n\t  ",
                chunk_id=1,
                document_id="doc_123"
            )
        
        assert "Content cannot be empty or only whitespace" in str(exc_info.value)
    
    def test_content_strips_whitespace(self):
        """Test that content whitespace is stripped."""
        chunk = DocumentChunk(
            content="  Test content  \n",
            chunk_id=1,
            document_id="doc_123"
        )
        
        assert chunk.content == "Test content"
    
    def test_negative_chunk_id(self):
        """Test that negative chunk_id raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            DocumentChunk(
                content="Test content",
                chunk_id=-1,
                document_id="doc_123"
            )
        
        assert "Input should be greater than or equal to 0" in str(exc_info.value)
    
    def test_empty_document_id(self):
        """Test that empty document_id raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            DocumentChunk(
                content="Test content",
                chunk_id=1,
                document_id=""
            )
        
        assert "String should have at least 1 character" in str(exc_info.value)
    
    def test_empty_embedding_validation(self):
        """Test that empty embedding list raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            DocumentChunk(
                content="Test content",
                chunk_id=1,
                document_id="doc_123",
                embedding=[]
            )
        
        assert "Embedding cannot be empty if provided" in str(exc_info.value)
    
    def test_invalid_embedding_values(self):
        """Test that non-numeric embedding values raise ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            DocumentChunk(
                content="Test content",
                chunk_id=1,
                document_id="doc_123",
                embedding=[0.1, "invalid", 0.3]
            )
        
        assert "Input should be a valid number" in str(exc_info.value)


class TestProcessedDocument:
    """Test cases for ProcessedDocument model."""
    
    def test_valid_processed_document(self):
        """Test creating a valid ProcessedDocument."""
        now = datetime.now()
        doc = ProcessedDocument(
            filename="test.pdf",
            content="This is the full document content.",
            processed_at=now,
            ocr_method="tesseract"
        )
        
        assert doc.filename == "test.pdf"
        assert doc.content == "This is the full document content."
        assert doc.chunks == []
        assert doc.processed_at == now
        assert doc.ocr_method == "tesseract"
    
    def test_processed_document_with_chunks(self):
        """Test ProcessedDocument with chunks."""
        chunks = [
            DocumentChunk(
                content="First chunk",
                chunk_id=0,
                document_id="doc_123"
            ),
            DocumentChunk(
                content="Second chunk",
                chunk_id=1,
                document_id="doc_123"
            )
        ]
        
        doc = ProcessedDocument(
            filename="test.pdf",
            content="First chunk Second chunk",
            chunks=chunks,
            processed_at=datetime.now(),
            ocr_method="easyocr"
        )
        
        assert len(doc.chunks) == 2
        assert doc.chunks[0].content == "First chunk"
        assert doc.chunks[1].content == "Second chunk"
    
    def test_filename_validation_no_pdf_extension(self):
        """Test that filename without .pdf extension raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ProcessedDocument(
                filename="test.txt",
                content="Content",
                processed_at=datetime.now(),
                ocr_method="tesseract"
            )
        
        assert "Filename must end with .pdf extension" in str(exc_info.value)
    
    def test_filename_validation_empty(self):
        """Test that empty filename raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ProcessedDocument(
                filename="",
                content="Content",
                processed_at=datetime.now(),
                ocr_method="tesseract"
            )
        
        assert "String should have at least 1 character" in str(exc_info.value)
    
    def test_content_validation_empty(self):
        """Test that empty content raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ProcessedDocument(
                filename="test.pdf",
                content="",
                processed_at=datetime.now(),
                ocr_method="tesseract"
            )
        
        assert "String should have at least 1 character" in str(exc_info.value)
    
    def test_invalid_ocr_method(self):
        """Test that invalid OCR method raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ProcessedDocument(
                filename="test.pdf",
                content="Content",
                processed_at=datetime.now(),
                ocr_method="invalid_method"
            )
        
        assert "String should match pattern" in str(exc_info.value)
    
    def test_chunks_validation_inconsistent_document_ids(self):
        """Test that chunks with different document_ids raise ValidationError."""
        chunks = [
            DocumentChunk(
                content="First chunk",
                chunk_id=0,
                document_id="doc_123"
            ),
            DocumentChunk(
                content="Second chunk",
                chunk_id=1,
                document_id="doc_456"  # Different document_id
            )
        ]
        
        with pytest.raises(ValidationError) as exc_info:
            ProcessedDocument(
                filename="test.pdf",
                content="Content",
                chunks=chunks,
                processed_at=datetime.now(),
                ocr_method="tesseract"
            )
        
        assert "All chunks must belong to the same document" in str(exc_info.value)


class TestUploadResponse:
    """Test cases for UploadResponse model."""
    
    def test_valid_success_response(self):
        """Test creating a valid success UploadResponse."""
        response = UploadResponse(
            status="success",
            filename="test.pdf",
            message="File uploaded successfully"
        )
        
        assert response.status == "success"
        assert response.filename == "test.pdf"
        assert response.message == "File uploaded successfully"
    
    def test_valid_error_response(self):
        """Test creating a valid error UploadResponse."""
        response = UploadResponse(
            status="error",
            filename="invalid.txt",
            message="Invalid file format"
        )
        
        assert response.status == "error"
        assert response.filename == "invalid.txt"
        assert response.message == "Invalid file format"
    
    def test_response_without_message(self):
        """Test UploadResponse without optional message."""
        response = UploadResponse(
            status="success",
            filename="test.pdf"
        )
        
        assert response.message is None
    
    def test_invalid_status(self):
        """Test that invalid status raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            UploadResponse(
                status="invalid_status",
                filename="test.pdf"
            )
        
        assert "String should match pattern" in str(exc_info.value)
    
    def test_empty_filename(self):
        """Test that empty filename raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            UploadResponse(
                status="success",
                filename=""
            )
        
        assert "String should have at least 1 character" in str(exc_info.value)


class TestChatResponse:
    """Test cases for ChatResponse model."""
    
    def test_valid_chat_response(self):
        """Test creating a valid ChatResponse."""
        response = ChatResponse(
            response="This is the AI response.",
            context_used="Context from document"
        )
        
        assert response.response == "This is the AI response."
        assert response.context_used == "Context from document"
    
    def test_chat_response_without_context(self):
        """Test ChatResponse without optional context."""
        response = ChatResponse(
            response="This is the AI response."
        )
        
        assert response.context_used is None
    
    def test_empty_response(self):
        """Test that empty response raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ChatResponse(response="")
        
        assert "String should have at least 1 character" in str(exc_info.value)
    
    def test_empty_context_used(self):
        """Test that empty context_used raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ChatResponse(
                response="Valid response",
                context_used=""
            )
        
        assert "Context cannot be empty or only whitespace if provided" in str(exc_info.value)
    
    def test_whitespace_stripping(self):
        """Test that response and context whitespace is stripped."""
        response = ChatResponse(
            response="  Response with whitespace  \n",
            context_used="  Context with whitespace  \t"
        )
        
        assert response.response == "Response with whitespace"
        assert response.context_used == "Context with whitespace"


class TestErrorResponse:
    """Test cases for ErrorResponse model."""
    
    def test_valid_error_response(self):
        """Test creating a valid ErrorResponse."""
        error = ErrorResponse(
            error="ValidationError",
            message="Invalid input provided",
            details="Field 'name' is required"
        )
        
        assert error.error == "ValidationError"
        assert error.message == "Invalid input provided"
        assert error.details == "Field 'name' is required"
    
    def test_error_response_without_details(self):
        """Test ErrorResponse without optional details."""
        error = ErrorResponse(
            error="ProcessingError",
            message="Failed to process request"
        )
        
        assert error.details is None
    
    def test_empty_error_type(self):
        """Test that empty error type raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ErrorResponse(
                error="",
                message="Some message"
            )
        
        assert "String should have at least 1 character" in str(exc_info.value)
    
    def test_empty_message(self):
        """Test that empty message raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            ErrorResponse(
                error="SomeError",
                message=""
            )
        
        assert "String should have at least 1 character" in str(exc_info.value)
    
    def test_whitespace_stripping(self):
        """Test that error fields strip whitespace."""
        error = ErrorResponse(
            error="  ValidationError  ",
            message="  Invalid input  \n"
        )
        
        assert error.error == "ValidationError"
        assert error.message == "Invalid input"