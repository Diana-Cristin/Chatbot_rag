"""OCR service module with protocol-based interfaces and implementations.

This module provides OCR (Optical Character Recognition) functionality through
a protocol-based interface that supports multiple OCR implementations including
Tesseract and EasyOCR.
"""

import io
import logging
import os
from abc import ABC, abstractmethod
from typing import List, Protocol, runtime_checkable

import easyocr
import fitz  # PyMuPDF
import pytesseract
from PIL import Image

# Configure logging for OCR operations
logger = logging.getLogger(__name__)


@runtime_checkable
class OCRProcessor(Protocol):
    """Protocol for OCR processing implementations.
    
    This protocol defines the interface that all OCR processors must implement
    to ensure type safety and consistent behavior across different OCR methods.
    """
    
    def extract_text_from_image(self, image: Image.Image) -> str:
        """Extract text from a PIL Image.
        
        Args:
            image (Image.Image): PIL Image object to extract text from.
            
        Returns:
            str: Extracted text from the image.
            
        Raises:
            OCRException: If text extraction fails.
        """
        ...


class TesseractProcessor:
    """Tesseract OCR processor implementation.
    
    This class provides OCR functionality using the Tesseract OCR engine.
    It supports configurable Tesseract command paths and language settings.
    
    Attributes:
        tesseract_cmd (str): Path to the Tesseract executable.
        language (str): Language code for OCR processing.
    
    Examples:
        >>> processor = TesseractProcessor()
        >>> image = Image.open("document.png")
        >>> text = processor.extract_text_from_image(image)
        >>> print(text)
        "Extracted text content"
    """
    
    def __init__(self, tesseract_cmd: str = None, language: str = 'spa') -> None:
        """Initialize Tesseract processor with configuration.
        
        Args:
            tesseract_cmd (str, optional): Path to Tesseract executable.
                If None, uses environment variable TESSERACT_CMD or default path.
            language (str): Language code for OCR processing. Defaults to 'spa'.
        """
        self.language = language
        self.tesseract_cmd = self._configure_tesseract_cmd(tesseract_cmd)
        pytesseract.pytesseract.tesseract_cmd = self.tesseract_cmd
    
    def _configure_tesseract_cmd(self, tesseract_cmd: str = None) -> str:
        """Configure Tesseract command path.
        
        Args:
            tesseract_cmd (str, optional): Explicit path to Tesseract executable.
            
        Returns:
            str: Configured path to Tesseract executable.
        """
        if tesseract_cmd:
            return tesseract_cmd
        
        env_cmd = os.getenv("TESSERACT_CMD")
        if env_cmd:
            return env_cmd
        
        if os.name == 'nt':
            return r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        else:
            return '/usr/bin/tesseract'
    
    def extract_text_from_image(self, image: Image.Image) -> str:
        """Extract text from a PIL Image using Tesseract.
        
        Args:
            image (Image.Image): PIL Image object to extract text from.
            
        Returns:
            str: Extracted text from the image.
            
        Raises:
            OCRException: If Tesseract processing fails.
            
        Examples:
            >>> processor = TesseractProcessor()
            >>> image = Image.open("document.png")
            >>> text = processor.extract_text_from_image(image)
            >>> print(text)
            "Document text content"
        """
        try:
            return pytesseract.image_to_string(image, lang=self.language)
        except Exception as e:
            from .exceptions import OCRException
            raise OCRException(f"Tesseract OCR processing failed: {str(e)}") from e


