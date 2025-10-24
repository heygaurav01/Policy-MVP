"""
Metadata extraction utilities for legislation documents.
"""

import re
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import dateparser
from pathlib import Path

logger = logging.getLogger(__name__)

class MetadataExtractor:
    """Extracts metadata from document text and filenames."""
    
    def __init__(self):
        """Initialize metadata extractor with patterns."""
        
        # Document type patterns
        self.doc_type_patterns = {
            'Act': r'\b(?:Act|अधिनियम)\b',
            'Regulation': r'\b(?:Regulation|विनियम)\b',
            'Policy': r'\b(?:Policy|नीति)\b',
            'Guideline': r'\b(?:Guideline|दिशानिर्देश)\b',
            'Circular': r'\b(?:Circular|परिपत्र)\b',
            'Order': r'\b(?:Order|आदेश)\b',
            'Rule': r'\b(?:Rule|नियम)\b',
            'Notification': r'\b(?:Notification|अधिसूचना)\b',
            'Amendment': r'\b(?:Amendment|संशोधन)\b',
        }
        
        # Date patterns
        self.date_patterns = [
            # DD Month YYYY or DD-MM-YYYY
            r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})',
            r'(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{4})',
            # Month DD, YYYY
            r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(\d{4})',
            # YYYY-MM-DD
            r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})',
            # Just year
            r'\b(\d{4})\b',
        ]
        
        # Jurisdiction patterns
        self.jurisdiction_patterns = {
            'India': r'\b(?:India|भारत|Government of India|भारत सरकार)\b',
            'Maharashtra': r'\b(?:Maharashtra|महाराष्ट्र)\b',
            'Karnataka': r'\b(?:Karnataka|कर्नाटक)\b',
            'Delhi': r'\b(?:Delhi|दिल्ली|NCT)\b',
            'Tamil Nadu': r'\b(?:Tamil Nadu|तमिलनाडु)\b',
            'West Bengal': r'\b(?:West Bengal|पश्चिम बंगाल)\b',
            'Gujarat': r'\b(?:Gujarat|गुजरात)\b',
            'Rajasthan': r'\b(?:Rajasthan|राजस्थान)\b',
            'Uttar Pradesh': r'\b(?:Uttar Pradesh|उत्तर प्रदेश|UP)\b',
            'Madhya Pradesh': r'\b(?:Madhya Pradesh|मध्य प्रदेश|MP)\b',
        }
        
        # Status patterns
        self.status_patterns = {
            'Active': r'\b(?:in force|active|current)\b',
            'Repealed': r'\b(?:repealed|abolished|rescinded)\b',
            'Superseded': r'\b(?:superseded|replaced)\b',
            'Draft': r'\b(?:draft|proposed)\b',
        }
    
    def extract_metadata(self, text: str, filename: str = "", 
                        metadata_seed: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Extract metadata from document text and filename.
        """
        metadata = metadata_seed or {}
        
        # Extract title
        if 'title' not in metadata:
            metadata['title'] = self._extract_title(text, filename)
        
        # Extract document type
        if 'doc_type' not in metadata:
            metadata['doc_type'] = self._extract_doc_type(text, filename)
        
        # Extract jurisdiction
        if 'jurisdiction' not in metadata:
            metadata['jurisdiction'] = self._extract_jurisdiction(text)
        
        # Extract dates
        if 'enactment_date' not in metadata:
            metadata['enactment_date'], metadata['date_precision'] = self._extract_enactment_date(text)
        
        if 'effective_date' not in metadata:
            metadata['effective_date'] = self._extract_effective_date(text)
        
        if 'last_amended' not in metadata:
            metadata['last_amended'] = self._extract_amendment_date(text)
        
        # Extract status
        if 'status' not in metadata:
            metadata['status'] = self._extract_status(text)
        
        # Extract version
        if 'version' not in metadata:
            metadata['version'] = self._extract_version(text, filename)
        
        logger.info(f"Extracted metadata: {metadata.get('title', 'Unknown')}")
        return metadata
    
    def _extract_title(self, text: str, filename: str) -> str:
        """Extract document title."""
        # Try to find title in first few lines
        lines = text.split('\n')[:10]
        
        for line in lines:
            line = line.strip()
            # Look for lines that look like titles (all caps, or title case, reasonable length)
            if 20 < len(line) < 200:
                if line.isupper() or line.istitle():
                    return line
        
        # Fall back to filename
        if filename:
            title = Path(filename).stem
            title = re.sub(r'[_-]', ' ', title)
            return title.title()
        
        # Last resort: first non-empty line
        for line in lines:
            if line.strip():
                return line.strip()[:200]
        
        return "Untitled Document"
    
    def _extract_doc_type(self, text: str, filename: str) -> str:
        """Extract document type."""
        # Check text and filename
        combined = f"{text[:1000]} {filename}"
        
        for doc_type, pattern in self.doc_type_patterns.items():
            if re.search(pattern, combined, re.IGNORECASE):
                return doc_type
        
        return "Policy"  # Default
    
    def _extract_jurisdiction(self, text: str) -> str:
        """Extract jurisdiction."""
        # Check first 2000 characters
        sample = text[:2000]
        
        for jurisdiction, pattern in self.jurisdiction_patterns.items():
            if re.search(pattern, sample, re.IGNORECASE):
                return jurisdiction
        
        return "India"  # Default
    
    def _extract_enactment_date(self, text: str) -> tuple:
        """Extract enactment date."""
        # Look for patterns like "enacted on", "passed on", etc.
        patterns = [
            r'(?:enacted|passed|promulgated|notified)\s+(?:on\s+)?([^.]+)',
            r'(?:enactment|passage)\s+date[:\s]+([^.]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text[:2000], re.IGNORECASE)
            if match:
                date_str = match.group(1).strip()
                parsed_date, precision = self._parse_date(date_str)
                if parsed_date:
                    return parsed_date, precision
        
        # Try to find any date in first 1000 chars
        for pattern in self.date_patterns:
            match = re.search(pattern, text[:1000])
            if match:
                date_str = match.group(0)
                parsed_date, precision = self._parse_date(date_str)
                if parsed_date:
                    return parsed_date, precision
        
        return None, 'day'
    
    def _extract_effective_date(self, text: str) -> Optional[str]:
        """Extract effective date."""
        patterns = [
            r'(?:effective|comes? into (?:force|effect))\s+(?:from|on)?\s+([^.]+)',
            r'(?:commencement|effective)\s+date[:\s]+([^.]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text[:2000], re.IGNORECASE)
            if match:
                date_str = match.group(1).strip()
                parsed_date, _ = self._parse_date(date_str)
                return parsed_date
        
        return None
    
    def _extract_amendment_date(self, text: str) -> Optional[str]:
        """Extract last amendment date."""
        patterns = [
            r'(?:amended|modified|revised)\s+(?:on|in)\s+([^.]+)',
            r'(?:amendment|modification)\s+date[:\s]+([^.]+)',
            r'last\s+amended[:\s]+([^.]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text[:2000], re.IGNORECASE)
            if match:
                date_str = match.group(1).strip()
                parsed_date, _ = self._parse_date(date_str)
                return parsed_date
        
        return None
    
    def _extract_status(self, text: str) -> str:
        """Extract document status."""
        sample = text[:2000]
        
        for status, pattern in self.status_patterns.items():
            if re.search(pattern, sample, re.IGNORECASE):
                return status
        
        return "Active"  # Default
    
    def _extract_version(self, text: str, filename: str) -> Optional[str]:
        """Extract version information."""
        # Check filename for version
        version_match = re.search(r'v(\d+(?:\.\d+)*)', filename, re.IGNORECASE)
        if version_match:
            return version_match.group(1)
        
        # Check text
        version_match = re.search(r'version\s+(\d+(?:\.\d+)*)', text[:1000], re.IGNORECASE)
        if version_match:
            return version_match.group(1)
        
        return None
    
    def _parse_date(self, date_str: str) -> tuple:
        """Parse date string and return (date, precision)."""
        try:
            # Try dateparser first
            parsed = dateparser.parse(date_str, settings={'STRICT_PARSING': False})
            if parsed:
                # Determine precision
                if re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{4}', date_str):
                    precision = 'day'
                elif re.search(r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', date_str, re.IGNORECASE):
                    precision = 'day'
                elif re.search(r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}', date_str, re.IGNORECASE):
                    precision = 'month'
                elif re.search(r'^\d{4}$', date_str):
                    precision = 'year'
                else:
                    precision = 'day'
                
                return parsed.strftime('%Y-%m-%d'), precision
        except:
            pass
        
        # Try to extract just year
        year_match = re.search(r'\b(19|20)\d{2}\b', date_str)
        if year_match:
            year = year_match.group(0)
            return f"{year}-01-01", 'year'
        
        return None, 'day'

# Global metadata extractor instance
metadata_extractor = MetadataExtractor()

def extract_metadata(text: str, filename: str = "", metadata_seed: Dict[str, Any] = None) -> Dict[str, Any]:
    """Extract metadata (convenience function)."""
    return metadata_extractor.extract_metadata(text, filename, metadata_seed)