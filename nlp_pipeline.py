"""
NLP processing pipeline for legislation documents.
"""

import os
import re
import logging
from typing import List, Dict, Any, Tuple
from collections import Counter
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

# Try to import NLP libraries
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logger.warning("spaCy not available")

try:
    from rake_nltk import Rake
    RAKE_AVAILABLE = True
except ImportError:
    RAKE_AVAILABLE = False
    logger.warning("RAKE not available")

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("scikit-learn not available")

try:
    from langdetect import detect
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False
    logger.warning("langdetect not available")

try:
    import nltk
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
except:
    pass

class NLPPipeline:
    """Handles all NLP processing for documents."""
    
    def __init__(self, use_openai: bool = None):
        """Initialize NLP pipeline."""
        # Load spaCy model
        self.nlp_en = None
        if SPACY_AVAILABLE:
            try:
                self.nlp_en = spacy.load('en_core_web_sm')
                logger.info("Loaded spaCy English model")
            except OSError:
                logger.warning("English spaCy model not found")
        
        # Initialize RAKE
        self.rake = Rake() if RAKE_AVAILABLE else None
        
        # Check OpenAI
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.use_openai = use_openai if use_openai is not None else bool(self.openai_api_key)
        
        if self.use_openai and self.openai_api_key:
            try:
                import openai
                openai.api_key = self.openai_api_key
                self.openai = openai
                logger.info("OpenAI configured")
            except ImportError:
                self.use_openai = False
                logger.warning("OpenAI package not available")
    
    def detect_language(self, text: str) -> str:
        """Detect document language."""
        if not LANGDETECT_AVAILABLE or not text:
            return 'en'
        
        try:
            # Use first 1000 characters for detection
            sample = text[:1000]
            lang = detect(sample)
            logger.info(f"Detected language: {lang}")
            return lang
        except Exception as e:
            logger.error(f"Language detection failed: {e}")
            return 'en'
    
    def extract_entities(self, text: str, document_id: str = None) -> List[Dict[str, Any]]:
        """Extract named entities using spaCy."""
        if not self.nlp_en or not text:
            return []
        
        entities = []
        
        try:
            # Process text with spaCy
            doc = self.nlp_en(text[:1000000])  # Limit to 1M chars
            
            for ent in doc.ents:
                # Map spaCy entity types to our schema
                entity_type = self._map_entity_type(ent.label_)
                
                entities.append({
                    'entity_text': ent.text,
                    'entity_type': entity_type,
                    'start_char': ent.start_char,
                    'end_char': ent.end_char,
                    'confidence': 0.8,  # spaCy doesn't provide confidence
                    'context': text[max(0, ent.start_char-50):min(len(text), ent.end_char+50)]
                })
            
            logger.info(f"Extracted {len(entities)} entities")
            
        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
        
        return entities
    
    def _map_entity_type(self, spacy_label: str) -> str:
        """Map spaCy entity labels to our schema."""
        mapping = {
            'PERSON': 'PERSON',
            'ORG': 'ORG',
            'GPE': 'LOCATION',
            'LOC': 'LOCATION',
            'DATE': 'DATE',
            'TIME': 'TIME',
            'MONEY': 'MONEY',
            'PERCENT': 'PERCENT',
            'LAW': 'LAW',
            'NORP': 'ORG',
            'FAC': 'LOCATION',
        }
        return mapping.get(spacy_label, 'MISC')
    
    def extract_citations(self, text: str, document_id: str = None) -> List[Dict[str, Any]]:
        """Extract legal citations from text."""
        citations = []
        
        # Citation patterns for Indian legislation
        patterns = [
            # "Act Name, Year" or "Act Name Year"
            r'\b([A-Z][A-Za-z\s]+(?:Act|Code|Rules?|Regulations?|Order|Ordinance)),?\s+(\d{4})\b',
            # "Section X of Act Name"
            r'\b(?:Section|Article|Rule)\s+(\d+[A-Z]*)\s+of\s+([A-Za-z\s]+(?:Act|Code))\b',
            # "Act Name (Year)"
            r'\b([A-Z][A-Za-z\s]+(?:Act|Code|Rules?))\s*\((\d{4})\)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                cited_text = match.group(0)
                
                citations.append({
                    'cited_text': cited_text,
                    'citation_type': 'Reference',
                    'start_char': match.start(),
                    'end_char': match.end(),
                    'context': text[max(0, match.start()-100):min(len(text), match.end()+100)],
                    'confidence': 0.7
                })
        
        logger.info(f"Extracted {len(citations)} citations")
        return citations
    
    def extract_keywords(self, text: str, max_keywords: int = 20) -> List[str]:
        """Extract keywords using RAKE or TF-IDF."""
        if not text:
            return []
        
        keywords = []
        
        try:
            if self.rake:
                # Use RAKE
                self.rake.extract_keywords_from_text(text)
                keywords = self.rake.get_ranked_phrases()[:max_keywords]
            elif SKLEARN_AVAILABLE:
                # Use TF-IDF
                vectorizer = TfidfVectorizer(max_features=max_keywords, stop_words='english')
                try:
                    tfidf_matrix = vectorizer.fit_transform([text])
                    keywords = vectorizer.get_feature_names_out().tolist()
                except:
                    keywords = []
            
            logger.info(f"Extracted {len(keywords)} keywords")
            
        except Exception as e:
            logger.error(f"Keyword extraction failed: {e}")
        
        return keywords[:max_keywords]
    
    def generate_summary(self, text: str, max_length: int = 500) -> str:
        """Generate document summary."""
        if not text:
            return ""
        
        # Try OpenAI first if available
        if self.use_openai and self.openai_api_key:
            try:
                summary = self._summarize_with_openai(text, max_length)
                if summary:
                    return summary
            except Exception as e:
                logger.warning(f"OpenAI summarization failed: {e}")
        
        # Fall back to extractive summarization
        return self._extractive_summary(text, max_length)
    
    def _summarize_with_openai(self, text: str, max_length: int) -> str:
        """Summarize using OpenAI API."""
        try:
            # Truncate text if too long
            max_input = 3000
            if len(text) > max_input:
                text = text[:max_input] + "..."
            
            response = self.openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a legal document summarizer. Provide concise, accurate summaries."},
                    {"role": "user", "content": f"Summarize this legislation document in {max_length} characters or less:\n\n{text}"}
                ],
                max_tokens=max_length // 4,
                temperature=0.3
            )
            
            summary = response.choices[0].message.content.strip()
            logger.info("Generated summary using OpenAI")
            return summary
            
        except Exception as e:
            logger.error(f"OpenAI summarization error: {e}")
            return ""
    
    def _extractive_summary(self, text: str, max_length: int) -> str:
        """Simple extractive summarization."""
        try:
            # Split into sentences
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            
            if not sentences:
                return text[:max_length]
            
            # Take first few sentences
            summary = ""
            for sentence in sentences[:5]:
                if len(summary) + len(sentence) < max_length:
                    summary += sentence + ". "
                else:
                    break
            
            logger.info("Generated extractive summary")
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Extractive summarization failed: {e}")
            return text[:max_length]
    
    def process_document(self, text: str, document_id: str = None) -> Dict[str, Any]:
        """Process document with full NLP pipeline."""
        logger.info(f"Processing document with NLP pipeline")
        
        result = {
            'language': self.detect_language(text),
            'entities': self.extract_entities(text, document_id),
            'citations': self.extract_citations(text, document_id),
            'keywords': self.extract_keywords(text),
            'summary': self.generate_summary(text)
        }
        
        logger.info(f"NLP processing complete: {len(result['entities'])} entities, "
                   f"{len(result['citations'])} citations, {len(result['keywords'])} keywords")
        
        return result

# Global NLP pipeline instance
nlp_pipeline = NLPPipeline()

def process_document(text: str, **kwargs) -> Dict[str, Any]:
    """Process document with NLP (convenience function)."""
    return nlp_pipeline.process_document(text, **kwargs)