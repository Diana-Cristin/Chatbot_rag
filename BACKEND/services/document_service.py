"""
Document Service.
Handles document processing, storage, and management operations.
"""

import os
import glob
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass

from .ocr_service import OCRService, TesseractProcessor, EasyOCRProcessor
from .exceptions import OCRException

logger = logging.getLogger(__name__)


@dataclass
class DocumentInfo:
    """Information about a processed document."""
    filename: str
    text_length: int
    processing_method: str
    status: str


class DocumentService:
    """Service for managing document processing and storage."""
    
    def __init__(self, content_dir: str = "./content"):
        """
        Initialize document service.
        
        Args:
            content_dir: Directory where documents are stored
        """
        self.content_dir = content_dir
        self.processed_documents: Dict[str, str] = {}  # filename -> extracted text
        
        # Initialize OCR service
        tesseract_processor = TesseractProcessor()
        easyocr_processor = EasyOCRProcessor(['es'])
        self.ocr_service = OCRService(
            tesseract_processor, 
            easyocr_processor, 
            default_method="tesseract"
        )
        
        # Ensure content directory exists
        os.makedirs(self.content_dir, exist_ok=True)
        logger.info(f"Document service initialized with content directory: {self.content_dir}")

    def process_pdf_document(self, pdf_path: str, method: str = "tesseract") -> str:
        """
        Process a PDF document and extract text using OCR service.
        
        Args:
            pdf_path: Path to the PDF file
            method: OCR method to use ('tesseract' or 'easyocr')
            
        Returns:
            Extracted text from the PDF
            
        Raises:
            OCRException: If processing fails
        """
        try:
            logger.info(f"Processing PDF: {pdf_path} with method: {method}")
            text = self.ocr_service.extract_text_from_pdf(pdf_path, method=method)
            logger.info(f"Successfully processed {pdf_path}, extracted {len(text)} characters")
            return text
        except Exception as e:
            logger.error(f"Failed to process PDF {pdf_path}: {str(e)}")
            raise OCRException(f"Failed to process PDF: {str(e)}")

    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        Save uploaded file to content directory.
        
        Args:
            file_content: File content as bytes
            filename: Name of the file
            
        Returns:
            Path to the saved file
        """
        pdf_path = os.path.join(self.content_dir, filename)
        
        try:
            with open(pdf_path, "wb") as f:
                f.write(file_content)
            logger.info(f"Uploaded file saved: {filename}")
            return pdf_path
        except Exception as e:
            logger.error(f"Failed to save file {filename}: {str(e)}")
            raise

    def process_and_store_document(self, pdf_path: str, method: str = "tesseract") -> DocumentInfo:
        """
        Process a PDF and store its text.
        
        Args:
            pdf_path: Path to the PDF file
            method: OCR method to use
            
        Returns:
            DocumentInfo with processing results
        """
        filename = os.path.basename(pdf_path)
        
        try:
            # Process the PDF
            text = self.process_pdf_document(pdf_path, method)
            
            # Store the processed text
            self.processed_documents[filename] = text
            
            return DocumentInfo(
                filename=filename,
                text_length=len(text),
                processing_method=method,
                status="success"
            )
            
        except Exception as e:
            logger.error(f"Failed to process and store document {filename}: {str(e)}")
            return DocumentInfo(
                filename=filename,
                text_length=0,
                processing_method=method,
                status="failed"
            )

    def preload_existing_documents(self) -> List[DocumentInfo]:
        """
        Preload and process all PDF documents in the content directory.
        
        Returns:
            List of DocumentInfo for all processed documents
        """
        # Find all PDF files in the content directory
        pdf_files = glob.glob(os.path.join(self.content_dir, "*.pdf"))
        
        if not pdf_files:
            logger.info("No existing PDF documents found in content directory")
            return []
        
        logger.info(f"Found {len(pdf_files)} existing PDF documents to preload")
        
        processed_docs = []
        for pdf_path in pdf_files:
            try:
                filename = os.path.basename(pdf_path)
                logger.info(f"Preloading document: {filename}")
                
                doc_info = self.process_and_store_document(pdf_path)
                processed_docs.append(doc_info)
                
                if doc_info.status == "success":
                    logger.info(f"Successfully preloaded: {filename}")
                else:
                    logger.warning(f"Failed to preload: {filename}")
                    
            except Exception as e:
                logger.error(f"Failed to preload {pdf_path}: {str(e)}")
                processed_docs.append(DocumentInfo(
                    filename=os.path.basename(pdf_path),
                    text_length=0,
                    processing_method="tesseract",
                    status="failed"
                ))
                continue
        
        successful_docs = [doc for doc in processed_docs if doc.status == "success"]
        logger.info(f"Successfully preloaded {len(successful_docs)} out of {len(pdf_files)} documents")
        
        return processed_docs

    def get_all_document_texts(self) -> List[str]:
        """
        Get all processed document texts.
        
        Returns:
            List of all document texts
        """
        return list(self.processed_documents.values())

    def get_document_text(self, filename: str) -> Optional[str]:
        """
        Get text for a specific document.
        
        Args:
            filename: Name of the document
            
        Returns:
            Document text or None if not found
        """
        return self.processed_documents.get(filename)

    def list_documents(self) -> Dict[str, any]:
        """
        List all processed documents with metadata.
        
        Returns:
            Dictionary with document information
        """
        return {
            "documents": list(self.processed_documents.keys()),
            "total_documents": len(self.processed_documents),
            "document_details": [
                {
                    "filename": filename,
                    "text_length": len(text),
                    "status": "processed"
                }
                for filename, text in self.processed_documents.items()
            ]
        }

    def remove_document(self, filename: str) -> bool:
        """
        Remove a document from processed documents.
        
        Args:
            filename: Name of the document to remove
            
        Returns:
            True if removed, False if not found
        """
        if filename in self.processed_documents:
            del self.processed_documents[filename]
            logger.info(f"Removed document: {filename}")
            return True
        return False

    def clear_all_documents(self):
        """Clear all processed documents."""
        self.processed_documents.clear()
        logger.info("Cleared all processed documents")

    def get_stats(self) -> Dict[str, any]:
        """
        Get document service statistics.
        
        Returns:
            Dictionary with service statistics
        """
        total_chars = sum(len(text) for text in self.processed_documents.values())
        
        return {
            "total_documents": len(self.processed_documents),
            "total_characters": total_chars,
            "average_document_length": total_chars // len(self.processed_documents) if self.processed_documents else 0,
            "content_directory": self.content_dir
        }