"""Unit tests for OCR service.

This module contains tests for the OCR service classes including
TesseractProcessor, EasyOCRProcessor, and OCRService.
"""

import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
import pytest

from services.ocr_service import (
    OCRProcessor,
    TesseractProcessor,
    EasyOCRProcessor,
    OCRService
)
from services.exceptions import OCRException


class TestTesseractProcessor:
    """Test cases for TesseractProcessor."""
    
    def test_init_with_default_config(self):
        """Test TesseractProcessor initialization with defaults."""
        processor = TesseractProcessor()
        assert processor.language == 'spa'
        assert processor.tesseract_cmd is not None
    
    def test_init_with_custom_config(self):
        """Test TesseractProcessor initialization with custom config."""
        custom_cmd = "/custom/tesseract"
        processor = TesseractProcessor(
            tesseract_cmd=custom_cmd,
            language='eng'
        )
        assert processor.language == 'eng'
        assert processor.tesseract_cmd == custom_cmd
    
    @patch('services.ocr_service.pytesseract.image_to_string')
    def test_extract_text_success(self, mock_tesseract):
        """Test successful text extraction with Tesseract."""
        mock_tesseract.return_value = "Extracted text"
        processor = TesseractProcessor()
        
        # Create a mock image
        mock_image = Mock()
        
        result = processor.extract_text_from_image(mock_image)
        
        assert result == "Extracted text"
        mock_tesseract.assert_called_once_with(mock_image, lang='spa')
    
    @patch('services.ocr_service.pytesseract.image_to_string')
    def test_extract_text_failure(self, mock_tesseract):
        """Test OCR failure handling."""
        mock_tesseract.side_effect = Exception("Tesseract error")
        processor = TesseractProcessor()
        
        mock_image = Mock()
        
        with pytest.raises(OCRException) as exc_info:
            processor.extract_text_from_image(mock_image)
        
        assert "Tesseract OCR processing failed" in str(exc_info.value)


class TestEasyOCRProcessor:
    """Test cases for EasyOCRProcessor."""
    
    @patch('services.ocr_service.easyocr.Reader')
    def test_init_with_default_languages(self, mock_reader_class):
        """Test EasyOCRProcessor initialization with default languages."""
        mock_reader = Mock()
        mock_reader_class.return_value = mock_reader
        
        processor = EasyOCRProcessor()
        
        assert processor.languages == ['es']
        mock_reader_class.assert_called_once_with(['es'])
        assert processor.reader == mock_reader 
   
    @patch('services.ocr_service.easyocr.Reader')
    def test_init_with_custom_languages(self, mock_reader_class):
        """Test EasyOCRProcessor initialization with custom languages."""
        mock_reader = Mock()
        mock_reader_class.return_value = mock_reader
        
        processor = EasyOCRProcessor(['en', 'es'])
        
        assert processor.languages == ['en', 'es']
        mock_reader_class.assert_called_once_with(['en', 'es'])
    
    @patch('services.ocr_service.easyocr.Reader')
    @patch('numpy.array')
    def test_extract_text_success(self, mock_np_array, mock_reader_class):
        """Test successful text extraction with EasyOCR."""
        mock_reader = Mock()
        mock_reader_class.return_value = mock_reader
        mock_reader.readtext.return_value = [
            (None, "First text", None),
            (None, "Second text", None)
        ]
        
        processor = EasyOCRProcessor()
        mock_image = Mock()
        
        result = processor.extract_text_from_image(mock_image)
        
        assert result == "First text Second text"
        mock_np_array.assert_called_once_with(mock_image)
    
    @patch('services.ocr_service.easyocr.Reader')
    def test_extract_text_failure(self, mock_reader_class):
        """Test EasyOCR failure handling."""
        mock_reader = Mock()
        mock_reader_class.return_value = mock_reader
        mock_reader.readtext.side_effect = Exception("EasyOCR error")
        
        processor = EasyOCRProcessor()
        mock_image = Mock()
        
        with pytest.raises(OCRException) as exc_info:
            processor.extract_text_from_image(mock_image)
        
        assert "EasyOCR processing failed" in str(exc_info.value)


