"""
OCR helpers for processing scanned PDFs using pdf2image and pytesseract.
"""

import os
import logging
from typing import Tuple, List
from pathlib import Path
import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)

class OCRProcessor:
    """Handles OCR processing for scanned PDFs."""
    
    def __init__(self, tesseract_cmd: str = None, poppler_path: str = None):
        """Initialize OCR processor."""
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        
        self.poppler_path = poppler_path
        
        # Test tesseract installation
        try:
            pytesseract.get_tesseract_version()
            logger.info("Tesseract OCR is available")
        except Exception as e:
            logger.warning(f"Tesseract OCR not available: {e}")
    
    def is_scanned_pdf(self, pdf_path: str, sample_pages: int = 3, 
                      text_threshold: int = 100) -> bool:
        """
        Determine if a PDF is scanned (image-based) or native text.
        """
        try:
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            
            # Sample pages from beginning, middle, and end
            if total_pages <= sample_pages:
                pages_to_check = list(range(total_pages))
            else:
                pages_to_check = [
                    0,  # First page
                    total_pages // 2,  # Middle page
                    total_pages - 1  # Last page
                ]
            
            text_lengths = []
            for page_num in pages_to_check:
                page = doc[page_num]
                text = page.get_text("text").strip()
                text_lengths.append(len(text))
            
            doc.close()
            
            # Calculate average text length
            avg_text_length = sum(text_lengths) / len(text_lengths) if text_lengths else 0
            
            # Check if average text length is below threshold
            is_scanned = avg_text_length < text_threshold
            
            logger.info(f"PDF analysis: {Path(pdf_path).name} - Avg text: {avg_text_length:.1f}, Is scanned: {is_scanned}")
            
            return is_scanned
            
        except Exception as e:
            logger.error(f"Error analyzing PDF {pdf_path}: {e}")
            return True
    
    def extract_text_ocr(self, pdf_path: str, languages: List[str] = None, 
                        dpi: int = 300, max_pages: int = None) -> Tuple[str, float]:
        """
        Extract text from PDF using OCR.
        """
        if languages is None:
            languages = ['eng']
        
        lang_string = '+'.join(languages)
        
        try:
            logger.info(f"Converting PDF to images: {Path(pdf_path).name}")
            
            convert_kwargs = {
                'dpi': dpi,
                'fmt': 'jpeg',
                'thread_count': 2
            }
            
            if self.poppler_path:
                convert_kwargs['poppler_path'] = self.poppler_path
            
            if max_pages:
                convert_kwargs['last_page'] = max_pages
            
            images = convert_from_path(pdf_path, **convert_kwargs)
            
            if not images:
                logger.warning(f"No images extracted from PDF: {pdf_path}")
                return "", 0.0
            
            logger.info(f"Extracted {len(images)} images from PDF")
            
            # Process each image with OCR
            all_text = []
            all_confidences = []
            
            for i, image in enumerate(images):
                logger.debug(f"Processing page {i+1}/{len(images)} with OCR")
                
                try:
                    # Get OCR data with confidence scores
                    ocr_data = pytesseract.image_to_data(
                        image, 
                        lang=lang_string,
                        output_type=pytesseract.Output.DICT,
                        config='--psm 1'
                    )
                    
                    # Extract text and confidence scores
                    page_text = []
                    page_confidences = []
                    
                    for j, text in enumerate(ocr_data['text']):
                        if text.strip():
                            page_text.append(text)
                            confidence = ocr_data['conf'][j]
                            if confidence > 0:
                                page_confidences.append(confidence)
                    
                    if page_text:
                        all_text.append(' '.join(page_text))
                        if page_confidences:
                            avg_page_confidence = sum(page_confidences) / len(page_confidences)
                            all_confidences.append(avg_page_confidence)
                
                except Exception as e:
                    logger.error(f"OCR failed for page {i+1}: {e}")
                    continue
            
            # Combine all text
            full_text = '\n\n'.join(all_text)
            
            # Calculate overall confidence
            if all_confidences:
                overall_confidence = sum(all_confidences) / len(all_confidences) / 100.0
            else:
                overall_confidence = 0.0
            
            logger.info(f"OCR completed: {len(full_text)} characters, confidence: {overall_confidence:.2f}")
            
            return full_text, overall_confidence
            
        except Exception as e:
            logger.error(f"OCR extraction failed for {pdf_path}: {e}")
            return "", 0.0

# Global OCR processor instance
ocr_processor = OCRProcessor()

def is_scanned_pdf(pdf_path: str, **kwargs) -> bool:
    """Check if PDF is scanned (convenience function)."""
    return ocr_processor.is_scanned_pdf(pdf_path, **kwargs)

def extract_text_ocr(pdf_path: str, **kwargs) -> Tuple[str, float]:
    """Extract text using OCR (convenience function)."""
    return ocr_processor.extract_text_ocr(pdf_path, **kwargs)