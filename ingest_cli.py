"""
CLI for legislation document ingestion.
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import click
from tqdm import tqdm
from dotenv import load_dotenv
import zipfile
import shutil
import uuid

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.getenv('LOG_FILE', 'logs/ingestion.log'))
    ]
)
logger = logging.getLogger(__name__)

# Import our modules
from db import db_manager, Document
from text_extractors import text_extractor
from section_splitter import section_splitter
from nlp_pipeline import nlp_pipeline
from metadata_extractor import metadata_extractor

@click.group()
def cli():
    """Legislation & Policy Ingestion Pipeline CLI"""
    # Ensure logs directory exists
    Path('logs').mkdir(exist_ok=True)
    pass

@cli.command()
@click.option('--data', type=click.Path(exists=True), help='Path to data folder')
@click.option('--zip', 'zip_file', type=click.Path(exists=True), help='Path to data.zip file')
@click.option('--url-list', type=click.Path(exists=True), help='Path to html_links.json')
def run(data, zip_file, url_list):
    """Run document ingestion."""
    click.echo("🏛️  Legislation & Policy Ingestion Pipeline")
    click.echo("=" * 50)
    
    # Determine input source
    if zip_file:
        click.echo(f"📦 Extracting zip file: {zip_file}")
        data_dir = extract_zip(zip_file)
    elif data:
        data_dir = Path(data)
    else:
        click.echo("❌ Error: Please provide --data or --zip option")
        sys.exit(1)
    
    # Load metadata seed if exists
    metadata_seed_file = data_dir / 'metadata_seed.json'
    metadata_seed = {}
    if metadata_seed_file.exists():
        with open(metadata_seed_file, 'r') as f:
            metadata_seed = json.load(f)
        click.echo(f"📋 Loaded metadata seed with {len(metadata_seed)} entries")
    
    # Find PDF files
    pdf_dir = data_dir / 'pdfs'
    if not pdf_dir.exists():
        pdf_dir = data_dir
    
    pdf_files = list(pdf_dir.glob('*.pdf'))
    
    if not pdf_files:
        click.echo(f"⚠️  No PDF files found in {pdf_dir}")
        return
    
    click.echo(f"📄 Found {len(pdf_files)} PDF files")
    
    # Process each PDF
    session = db_manager.get_session()
    
    try:
        # Get or create default jurisdiction and source
        jurisdiction = db_manager.get_or_create_jurisdiction(session, 'India', 'IN', 'Federal')
        source = db_manager.get_or_create_source(session, 'Manual Upload', 'Manual', jurisdiction.id)
        
        with tqdm(total=len(pdf_files), desc="Processing documents") as pbar:
            for pdf_file in pdf_files:
                try:
                    process_document(session, pdf_file, source.id, jurisdiction.id, 
                                   metadata_seed.get(pdf_file.name, {}))
                    pbar.update(1)
                except Exception as e:
                    logger.error(f"Failed to process {pdf_file.name}: {e}")
                    pbar.update(1)
                    continue
        
        click.echo("\n✅ Ingestion complete!")
        
        # Show statistics
        stats = db_manager.get_document_stats(session)
        click.echo(f"\n📊 Statistics:")
        click.echo(f"  Total documents: {stats['total_documents']}")
        click.echo(f"  By type: {stats['by_type']}")
        click.echo(f"  By status: {stats['by_status']}")
        
    finally:
        session.close()

def process_document(session, pdf_file: Path, source_id: uuid.UUID, 
                    jurisdiction_id: uuid.UUID, metadata_override: Dict[str, Any]):
    """Process a single document."""
    logger.info(f"Processing: {pdf_file.name}")
    
    # Calculate checksum
    checksum = text_extractor.calculate_checksum(str(pdf_file))
    
    # Check if already processed
    existing = db_manager.get_document_by_checksum(session, checksum, source_id)
    if existing:
        logger.info(f"Document already exists: {pdf_file.name}")
        return
    
    # Extract text
    import time
    start_time = time.time()
    text, method = text_extractor.extract_text(str(pdf_file))
    processing_time = time.time() - start_time
    
    if not text or len(text) < 50:
        logger.warning(f"Insufficient text extracted from {pdf_file.name}")
        # Create audit log for failure
        doc = db_manager.create_document(
            session,
            title=pdf_file.stem,
            doc_type='Policy',
            jurisdiction_id=jurisdiction_id,
            source_id=source_id,
            format='PDF',
            full_text=text or "No text extracted",
            checksum=checksum,
            processing_status='Failed'
        )
        db_manager.create_audit_log(
            session,
            document_id=doc.id,
            extraction_method=method,
            success=False,
            error_message="Insufficient text extracted",
            processing_time_seconds=processing_time,
            text_length=len(text)
        )
        return
    
    # Extract metadata
    metadata = metadata_extractor.extract_metadata(text, pdf_file.name, metadata_override)
    
    # Split into sections
    sections_objects = section_splitter.split_document(text, metadata.get('title', ''))
    
    # Convert Section objects to dictionaries
    sections_data = [section.to_dict() for section in sections_objects]
    
    # Run NLP processing
    nlp_results = nlp_pipeline.process_document(text)
    
    # Create document
    doc = db_manager.create_document(
        session,
        title=metadata.get('title', pdf_file.stem),
        doc_type=metadata.get('doc_type', 'Policy'),
        jurisdiction_id=jurisdiction_id,
        source_id=source_id,
        enactment_date=metadata.get('enactment_date'),
        effective_date=metadata.get('effective_date'),
        last_amended=metadata.get('last_amended'),
        date_precision=metadata.get('date_precision', 'day'),
        status=metadata.get('status', 'Active'),
        version=metadata.get('version'),
        language=nlp_results.get('language', 'en'),
        format='PDF',
        full_text=text,
        summary=nlp_results.get('summary', ''),
        keywords=nlp_results.get('keywords', []),
        source_url=metadata.get('source_url'),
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
            for entity in nlp_results['entities']
        ]
        db_manager.create_entities(session, entities_with_doc_id)
    
    # Create citations
    if nlp_results.get('citations'):
        citations_with_doc_id = [
            {**citation, 'source_document_id': doc.id}
            for citation in nlp_results['citations']
        ]
        db_manager.create_citations(session, citations_with_doc_id)
    
    # Create audit log
    db_manager.create_audit_log(
        session,
        document_id=doc.id,
        extraction_method=method,
        success=True,
        processing_time_seconds=processing_time,
        text_length=len(text),
        confidence_score=0.8,
        metadata_extracted=metadata
    )
    
    logger.info(f"Successfully processed: {pdf_file.name}")

@cli.command()
@click.option('--id', 'document_id', required=True, help='Document UUID to reprocess')
def reprocess(document_id):
    """Reprocess a specific document."""
    click.echo(f"🔄 Reprocessing document: {document_id}")
    
    session = db_manager.get_session()
    
    try:
        # Get document
        doc = db_manager.get_document_by_id(session, uuid.UUID(document_id))
        
        if not doc:
            click.echo(f"❌ Document not found: {document_id}")
            return
        
        click.echo(f"📄 Found document: {doc.title}")
        
        # Update processing status
        doc.processing_status = 'Reprocessing'
        session.commit()
        
        # Reprocess (simplified - would need original file)
        click.echo("⚠️  Note: Reprocessing requires original file")
        click.echo("✅ Document marked for reprocessing")
        
    finally:
        session.close()

@cli.command()
def stats():
    """Show ingestion statistics."""
    click.echo("📊 Ingestion Statistics")
    click.echo("=" * 50)
    
    session = db_manager.get_session()
    
    try:
        stats = db_manager.get_document_stats(session)
        
        click.echo(f"\n📄 Total Documents: {stats['total_documents']}")
        
        click.echo(f"\n📋 By Type:")
        for doc_type, count in stats['by_type'].items():
            click.echo(f"  {doc_type}: {count}")
        
        click.echo(f"\n✅ By Status:")
        for status, count in stats['by_status'].items():
            click.echo(f"  {status}: {count}")
        
        # Get extraction method stats
        from sqlalchemy import func
        from db import ExtractionAudit
        
        method_stats = session.query(
            ExtractionAudit.extraction_method,
            func.count(ExtractionAudit.id).label('count'),
            func.avg(ExtractionAudit.processing_time_seconds).label('avg_time')
        ).group_by(ExtractionAudit.extraction_method).all()
        
        click.echo(f"\n🔧 Extraction Methods:")
        for method, count, avg_time in method_stats:
            click.echo(f"  {method}: {count} documents (avg {avg_time:.2f}s)")
        
    finally:
        session.close()

def extract_zip(zip_path: str) -> Path:
    """Extract zip file to work directory."""
    work_dir = Path('work')
    work_dir.mkdir(exist_ok=True)
    
    extract_dir = work_dir / 'data'
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
    
    return extract_dir

if __name__ == '__main__':
    cli()