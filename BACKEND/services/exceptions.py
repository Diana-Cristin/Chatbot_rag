"""Custom exception hierarchy for service operations.

This module defines custom exceptions for different service operations
to provide better error handling and debugging capabilities.
"""


class PDFChatException(Exception):
    """Base exception for PDF chat application.
    
    This is the base exception class for all custom exceptions in the
    PDF chat application. It provides a common interface for error handling.
    
    Attributes:
        message (str): Human-readable error message.
        details (dict, optional): Additional error details.
    
    Examples:
        >>> raise PDFChatException("Something went wrong")
        PDFChatException: Something went wrong
    """
    
    def __init__(self, message: str, details: dict = None) -> None:
        """Initialize PDFChatException.
        
        Args:
            message (str): Human-readable error message.
            details (dict, optional): Additional error details.
        """
        super().__init__(message)
        self.message = message
        self.details = details or {}


class OCRException(PDFChatException):
    """Exception raised during OCR processing.
    
    This exception is raised when OCR operations fail, such as when
    Tesseract or EasyOCR cannot process an image or when configuration
    issues prevent OCR from working properly.
    
    Examples:
        >>> raise OCRException("Tesseract not found")
        OCRException: Tesseract not found
        
        >>> raise OCRException("OCR failed", {"processor": "tesseract"})
        OCRException: OCR failed
    """
    pass


class RAGException(PDFChatException):
    """Exception raised during RAG operations.
    
    This exception is raised when Retrieval-Augmented Generation
    operations fail, such as embedding generation, similarity search,
    or text chunking operations.
    
    Examples:
        >>> raise RAGException("Failed to generate embeddings")
        RAGException: Failed to generate embeddings
    """
    pass


class LLMException(PDFChatException):
    """Exception raised during LLM interactions.
    
    This exception is raised when Large Language Model operations fail,
    such as API communication errors, authentication failures, or
    response generation issues.
    
    Examples:
        >>> raise LLMException("API key not configured")
        LLMException: API key not configured
    """
    pass