"""
Flask web application for Legislation & Policy Ingestion Pipeline.
"""

import os
import json
import uuid
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import logging

# Load environment
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our modules
from db import db_manager, Document, Section, Entity, Citation
from text_extractors import text_extractor
from section_splitter import section_splitter
from nlp_pipeline import nlp_pipeline
from metadata_extractor import metadata_extractor

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

CORS(app)

# Ensure upload folder exists
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)

# Routes
@app.route('/')
def index():
    """Home page."""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page."""
    return render_template('dashboard.html')

@app.route('/upload')
def upload_page():
    """Upload page."""
    return render_template('upload.html')

@app.route('/search')
def search_page():
    """Search page."""
    return render_template('search.html')

@app.route('/document/<document_id>')
def document_detail(document_id):
    """Document detail page."""
    return render_template('document.html', document_id=document_id)

# API Routes
@app.route('/api/documents', methods=['GET'])
def get_documents():
    """Get all documents."""
    try:
        session = db_manager.get_session()
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        offset = (page - 1) * per_page
        
        documents = db_manager.get_all_documents(session, limit=per_page, offset=offset)
        total = session.query(Document).count()
        
        result = {
            'documents': [
                {
                    'id': str(doc.id),
                    'title': doc.title,
                    'doc_type': doc.doc_type,
                    'status': doc.status,
                    'language': doc.language,
                    'enactment_date': doc.enactment_date.isoformat() if doc.enactment_date else None,
                    'created_at': doc.created_at.isoformat(),
                    'summary': doc.summary[:200] if doc.summary else '',
                    'keywords': doc.keywords[:5] if doc.keywords else []
                }
                for doc in documents
            ],
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        }
        
        session.close()
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error getting documents: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/documents/<document_id>', methods=['GET'])
def get_document(document_id):
    """Get document details."""
    try:
        session = db_manager.get_session()
        doc = db_manager.get_document_by_id(session, uuid.UUID(document_id))
        
        if not doc:
            return jsonify({'error': 'Document not found'}), 404
        
        # Get sections
        sections = session.query(Section).filter_by(document_id=doc.id).order_by(Section.order_index).all()
        
        # Get entities
        entities = session.query(Entity).filter_by(document_id=doc.id).limit(100).all()
        
        # Get citations
        citations = session.query(Citation).filter_by(source_document_id=doc.id).limit(50).all()
        
        result = {
            'id': str(doc.id),
            'title': doc.title,
            'doc_type': doc.doc_type,
            'status': doc.status,
            'language': doc.language,
            'format': doc.format,
            'version': doc.version,
            'enactment_date': doc.enactment_date.isoformat() if doc.enactment_date else None,
            'effective_date': doc.effective_date.isoformat() if doc.effective_date else None,
            'last_amended': doc.last_amended.isoformat() if doc.last_amended else None,
            'full_text': doc.full_text,
            'summary': doc.summary,
            'keywords': doc.keywords,
            'source_url': doc.source_url,
            'extraction_confidence': doc.extraction_confidence,
            'created_at': doc.created_at.isoformat(),
            'sections': [
                {
                    'id': str(s.id),
                    'section_number': s.section_number,
                    'title': s.title,
                    'text': s.text,
                    'level': s.level,
                    'order_index': s.order_index
                }
                for s in sections
            ],
            'entities': [
                {
                    'text': e.entity_text,
                    'type': e.entity_type,
                    'confidence': e.confidence
                }
                for e in entities
            ],
            'citations': [
                {
                    'text': c.cited_text,
                    'type': c.citation_type,
                    'confidence': c.confidence
                }
                for c in citations
            ]
        }
        
        session.close()
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error getting document: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search():
    """Search documents."""
    try:
        query = request.args.get('q', '')
        
        if not query:
            return jsonify({'documents': []})
        
        session = db_manager.get_session()
        documents = db_manager.search_documents(session, query, limit=50)
        
        result = {
            'documents': [
                {
                    'id': str(doc.id),
                    'title': doc.title,
                    'doc_type': doc.doc_type,
                    'status': doc.status,
                    'summary': doc.summary[:200] if doc.summary else '',
                    'created_at': doc.created_at.isoformat()
                }
                for doc in documents if doc
            ]
        }
        
        session.close()
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error searching: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get statistics."""
    try:
        session = db_manager.get_session()
        stats = db_manager.get_document_stats(session)
        
        # Get additional stats
        from sqlalchemy import func
        from db import ExtractionAudit
        
        total_sections = session.query(Section).count()
        total_entities = session.query(Entity).count()
        total_citations = session.query(Citation).count()
        
        method_stats = session.query(
            ExtractionAudit.extraction_method,
            func.count(ExtractionAudit.id).label('count')
        ).group_by(ExtractionAudit.extraction_method).all()
        
        result = {
            'total_documents': stats['total_documents'],
            'total_sections': total_sections,
            'total_entities': total_entities,
            'total_citations': total_citations,
            'by_type': stats['by_type'],
            'by_status': stats['by_status'],
            'extraction_methods': {method: count for method, count in method_stats}
        }
        
        session.close()
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_document():
    """Upload and process a document."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.endswith('.pdf'):
            return jsonify({'error': 'Only PDF files are supported'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = Path(app.config['UPLOAD_FOLDER']) / filename
        file.save(filepath)
        
        # Process document
        session = db_manager.get_session()
        
        try:
            # Get default jurisdiction and source
            jurisdiction = db_manager.get_or_create_jurisdiction(session, 'India', 'IN', 'Federal')
            source = db_manager.get_or_create_source(session, 'Web Upload', 'Manual', jurisdiction.id)
            
            # Calculate checksum
            checksum = text_extractor.calculate_checksum(str(filepath))
            
            # Check if already exists
            existing = db_manager.get_document_by_checksum(session, checksum, source.id)
            if existing:
                return jsonify({
                    'message': 'Document already exists',
                    'document_id': str(existing.id)
                })
            
            # Extract text
            text, method = text_extractor.extract_text(str(filepath))
            
            if not text or len(text) < 50:
                return jsonify({'error': 'Could not extract text from PDF'}), 400
            
            # Extract metadata
            metadata = metadata_extractor.extract_metadata(text, filename)
            
            # Split sections
            sections_objects = section_splitter.split_document(text, metadata.get('title', ''))
            
            # Convert Section objects to dictionaries
            sections_data = [section.to_dict() for section in sections_objects]
            
            # Run NLP
            nlp_results = nlp_pipeline.process_document(text)
            
            # Create document
            doc = db_manager.create_document(
                session,
                title=metadata.get('title', filename),
                doc_type=metadata.get('doc_type', 'Policy'),
                jurisdiction_id=jurisdiction.id,
                source_id=source.id,
                enactment_date=metadata.get('enactment_date'),
                status=metadata.get('status', 'Active'),
                language=nlp_results.get('language', 'en'),
                format='PDF',
                full_text=text,
                summary=nlp_results.get('summary', ''),
                keywords=nlp_results.get('keywords', []),
                checksum=checksum,
                extraction_confidence=0.8,
                processing_status='Completed'
            )
            
            # Create sections
            if sections_data:
                db_manager.create_sections(session, doc.id, sections_data)
            
            # Create entities
            if nlp_results.get('entities'):
                entities_with_doc_id = [
                    {**entity, 'document_id': doc.id}
                    for entity in nlp_results['entities'][:100]  # Limit to 100
                ]
                db_manager.create_entities(session, entities_with_doc_id)
            
            # Create citations
            if nlp_results.get('citations'):
                citations_with_doc_id = [
                    {**citation, 'source_document_id': doc.id}
                    for citation in nlp_results['citations'][:50]  # Limit to 50
                ]
                db_manager.create_citations(session, citations_with_doc_id)
            
            return jsonify({
                'message': 'Document uploaded and processed successfully',
                'document_id': str(doc.id),
                'title': doc.title
            })
            
        finally:
            session.close()
            # Clean up uploaded file
            if filepath.exists():
                filepath.unlink()
        
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', '1') == '1'
    app.run(host='0.0.0.0', port=port, debug=debug)