class EasyOCRProcessor:
    """EasyOCR processor implementation.
    
    This class provides OCR functionality using the EasyOCR library.
    It supports multiple languages and provides good accuracy for various
    text recognition tasks.
    
    Attributes:
        reader (easyocr.Reader): EasyOCR reader instance.
        languages (List[str]): List of language codes for OCR processing.
    
    Examples:
        >>> processor = EasyOCRProcessor(['es', 'en'])
        >>> image = Image.open("document.png")
        >>> text = processor.extract_text_from_image(image)
        >>> print(text)
        "Extracted text content"
    """
    
    def __init__(self, languages: List[str] = None) -> None:
        """Initialize EasyOCR processor with language configuration.
        
        Args:
            languages (List[str], optional): List of language codes.
                Defaults to ['es'] for Spanish.
        """
        self.languages = languages or ['es']
        self.reader = easyocr.Reader(self.languages)
    
    def extract_text_from_image(self, image: Image.Image) -> str:
        """Extract text from a PIL Image using EasyOCR.
        
        Args:
            image (Image.Image): PIL Image object to extract text from.
            
        Returns:
            str: Extracted text from the image.
            
        Raises:
            OCRException: If EasyOCR processing fails.
            
        Examples:
            >>> processor = EasyOCRProcessor()
            >>> image = Image.open("document.png")
            >>> text = processor.extract_text_from_image(image)
            >>> print(text)
            "Document text content"
        """
        try:
            # Convert PIL Image to numpy array for EasyOCR
            import numpy as np
            image_array = np.array(image)
            
            # Process with EasyOCR
            result = self.reader.readtext(image_array)
            
            # Extract text from results
            return " ".join([detection[1] for detection in result])
        except Exception as e:
            from .exceptions import OCRException
            raise OCRException(f"EasyOCR processing failed: {str(e)}") from e


