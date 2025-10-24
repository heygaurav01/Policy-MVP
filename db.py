"""
Database models and utilities for the Legislation & Policy Ingestion Pipeline.
"""

import os
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy import (
    create_engine, Column, String, Text, DateTime, Boolean, Integer, 
    Float, Date, ForeignKey, ARRAY, LargeBinary, JSON, Index, func
)
from sqlalchemy.dialects.postgresql import UUID, TSVECTOR
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()

class Jurisdiction(Base):
    __tablename__ = 'jurisdictions'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    code = Column(String(10), unique=True)
    country = Column(String(100), nullable=False, default='India')
    level = Column(String(50), nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey('jurisdictions.id'))
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relationships
    parent = relationship("Jurisdiction", remote_side=[id])
    sources = relationship("Source", back_populates="jurisdiction")
    documents = relationship("Document", back_populates="jurisdiction")

class Source(Base):
    __tablename__ = 'sources'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    base_url = Column(String(500))
    source_type = Column(String(50), nullable=False)
    jurisdiction_id = Column(UUID(as_uuid=True), ForeignKey('jurisdictions.id'))
    is_active = Column(Boolean, default=True)
    scraping_config = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relationships
    jurisdiction = relationship("Jurisdiction", back_populates="sources")
    documents = relationship("Document", back_populates="source")

class Document(Base):
    __tablename__ = 'documents'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(1000), nullable=False)
    doc_type = Column(String(50), nullable=False)
    jurisdiction_id = Column(UUID(as_uuid=True), ForeignKey('jurisdictions.id'))
    source_id = Column(UUID(as_uuid=True), ForeignKey('sources.id'))
    
    # Dates
    enactment_date = Column(Date)
    effective_date = Column(Date)
    last_amended = Column(Date)
    date_precision = Column(String(20), default='day')
    
    # Document metadata
    status = Column(String(50), default='Active')
    version = Column(String(50))
    language = Column(String(10), default='en')
    format = Column(String(20), nullable=False)
    
    # Content
    full_text = Column(Text, nullable=False)
    summary = Column(Text)
    keywords = Column(ARRAY(Text))
    
    # Source tracking
    source_url = Column(String(1000))
    fetch_date = Column(DateTime(timezone=True), default=func.now())
    checksum = Column(String(64), nullable=False)
    raw_blob = Column(LargeBinary)
    
    # Processing metadata
    extraction_confidence = Column(Float, default=0.0)
    processing_status = Column(String(50), default='Pending')
    notes = Column(Text)
    
    # Full-text search
    search_vector = Column(TSVECTOR)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relationships
    jurisdiction = relationship("Jurisdiction", back_populates="documents")
    source = relationship("Source", back_populates="documents")
    sections = relationship("Section", back_populates="document", cascade="all, delete-orphan")
    entities = relationship("Entity", back_populates="document", cascade="all, delete-orphan")
    source_citations = relationship("Citation", foreign_keys="Citation.source_document_id", back_populates="source_document")
    target_citations = relationship("Citation", foreign_keys="Citation.target_document_id", back_populates="target_document")
    audit_logs = relationship("ExtractionAudit", back_populates="document", cascade="all, delete-orphan")

class Section(Base):
    __tablename__ = 'sections'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id'), nullable=False)
    section_number = Column(String(50))
    title = Column(String(500))
    text = Column(Text, nullable=False)
    parent_section_id = Column(UUID(as_uuid=True), ForeignKey('sections.id'))
    order_index = Column(Integer, nullable=False)
    level = Column(Integer, default=1)
    checksum = Column(String(64), nullable=False)
    
    # Full-text search
    search_vector = Column(TSVECTOR)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="sections")
    parent_section = relationship("Section", remote_side=[id])
    child_sections = relationship("Section", back_populates="parent_section")
    entities = relationship("Entity", back_populates="section", cascade="all, delete-orphan")
    source_citations = relationship("Citation", foreign_keys="Citation.source_section_id", back_populates="source_section")
    target_citations = relationship("Citation", foreign_keys="Citation.target_section_id", back_populates="target_section")

class Entity(Base):
    __tablename__ = 'entities'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id'))
    section_id = Column(UUID(as_uuid=True), ForeignKey('sections.id'))
    entity_text = Column(String(500), nullable=False)
    entity_type = Column(String(50), nullable=False)
    start_char = Column(Integer)
    end_char = Column(Integer)
    confidence = Column(Float, default=0.0)
    context = Column(Text)
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="entities")
    section = relationship("Section", back_populates="entities")

class Citation(Base):
    __tablename__ = 'citations'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id'), nullable=False)
    source_section_id = Column(UUID(as_uuid=True), ForeignKey('sections.id'))
    cited_text = Column(String(1000), nullable=False)
    citation_type = Column(String(50), default='Reference')
    
    # Target document (if found)
    target_document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id'))
    target_section_id = Column(UUID(as_uuid=True), ForeignKey('sections.id'))
    
    # Position in source
    start_char = Column(Integer)
    end_char = Column(Integer)
    context = Column(Text)
    confidence = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    # Relationships
    source_document = relationship("Document", foreign_keys=[source_document_id], back_populates="source_citations")
    source_section = relationship("Section", foreign_keys=[source_section_id], back_populates="source_citations")
    target_document = relationship("Document", foreign_keys=[target_document_id], back_populates="target_citations")
    target_section = relationship("Section", foreign_keys=[target_section_id], back_populates="target_citations")

