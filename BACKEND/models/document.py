"""Document data models for PDF processing and storage.

This module contains Pydantic models for representing document chunks
and processed documents in the PDF chat application.
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DocumentChunk(BaseModel):
    """Represents a chunk of text from a document.
    
    A document chunk is a portion of text extracted from a larger document,
    typically used for embedding generation and similarity search in RAG
    (Retrieval-Augmented Generation) systems.
    
    Attributes:
        content: The text content of the chunk.
        chunk_id: Unique identifier for the chunk within the document.
        document_id: Identifier of the parent document.
        embedding: Optional vector embedding for similarity search.
        
    Examples:
        >>> chunk = DocumentChunk(
        ...     content="This is a sample text chunk.",
        ...     chunk_id=1,
        ...     document_id="doc_123"
        ... )
        >>> chunk.content
        'This is a sample text chunk.'
        >>> chunk.chunk_id
        1
    """
    
    content: str = Field(
        ...,
        description="The text content of the chunk",
        min_length=1,
        max_length=10000
    )
    chunk_id: int = Field(
        ...,
        description="Unique identifier for the chunk within the document",
        ge=0
    )
    document_id: str = Field(
        ...,
        description="Identifier of the parent document",
        min_length=1,
        max_length=255
    )
    embedding: Optional[List[float]] = Field(
        None,
        description="Optional vector embedding for similarity search"
    )
    
    @field_validator('content')
    @classmethod
    def validate_content(cls, v: str) -> str:
        """Validate that content is not empty or only whitespace.
        
        Args:
            v: The content string to validate.
            
        Returns:
            The validated content string.
            
        Raises:
            ValueError: If content is empty or only whitespace.
        """
        if not v.strip():
            raise ValueError('Content cannot be empty or only whitespace')
        return v.strip()
    
    @field_validator('embedding')
    @classmethod
    def validate_embedding(cls, v: Optional[List[float]]) -> Optional[List[float]]:
        """Validate embedding dimensions if provided.
        
        Args:
            v: The embedding vector to validate.
            
        Returns:
            The validated embedding vector.
            
        Raises:
            ValueError: If embedding is empty or contains invalid values.
        """
        if v is not None:
            if len(v) == 0:
                raise ValueError('Embedding cannot be empty if provided')
            if not all(isinstance(x, (int, float)) for x in v):
                raise ValueError('Embedding must contain only numeric values')
        return v


class ProcessedDocument(BaseModel):
    """Represents a processed PDF document.
    
    This model contains all information about a PDF document that has been
    processed through OCR and chunked for RAG operations.
    
    Attributes:
        filename: Original filename of the PDF document.
        content: Full text content extracted from the document.
        chunks: List of text chunks created from the document.
        processed_at: Timestamp when the document was processed.
        ocr_method: OCR method used for text extraction.
        
    Examples:
        >>> from datetime import datetime
        >>> doc = ProcessedDocument(
        ...     filename="sample.pdf",
        ...     content="Full document text here.",
        ...     chunks=[],
        ...     processed_at=datetime.now(),
        ...     ocr_method="tesseract"
        ... )
        >>> doc.filename
        'sample.pdf'
        >>> doc.ocr_method
        'tesseract'
    """
    
    filename: str = Field(
        ...,
        description="Original filename of the PDF document",
        min_length=1,
        max_length=255
    )
    content: str = Field(
        ...,
        description="Full text content extracted from the document",
        min_length=1
    )
    chunks: List[DocumentChunk] = Field(
        default_factory=list,
        description="List of text chunks created from the document"
    )
    processed_at: datetime = Field(
        ...,
        description="Timestamp when the document was processed"
    )
    ocr_method: str = Field(
        ...,
        description="OCR method used for text extraction",
        pattern=r'^(tesseract|easyocr)$'
    )
    
    @field_validator('filename')
    @classmethod
    def validate_filename(cls, v: str) -> str:
        """Validate filename format and extension.
        
        Args:
            v: The filename to validate.
            
        Returns:
            The validated filename.
            
        Raises:
            ValueError: If filename is invalid or doesn't end with .pdf.
        """
        if not v.strip():
            raise ValueError('Filename cannot be empty or only whitespace')
        if not v.lower().endswith('.pdf'):
            raise ValueError('Filename must end with .pdf extension')
        return v.strip()
    
    @field_validator('content')
    @classmethod
    def validate_content(cls, v: str) -> str:
        """Validate that content is not empty or only whitespace.
        
        Args:
            v: The content string to validate.
            
        Returns:
            The validated content string.
            
        Raises:
            ValueError: If content is empty or only whitespace.
        """
        if not v.strip():
            raise ValueError('Content cannot be empty or only whitespace')
        return v.strip()
    
    @field_validator('chunks')
    @classmethod
    def validate_chunks(cls, v: List[DocumentChunk]) -> List[DocumentChunk]:
        """Validate that all chunks belong to the same document.
        
        Args:
            v: The list of chunks to validate.
            
        Returns:
            The validated list of chunks.
            
        Raises:
            ValueError: If chunks have inconsistent document_ids.
        """
        if v:
            # Check that all chunks have the same document_id
            document_ids = {chunk.document_id for chunk in v}
            if len(document_ids) > 1:
                raise ValueError('All chunks must belong to the same document')
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "filename": "sample_document.pdf",
                "content": "This is the full text content of the document...",
                "chunks": [
                    {
                        "content": "This is the first chunk of text.",
                        "chunk_id": 0,
                        "document_id": "doc_123",
                        "embedding": None
                    }
                ],
                "processed_at": "2023-10-27T10:30:00",
                "ocr_method": "tesseract"
            }
        }
    )