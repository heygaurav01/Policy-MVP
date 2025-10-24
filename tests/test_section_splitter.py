"""
Tests for section splitting functionality.
"""

import pytest
from section_splitter import SectionSplitter

class TestSectionSplitter:
    """Test section splitting functionality."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.splitter = SectionSplitter()
    
    def test_simple_document(self):
        """Test splitting a simple document."""
        text = """
        CHAPTER I
        Preliminary
        
        Section 1. Short title
        This Act may be called the Test Act, 2024.
        
        Section 2. Definitions
        In this Act, unless the context otherwise requires:
        (a) "document" means any written record
        (b) "authority" means the designated authority
        
        CHAPTER II
        Main Provisions
        
        Section 3. Powers
        The authority shall have the following powers.
        """
        
        sections = self.splitter.split_document(text, "Test Act 2024")
        
        assert len(sections) >= 3
        assert any('CHAPTER' in s.section_number for s in sections)
    
    def test_empty_document(self):
        """Test splitting an empty document."""
        sections = self.splitter.split_document("", "Empty Doc")
        assert len(sections) == 0
    
    def test_single_section(self):
        """Test document with single section."""
        text = "This is a simple document without sections."
        sections = self.splitter.split_document(text, "Simple Doc")
        assert len(sections) == 1
        assert sections[0].title == "Simple Doc"
    
    def test_section_hierarchy(self):
        """Test section hierarchy detection."""
        text = """
        Section 1. Main Section
        This is the main section.
        
        (1) Subsection one
        Details of subsection one.
        
        (2) Subsection two
        Details of subsection two.
        """
        
        sections = self.splitter.split_document(text)
        assert len(sections) >= 1

if __name__ == '__main__':
    pytest.main([__file__, '-v'])