class ExtractionAudit(Base):
    __tablename__ = 'extraction_audit'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id'), nullable=False)
    extraction_method = Column(String(50), nullable=False)
    success = Column(Boolean, nullable=False)
    error_message = Column(Text)
    processing_time_seconds = Column(Float)
    text_length = Column(Integer)
    confidence_score = Column(Float)
    metadata_extracted = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="audit_logs")

# Database connection and session management
class DatabaseManager:
    def __init__(self, database_url: str = None):
        self.database_url = database_url or os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/legislation_db')
        self.engine = create_engine(self.database_url, echo=False, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def get_session(self) -> Session:
        """Get a database session."""
        return self.SessionLocal()
    
    def init_db(self):
        """Initialize database tables."""
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created successfully")
    
    def get_or_create_jurisdiction(self, session: Session, name: str, code: str = None, level: str = 'State') -> Jurisdiction:
        """Get or create a jurisdiction."""
        jurisdiction = session.query(Jurisdiction).filter_by(name=name).first()
        if not jurisdiction:
            jurisdiction = Jurisdiction(name=name, code=code, level=level)
            session.add(jurisdiction)
            session.commit()
            logger.info(f"Created jurisdiction: {name}")
        return jurisdiction
    
    def get_or_create_source(self, session: Session, name: str, source_type: str = 'Manual', 
                           jurisdiction_id: uuid.UUID = None) -> Source:
        """Get or create a source."""
        source = session.query(Source).filter_by(name=name).first()
        if not source:
            source = Source(name=name, source_type=source_type, jurisdiction_id=jurisdiction_id)
            session.add(source)
            session.commit()
            logger.info(f"Created source: {name}")
        return source
    
    def create_document(self, session: Session, **kwargs) -> Document:
        """Create a new document."""
        document = Document(**kwargs)
        session.add(document)
        session.commit()
        session.refresh(document)
        logger.info(f"Created document: {document.title}")
        return document
    
    def create_sections(self, session: Session, document_id: uuid.UUID, sections_data: List[Dict[str, Any]]) -> List[Section]:
        """Create sections for a document."""
        sections = []
        for section_data in sections_data:
            section = Section(document_id=document_id, **section_data)
            session.add(section)
            sections.append(section)
        session.commit()
        logger.info(f"Created {len(sections)} sections for document {document_id}")
        return sections
    
    def create_entities(self, session: Session, entities_data: List[Dict[str, Any]]) -> List[Entity]:
        """Create entities."""
        entities = []
        for entity_data in entities_data:
            entity = Entity(**entity_data)
            session.add(entity)
            entities.append(entity)
        session.commit()
        logger.info(f"Created {len(entities)} entities")
        return entities
    
    def create_citations(self, session: Session, citations_data: List[Dict[str, Any]]) -> List[Citation]:
        """Create citations."""
        citations = []
        for citation_data in citations_data:
            citation = Citation(**citation_data)
            session.add(citation)
            citations.append(citation)
        session.commit()
        logger.info(f"Created {len(citations)} citations")
        return citations
    
    def create_audit_log(self, session: Session, **kwargs) -> ExtractionAudit:
        """Create an extraction audit log."""
        audit = ExtractionAudit(**kwargs)
        session.add(audit)
        session.commit()
        return audit
    
    def get_document_by_checksum(self, session: Session, checksum: str, source_id: uuid.UUID = None) -> Optional[Document]:
        """Get document by checksum."""
        query = session.query(Document).filter_by(checksum=checksum)
        if source_id:
            query = query.filter_by(source_id=source_id)
        return query.first()
    
    def get_document_by_id(self, session: Session, document_id: uuid.UUID) -> Optional[Document]:
        """Get document by ID."""
        return session.query(Document).filter_by(id=document_id).first()
    
    def search_documents(self, session: Session, query: str, limit: int = 50) -> List[Document]:
        """Full-text search documents."""
        from sqlalchemy import text
        sql = text("""
            SELECT * FROM documents 
            WHERE search_vector @@ plainto_tsquery('english', :query)
            ORDER BY ts_rank(search_vector, plainto_tsquery('english', :query)) DESC
            LIMIT :limit
        """)
        result = session.execute(sql, {'query': query, 'limit': limit})
        return [session.query(Document).get(row[0]) for row in result]
    
    def get_document_stats(self, session: Session) -> Dict[str, Any]:
        """Get document statistics."""
        total_docs = session.query(Document).count()
        by_type = dict(session.query(Document.doc_type, func.count(Document.id)).group_by(Document.doc_type).all())
        by_status = dict(session.query(Document.status, func.count(Document.id)).group_by(Document.status).all())
        
        return {
            'total_documents': total_docs,
            'by_type': by_type,
            'by_status': by_status
        }
    
    def get_all_documents(self, session: Session, limit: int = 100, offset: int = 0) -> List[Document]:
        """Get all documents with pagination."""
        return session.query(Document).order_by(Document.created_at.desc()).limit(limit).offset(offset).all()

# Global database manager instance
db_manager = DatabaseManager()

def init_db():
    """Initialize the database."""
    db_manager.init_db()

def get_session() -> Session:
    """Get a database session."""
    return db_manager.get_session()