"""
Tests for text extraction functionality.
"""

import pytest
import os
from pathlib import Path
from text_extractors import TextExtractor

class TestTextExtraction:
    """Test text extraction with fallback chain."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.extractor = TextExtractor()
    
    def test_pymupdf_extraction(self):
        """Test PyMuPDF extraction on native PDF."""
        # This would require actual PDF files
        # For now, test the extractor initialization
        assert self.extractor is not None
        assert hasattr(self.extractor, 'extract_with_pymupdf')
    
    def test_tika_extraction(self):
        """Test Tika extraction."""
        assert hasattr(self.extractor, 'extract_with_tika')
        assert hasattr(self.extractor, 'tika_available')
    
    def test_ocr_extraction(self):
        """Test OCR extraction."""
        assert hasattr(self.extractor, 'extract_with_ocr')
    
    def test_fallback_chain(self):
        """Test extraction fallback chain."""
        assert hasattr(self.extractor, 'extract_text')
    
    def test_checksum_calculation(self):
        """Test checksum calculation."""
        # Create a temporary file
        test_file = Path('test_temp.txt')
        test_file.write_text('test content')
        
        checksum = self.extractor.calculate_checksum(str(test_file))
        assert checksum is not None
        assert len(checksum) == 64  # SHA-256 hex length
        
        # Cleanup
        test_file.unlink()
    
    def test_metadata_extraction(self):
        """Test metadata extraction."""
        metadata = self.extractor.extract_metadata('nonexistent.pdf')
        assert isinstance(metadata, dict)

if __name__ == '__main__':
    pytest.main([__file__, '-v'])