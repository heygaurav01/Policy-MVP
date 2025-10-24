"""
Document section splitting utilities for legislation and policy documents.
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
import hashlib
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class Section:
    """Represents a document section."""
    section_number: str
    title: str
    text: str
    order_index: int
    level: int = 1
    parent_section_id: Optional[str] = None
    checksum: str = ""
    
    def __post_init__(self):
        if not self.checksum:
            self.checksum = self._calculate_checksum()
    
    def _calculate_checksum(self) -> str:
        """Calculate checksum for section content."""
        content = f"{self.section_number}|{self.title}|{self.text}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert section to dictionary."""
        return {
            'section_number': self.section_number,
            'title': self.title,
            'text': self.text,
            'order_index': self.order_index,
            'level': self.level,
            'parent_section_id': self.parent_section_id,
            'checksum': self.checksum
        }

class SectionSplitter:
    """Splits documents into logical sections."""
    
    def __init__(self):
        """Initialize section splitter with common patterns."""
        
        # Common section patterns for Indian legislation
        self.section_patterns = [
            # Chapter patterns
            (r'^(CHAPTER\s+[IVXLCDM]+|Chapter\s+\d+)\s*[-–—]?\s*(.*)$', 1, 'chapter'),
            (r'^(अध्याय\s+[IVXLCDM]+|अध्याय\s+\d+)\s*[-–—]?\s*(.*)$', 1, 'chapter'),
            
            # Section patterns
            (r'^(\d+\.\s*|\d+\s+)(.*)$', 2, 'section'),
            (r'^(Section\s+\d+[A-Z]*\.?\s*|\d+[A-Z]*\.?\s*)[-–—]?\s*(.*)$', 2, 'section'),
            (r'^(धारा\s+\d+[A-Z]*\.?\s*)[-–—]?\s*(.*)$', 2, 'section'),
            
            # Sub-section patterns
            (r'^(\(\d+\)\s*|\d+\.\d+\s*)(.*)$', 3, 'subsection'),
            (r'^(\([a-z]\)\s*|\([i-x]+\)\s*)(.*)$', 4, 'clause'),
            
            # Article patterns
            (r'^(Article\s+\d+[A-Z]*\.?\s*|\d+[A-Z]*\.?\s*)[-–—]?\s*(.*)$', 2, 'article'),
            (r'^(अनुच्छेद\s+\d+[A-Z]*\.?\s*)[-–—]?\s*(.*)$', 2, 'article'),
            
            # Part patterns
            (r'^(PART\s+[IVXLCDM]+|Part\s+\d+)\s*[-–—]?\s*(.*)$', 1, 'part'),
            (r'^(भाग\s+[IVXLCDM]+|भाग\s+\d+)\s*[-–—]?\s*(.*)$', 1, 'part'),
            
            # Schedule patterns
            (r'^(SCHEDULE\s+[IVXLCDM]+|Schedule\s+\d+|THE\s+SCHEDULE)\s*[-–—]?\s*(.*)$', 1, 'schedule'),
            (r'^(अनुसूची\s+[IVXLCDM]+|अनुसूची\s+\d+)\s*[-–—]?\s*(.*)$', 1, 'schedule'),
            
            # Rule patterns
            (r'^(Rule\s+\d+[A-Z]*\.?\s*|\d+[A-Z]*\.?\s*)[-–—]?\s*(.*)$', 2, 'rule'),
            (r'^(नियम\s+\d+[A-Z]*\.?\s*)[-–—]?\s*(.*)$', 2, 'rule'),
        ]
        
        # Compile patterns
        self.compiled_patterns = [
            (re.compile(pattern, re.MULTILINE | re.IGNORECASE), level, section_type)
            for pattern, level, section_type in self.section_patterns
        ]
    
    def split_document(self, text: str, title: str = "") -> List[Section]:
        """Split document text into sections."""
        if not text or not text.strip():
            logger.warning("Empty text provided for section splitting")
            return []
        
        # Clean text
        text = self._clean_text(text)
        lines = text.split('\n')
        
        # Find sections
        sections = self._identify_sections(lines)
        
        # If no sections found, create single section
        if not sections:
            logger.info("No sections identified, creating single section")
            sections = [Section(
                section_number="1",
                title=title or "Full Document",
                text=text,
                order_index=0,
                level=1
            )]
        
        # Post-process sections
        sections = self._post_process_sections(sections)
        
        logger.info(f"Split document into {len(sections)} sections")
        return sections
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove excessive whitespace
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        return text.strip()
    
    def _identify_sections(self, lines: List[str]) -> List[Section]:
        """Identify sections from lines of text."""
        sections = []
        current_section = None
        current_text = []
        order_index = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_text:
                    current_text.append('')
                continue
            
            # Check if line matches section pattern
            section_match = self._match_section_pattern(line)
            
            if section_match:
                # Save previous section
                if current_section:
                    current_section.text = '\n'.join(current_text).strip()
                    sections.append(current_section)
                
                # Start new section
                section_number, title, level, section_type = section_match
                current_section = Section(
                    section_number=section_number,
                    title=title,
                    text="",
                    order_index=order_index,
                    level=level
                )
                current_text = []
                order_index += 1
            else:
                # Add line to current section
                if current_text or line.strip():
                    current_text.append(line)
        
        # Save last section
        if current_section:
            current_section.text = '\n'.join(current_text).strip()
            sections.append(current_section)
        
        return sections
    
    def _match_section_pattern(self, line: str) -> Optional[Tuple[str, str, int, str]]:
        """Check if line matches any section pattern."""
        for pattern, level, section_type in self.compiled_patterns:
            match = pattern.match(line)
            if match:
                groups = match.groups()
                if len(groups) >= 2:
                    section_number = groups[0].strip()
                    title = groups[1].strip() if groups[1] else ""
                    return section_number, title, level, section_type
        return None
    
    def _post_process_sections(self, sections: List[Section]) -> List[Section]:
        """Post-process sections."""
        if not sections:
            return sections
        
        # Build hierarchy
        section_stack = []
        
        for section in sections:
            while section_stack and section_stack[-1].level >= section.level:
                section_stack.pop()
            
            if section_stack:
                section.parent_section_id = str(section_stack[-1].order_index)
            
            section_stack.append(section)
        
        # Clean up empty sections
        sections = [s for s in sections if s.text.strip()]
        
        return sections

# Global section splitter instance
section_splitter = SectionSplitter()

def split_document(text: str, title: str = "") -> List[Dict[str, Any]]:
    """Split document into sections (convenience function)."""
    sections = section_splitter.split_document(text, title)
    return [section.to_dict() for section in sections]