class TestOCRService:
    """Test cases for OCRService."""
    
    def test_init_with_valid_method(self):
        """Test OCRService initialization with valid default method."""
        tesseract = Mock(spec=OCRProcessor)
        easyocr = Mock(spec=OCRProcessor)
        
        service = OCRService(tesseract, easyocr, "tesseract")
        
        assert service.tesseract_processor == tesseract
        assert service.easyocr_processor == easyocr
        assert service.default_method == "tesseract"
    
    def test_init_with_invalid_method(self):
        """Test OCRService initialization with invalid default method."""
        tesseract = Mock(spec=OCRProcessor)
        easyocr = Mock(spec=OCRProcessor)
        
        with pytest.raises(ValueError) as exc_info:
            OCRService(tesseract, easyocr, "invalid")
        
        assert "default_method must be 'tesseract' or 'easyocr'" in str(exc_info.value)
    
    def test_get_available_methods(self):
        """Test getting available OCR methods."""
        tesseract = Mock(spec=OCRProcessor)
        easyocr = Mock(spec=OCRProcessor)
        service = OCRService(tesseract, easyocr)
        
        methods = service.get_available_methods()
        
        assert methods == ["tesseract", "easyocr"] 
   
    @patch('services.ocr_service.fitz.open')
    @patch('services.ocr_service.os.path.exists')
    def test_extract_text_from_pdf_success(self, mock_exists, mock_fitz_open):
        """Test successful PDF text extraction."""
        mock_exists.return_value = True
        
        # Mock PDF document
        mock_doc = Mock()
        mock_page = Mock()
        mock_page.get_text.return_value = "Direct text from PDF"
        mock_page.get_images.return_value = []
        mock_doc.__iter__ = Mock(return_value=iter([mock_page]))
        mock_doc.close = Mock()
        mock_fitz_open.return_value = mock_doc
        
        # Mock processors
        tesseract = Mock(spec=OCRProcessor)
        easyocr = Mock(spec=OCRProcessor)
        service = OCRService(tesseract, easyocr)
        
        result = service.extract_text_from_pdf("test.pdf")
        
        assert result == "Direct text from PDF"
        mock_exists.assert_called_once_with("test.pdf")
        mock_fitz_open.assert_called_once_with("test.pdf")
        mock_doc.close.assert_called_once()
    
    @patch('services.ocr_service.os.path.exists')
    def test_extract_text_from_pdf_file_not_found(self, mock_exists):
        """Test PDF extraction with non-existent file."""
        mock_exists.return_value = False
        
        tesseract = Mock(spec=OCRProcessor)
        easyocr = Mock(spec=OCRProcessor)
        service = OCRService(tesseract, easyocr)
        
        with pytest.raises(FileNotFoundError) as exc_info:
            service.extract_text_from_pdf("nonexistent.pdf")
        
        assert "PDF file not found: nonexistent.pdf" in str(exc_info.value)
    
    def test_extract_text_from_pdf_invalid_method(self):
        """Test PDF extraction with invalid method."""
        tesseract = Mock(spec=OCRProcessor)
        easyocr = Mock(spec=OCRProcessor)
        service = OCRService(tesseract, easyocr)
        
        with pytest.raises(ValueError) as exc_info:
            service.extract_text_from_pdf("test.pdf", method="invalid")
        
        assert "method must be 'tesseract' or 'easyocr'" in str(exc_info.value)
    
    @patch('services.ocr_service.Image.open')
    @patch('services.ocr_service.os.path.exists')
    def test_extract_text_from_image_file_success(self, mock_exists, mock_image_open):
        """Test successful image file text extraction."""
        mock_exists.return_value = True
        mock_image = Mock(spec=Image.Image)
        mock_image_open.return_value = mock_image
        
        tesseract = Mock(spec=OCRProcessor)
        tesseract.extract_text_from_image.return_value = "Image text"
        easyocr = Mock(spec=OCRProcessor)
        
        service = OCRService(tesseract, easyocr)
        
        result = service.extract_text_from_image_file("test.png")
        
        assert result == "Image text"
        tesseract.extract_text_from_image.assert_called_once_with(mock_image)
    
    @patch('services.ocr_service.os.path.exists')
    def test_extract_text_from_image_file_not_found(self, mock_exists):
        """Test image extraction with non-existent file."""
        mock_exists.return_value = False
        
        tesseract = Mock(spec=OCRProcessor)
        easyocr = Mock(spec=OCRProcessor)
        service = OCRService(tesseract, easyocr)
        
        with pytest.raises(FileNotFoundError) as exc_info:
            service.extract_text_from_image_file("nonexistent.png")
        
        assert "Image file not found: nonexistent.png" in str(exc_info.value)