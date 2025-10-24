"""
Text extraction utilities with fallback chain: PyMuPDF -> Tika -> OCR.
"""

import os
import logging
from typing import Tuple, Dict, Any
from pathlib import Path
import fitz  # PyMuPDF
import hashlib
import time
from ocr_helpers import is_scanned_pdf, extract_text_ocr

logger = logging.getLogger(__name__)

class TextExtractor:
    """Handles text extraction with multiple fallback methods."""
    
    def __init__(self, tika_server_url: str = None):
        """Initialize text extractor."""
        self.tika_server_url = tika_server_url or os.getenv('TIKA_SERVER_URL')
        self.tika_available = False
        
        if self.tika_server_url:
            try:
                import requests
                response = requests.get(f"{self.tika_server_url}/version", timeout=5)
                if response.status_code == 200:
                    self.tika_available = True
                    logger.info(f"Tika server available at {self.tika_server_url}")
            except:
                logger.warning("Tika server not available")
    
    def extract_with_pymupdf(self, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Extract text using PyMuPDF."""
        try:
            start_time = time.time()
            doc = fitz.open(file_path)
            
            # Extract text from all pages
            text_parts = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text("text")
                if text.strip():
                    text_parts.append(text)
            
            full_text = '\n\n'.join(text_parts)
            metadata = doc.metadata
            page_count = len(doc)
            doc.close()
            
            processing_time = time.time() - start_time
            
            extraction_metadata = {
                'method': 'PyMuPDF',
                'pages': page_count,
                'text_length': len(full_text),
                'processing_time': processing_time,
                'pdf_metadata': metadata
            }
            
            logger.info(f"PyMuPDF: {len(full_text)} chars from {page_count} pages")
            return full_text, extraction_metadata
            
        except Exception as e:
            logger.error(f"PyMuPDF extraction failed: {e}")
            return "", {'method': 'PyMuPDF', 'error': str(e)}
    
    def extract_with_tika(self, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Extract text using Apache Tika."""
        if not self.tika_available:
            return "", {'method': 'Tika', 'error': 'Tika server not available'}
        
        try:
            from tika import parser as tika_parser
            start_time = time.time()
            
            if self.tika_server_url:
                os.environ['TIKA_SERVER_ENDPOINT'] = self.tika_server_url
            
            parsed = tika_parser.from_file(file_path)
            text = parsed.get('content', '') or ''
            metadata = parsed.get('metadata', {})
            
            processing_time = time.time() - start_time
            
            extraction_metadata = {
                'method': 'Tika',
                'text_length': len(text),
                'processing_time': processing_time,
                'tika_metadata': metadata
            }
            
            logger.info(f"Tika: {len(text)} characters")
            return text, extraction_metadata
            
        except Exception as e:
            logger.error(f"Tika extraction failed: {e}")
            return "", {'method': 'Tika', 'error': str(e)}
    
    def extract_with_ocr(self, file_path: str, languages: list = None) -> Tuple[str, Dict[str, Any]]:
        """Extract text using OCR."""
        try:
            start_time = time.time()
            text, confidence = extract_text_ocr(file_path, languages=languages)
            processing_time = time.time() - start_time
            
            extraction_metadata = {
                'method': 'OCR',
                'text_length': len(text),
                'processing_time': processing_time,
                'confidence': confidence,
                'languages': languages or ['eng']
            }
            
            logger.info(f"OCR: {len(text)} chars, confidence: {confidence:.2f}")
            return text, extraction_metadata
            
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return "", {'method': 'OCR', 'error': str(e)}
    
    def extract_text(self, file_path: str, force_ocr: bool = False, 
                    languages: list = None, min_text_threshold: int = 100) -> Tuple[str, str]:
        """
        Extract text using fallback chain: PyMuPDF -> Tika -> OCR.
        Returns: (extracted_text, method_used)
        """
        file_path = str(file_path)
        
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return "", "Error"
        
        # Check file extension
        file_ext = Path(file_path).suffix.lower()
        if file_ext not in ['.pdf']:
            logger.warning(f"Unsupported file type: {file_ext}")
            return "", "Unsupported"
        
        # If force_ocr, skip to OCR
        if force_ocr:
            text, metadata = self.extract_with_ocr(file_path, languages)
            return text, metadata.get('method', 'OCR')
        
        # Check if PDF is scanned
        is_scanned = is_scanned_pdf(file_path, text_threshold=min_text_threshold)
        
        # Method 1: Try PyMuPDF first
        if not is_scanned:
            text, metadata = self.extract_with_pymupdf(file_path)
            if text and len(text.strip()) >= min_text_threshold:
                return text, metadata.get('method', 'PyMuPDF')
            else:
                logger.info(f"PyMuPDF insufficient text ({len(text)} chars), trying fallback")
        
        # Method 2: Try Tika if available
        if self.tika_available:
            text, metadata = self.extract_with_tika(file_path)
            if text and len(text.strip()) >= min_text_threshold:
                return text, metadata.get('method', 'Tika')
            else:
                logger.info(f"Tika insufficient text ({len(text)} chars), trying OCR")
        
        # Method 3: Fall back to OCR
        text, metadata = self.extract_with_ocr(file_path, languages)
        return text, metadata.get('method', 'OCR')
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract metadata from file."""
        metadata = {}
        
        try:
            if Path(file_path).suffix.lower() == '.pdf':
                doc = fitz.open(file_path)
                pdf_metadata = doc.metadata
                doc.close()
                
                metadata.update({
                    'title': pdf_metadata.get('title', ''),
                    'author': pdf_metadata.get('author', ''),
                    'subject': pdf_metadata.get('subject', ''),
                    'creator': pdf_metadata.get('creator', ''),
                    'producer': pdf_metadata.get('producer', ''),
                    'creation_date': pdf_metadata.get('creationDate', ''),
                    'modification_date': pdf_metadata.get('modDate', ''),
                    'pages': len(fitz.open(file_path))
                })
        except Exception as e:
            logger.error(f"Metadata extraction failed: {e}")
        
        # Add file-level metadata
        try:
            file_stat = os.stat(file_path)
            metadata.update({
                'file_size': file_stat.st_size,
                'file_modified': file_stat.st_mtime,
                'file_extension': Path(file_path).suffix.lower()
            })
        except Exception as e:
            logger.error(f"File stat failed: {e}")
        
        return metadata
    
    def calculate_checksum(self, file_path: str) -> str:
        """Calculate SHA-256 checksum of file."""
        try:
            hash_sha256 = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception as e:
            logger.error(f"Checksum calculation failed: {e}")
            return ""

# Global text extractor instance
text_extractor = TextExtractor()

def extract_text(file_path: str, **kwargs) -> Tuple[str, str]:
    """Extract text from file (convenience function)."""
    return text_extractor.extract_text(file_path, **kwargs)

def extract_metadata(file_path: str) -> Dict[str, Any]:
    """Extract metadata from file (convenience function)."""
    return text_extractor.extract_metadata(file_path)

def calculate_checksum(file_path: str) -> str:
    """Calculate checksum (convenience function)."""
    return text_extractor.calculate_checksum(file_path)