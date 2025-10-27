"""API response models for the PDF chat application.

This module contains Pydantic models for API responses used in the
FastAPI endpoints for PDF upload and chat functionality.
"""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UploadResponse(BaseModel):
    """Response model for PDF upload endpoint.
    
    This model represents the response returned when a PDF file is
    successfully uploaded and processed by the backend service.
    
    Attributes:
        status: Status of the upload operation ('success' or 'error').
        filename: Name of the uploaded file.
        message: Optional message providing additional information.
        
    Examples:
        >>> response = UploadResponse(
        ...     status="success",
        ...     filename="document.pdf",
        ...     message="PDF processed successfully"
        ... )
        >>> response.status
        'success'
        >>> response.filename
        'document.pdf'
        
        >>> error_response = UploadResponse(
        ...     status="error",
        ...     filename="invalid.txt",
        ...     message="Invalid file format"
        ... )
        >>> error_response.status
        'error'
    """
    
    status: str = Field(
        ...,
        description="Status of the upload operation",
        pattern=r'^(success|error)$'
    )
    filename: str = Field(
        ...,
        description="Name of the uploaded file",
        min_length=1,
        max_length=255
    )
    message: Optional[str] = Field(
        None,
        description="Optional message providing additional information",
        max_length=500
    )
    
    @field_validator('filename')
    @classmethod
    def validate_filename(cls, v: str) -> str:
        """Validate filename is not empty or only whitespace.
        
        Args:
            v: The filename to validate.
            
        Returns:
            The validated filename.
            
        Raises:
            ValueError: If filename is empty or only whitespace.
        """
        if not v.strip():
            raise ValueError('Filename cannot be empty or only whitespace')
        return v.strip()
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "status": "success",
                    "filename": "research_paper.pdf",
                    "message": "PDF uploaded and processed successfully. Ready for chat."
                },
                {
                    "status": "error",
                    "filename": "corrupted_file.pdf",
                    "message": "Failed to process PDF: File appears to be corrupted"
                }
            ]
        }
    )


class ChatResponse(BaseModel):
    """Response model for chat endpoint.
    
    This model represents the response returned when a user sends a
    chat message to query the processed PDF document.
    
    Attributes:
        response: The generated response from the LLM.
        context_used: Optional context from the document used for generation.
        
    Examples:
        >>> chat_resp = ChatResponse(
        ...     response="Based on the document, the answer is...",
        ...     context_used="Relevant text from the PDF document"
        ... )
        >>> chat_resp.response
        'Based on the document, the answer is...'
        
        >>> simple_resp = ChatResponse(
        ...     response="I don't have enough information to answer that."
        ... )
        >>> simple_resp.context_used is None
        True
    """
    
    response: str = Field(
        ...,
        description="The generated response from the LLM",
        min_length=1,
        max_length=5000
    )
    context_used: Optional[str] = Field(
        None,
        description="Optional context from the document used for generation",
        max_length=2000
    )
    
    @field_validator('response')
    @classmethod
    def validate_response(cls, v: str) -> str:
        """Validate response is not empty or only whitespace.
        
        Args:
            v: The response text to validate.
            
        Returns:
            The validated response text.
            
        Raises:
            ValueError: If response is empty or only whitespace.
        """
        if not v.strip():
            raise ValueError('Response cannot be empty or only whitespace')
        return v.strip()
    
    @field_validator('context_used')
    @classmethod
    def validate_context_used(cls, v: Optional[str]) -> Optional[str]:
        """Validate context_used if provided.
        
        Args:
            v: The context text to validate.
            
        Returns:
            The validated context text or None.
            
        Raises:
            ValueError: If context is empty or only whitespace when provided.
        """
        if v is not None:
            if not v.strip():
                raise ValueError('Context cannot be empty or only whitespace if provided')
            return v.strip()
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "response": "According to the document, machine learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed.",
                    "context_used": "Machine learning (ML) is a subset of artificial intelligence (AI) that provides systems the ability to automatically learn and improve from experience without being explicitly programmed."
                },
                {
                    "response": "I couldn't find specific information about that topic in the uploaded document. Could you try rephrasing your question or asking about something else from the document?",
                    "context_used": None
                }
            ]
        }
    )


class ErrorResponse(BaseModel):
    """Response model for API errors.
    
    This model represents error responses returned when API operations fail.
    
    Attributes:
        error: Type or category of the error.
        message: Detailed error message.
        details: Optional additional error details.
        
    Examples:
        >>> error = ErrorResponse(
        ...     error="ValidationError",
        ...     message="Invalid file format provided",
        ...     details="Only PDF files are supported"
        ... )
        >>> error.error
        'ValidationError'
        >>> error.message
        'Invalid file format provided'
    """
    
    error: str = Field(
        ...,
        description="Type or category of the error",
        min_length=1,
        max_length=100
    )
    message: str = Field(
        ...,
        description="Detailed error message",
        min_length=1,
        max_length=500
    )
    details: Optional[str] = Field(
        None,
        description="Optional additional error details",
        max_length=1000
    )
    
    @field_validator('error')
    @classmethod
    def validate_error(cls, v: str) -> str:
        """Validate error type is not empty or only whitespace.
        
        Args:
            v: The error type to validate.
            
        Returns:
            The validated error type.
            
        Raises:
            ValueError: If error type is empty or only whitespace.
        """
        if not v.strip():
            raise ValueError('Error type cannot be empty or only whitespace')
        return v.strip()
    
    @field_validator('message')
    @classmethod
    def validate_message(cls, v: str) -> str:
        """Validate message is not empty or only whitespace.
        
        Args:
            v: The message to validate.
            
        Returns:
            The validated message.
            
        Raises:
            ValueError: If message is empty or only whitespace.
        """
        if not v.strip():
            raise ValueError('Message cannot be empty or only whitespace')
        return v.strip()
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "error": "FileProcessingError",
                    "message": "Failed to extract text from PDF",
                    "details": "OCR processing failed: Tesseract could not process the image data"
                },
                {
                    "error": "ValidationError",
                    "message": "Invalid request parameters",
                    "details": "File size exceeds maximum limit of 10MB"
                }
            ]
        }
    )