class OCRService:
    """Main OCR service class with dependency injection.
    
    This service provides a unified interface for OCR operations using
    different OCR processors. It supports dependency injection for
    different OCR implementations and provides comprehensive error handling.
    
    Attributes:
        tesseract_processor (OCRProcessor): Tesseract OCR processor instance.
        easyocr_processor (OCRProcessor): EasyOCR processor instance.
        default_method (str): Default OCR method to use.
    
    Examples:
        >>> tesseract = TesseractProcessor()
        >>> easyocr = EasyOCRProcessor()
        >>> service = OCRService(tesseract, easyocr)
        >>> text = service.extract_text_from_pdf("document.pdf")
        >>> print(text)
        "Extracted document content"
    """
    
    def __init__(
        self,
        tesseract_processor: OCRProcessor,
        easyocr_processor: OCRProcessor,
        default_method: str = "tesseract"
    ) -> None:
        """Initialize OCR service with processors.
        
        Args:
            tesseract_processor (OCRProcessor): Tesseract OCR processor.
            easyocr_processor (OCRProcessor): EasyOCR processor.
            default_method (str): Default OCR method ('tesseract' or 'easyocr').
                Defaults to 'tesseract'.
                
        Raises:
            ValueError: If default_method is not 'tesseract' or 'easyocr'.
            
        Examples:
            >>> tesseract = TesseractProcessor()
            >>> easyocr = EasyOCRProcessor()
            >>> service = OCRService(tesseract, easyocr, "tesseract")
        """
        if default_method not in ["tesseract", "easyocr"]:
            raise ValueError("default_method must be 'tesseract' or 'easyocr'")
        
        self.tesseract_processor = tesseract_processor
        self.easyocr_processor = easyocr_processor
        self.default_method = default_method
    
    def extract_text_from_pdf(
        self,
        pdf_path: str,
        method: str = None
    ) -> str:
        """Extract text from PDF using specified OCR method.
        
        This method processes a PDF file by extracting both direct text
        and text from embedded images using OCR. It supports both
        Tesseract and EasyOCR processors.
        
        Args:
            pdf_path (str): Path to the PDF file to process.
            method (str, optional): OCR method to use ('tesseract' or 'easyocr').
                If None, uses the default method.
                
        Returns:
            str: Extracted text from the PDF including both direct text
                and OCR-processed image text.
                
        Raises:
            OCRException: If PDF processing or OCR extraction fails.
            FileNotFoundError: If the PDF file does not exist.
            ValueError: If method is not 'tesseract' or 'easyocr'.
            
        Examples:
            >>> service = OCRService(tesseract, easyocr)
            >>> text = service.extract_text_from_pdf("document.pdf")
            >>> print(text)
            "Document content with OCR text"
            
            >>> text = service.extract_text_from_pdf("doc.pdf", "easyocr")
            >>> print(text)
            "Document processed with EasyOCR"
        """
        from .exceptions import OCRException
        
        # Validate method parameter
        ocr_method = method or self.default_method
        if ocr_method not in ["tesseract", "easyocr"]:
            raise ValueError("method must be 'tesseract' or 'easyocr'")
        
        # Check if file exists
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        try:
            # Select OCR processor
            processor = (
                self.tesseract_processor if ocr_method == "tesseract"
                else self.easyocr_processor
            )
            
            # Open PDF document
            doc = fitz.open(pdf_path)
            extracted_text = ""
            
            # Process each page
            for page_num, page in enumerate(doc):
                try:
                    # Extract direct text from page
                    page_text = page.get_text()
                    extracted_text += page_text
                    
                    # Extract text from images on the page
                    for img_index, img in enumerate(page.get_images()):
                        try:
                            # Extract image
                            xref = img[0]
                            base_image = doc.extract_image(xref)
                            image_bytes = base_image["image"]
                            image = Image.open(io.BytesIO(image_bytes))
                            
                            # Process image with OCR
                            ocr_text = processor.extract_text_from_image(image)
                            extracted_text += f" {ocr_text}"
                            
                        except Exception as e:
                            # Log image processing error but continue
                            logger.warning(
                                f"Failed to process image {img_index} on page {page_num} "
                                f"in PDF '{pdf_path}': {str(e)}"
                            )
                            continue
                            
                except Exception as e:
                    # Log page processing error but continue
                    logger.warning(
                        f"Failed to process page {page_num} in PDF '{pdf_path}': {str(e)}"
                    )
                    continue
            
            doc.close()
            return extracted_text.strip()
            
        except Exception as e:
            raise OCRException(
                f"Failed to extract text from PDF '{pdf_path}' using {ocr_method}: {str(e)}"
            ) from e
    
    def extract_text_from_image_file(
        self,
        image_path: str,
        method: str = None
    ) -> str:
        """Extract text from an image file using specified OCR method.
        
        Args:
            image_path (str): Path to the image file to process.
            method (str, optional): OCR method to use ('tesseract' or 'easyocr').
                If None, uses the default method.
                
        Returns:
            str: Extracted text from the image.
            
        Raises:
            OCRException: If image processing or OCR extraction fails.
            FileNotFoundError: If the image file does not exist.
            ValueError: If method is not 'tesseract' or 'easyocr'.
            
        Examples:
            >>> service = OCRService(tesseract, easyocr)
            >>> text = service.extract_text_from_image_file("document.png")
            >>> print(text)
            "Text extracted from image"
        """
        from .exceptions import OCRException
        
        # Validate method parameter
        ocr_method = method or self.default_method
        if ocr_method not in ["tesseract", "easyocr"]:
            raise ValueError("method must be 'tesseract' or 'easyocr'")
        
        # Check if file exists
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        try:
            # Select OCR processor
            processor = (
                self.tesseract_processor if ocr_method == "tesseract"
                else self.easyocr_processor
            )
            
            # Open and process image
            image = Image.open(image_path)
            return processor.extract_text_from_image(image)
            
        except Exception as e:
            raise OCRException(
                f"Failed to extract text from image '{image_path}' using {ocr_method}: {str(e)}"
            ) from e
    
    def get_available_methods(self) -> List[str]:
        """Get list of available OCR methods.
        
        Returns:
            List[str]: List of available OCR method names.
            
        Examples:
            >>> service = OCRService(tesseract, easyocr)
            >>> methods = service.get_available_methods()
            >>> print(methods)
            ['tesseract', 'easyocr']
        """
        return ["tesseract", "easyocr"]