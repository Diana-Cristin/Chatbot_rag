"""Services package for business logic.

This package contains service classes and utilities for OCR processing,
RAG operations, and LLM interactions.
"""

from .exceptions import (
    PDFChatException,
    OCRException,
    RAGException,
    LLMException
)

__all__ = [
    'PDFChatException',
    'OCRException',
    'RAGException',
    'LLMException'
]