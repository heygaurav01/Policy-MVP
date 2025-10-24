-- Legislation & Policy Ingestion Pipeline Database Schema
-- PostgreSQL with UUID support and full-text search

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Jurisdictions table
CREATE TABLE IF NOT EXISTS jurisdictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    code VARCHAR(10) UNIQUE,
    country VARCHAR(100) NOT NULL DEFAULT 'India',
    level VARCHAR(50) NOT NULL CHECK (level IN ('Federal', 'State', 'Local', 'International')),
    parent_id UUID REFERENCES jurisdictions(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Sources table
CREATE TABLE IF NOT EXISTS sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    base_url VARCHAR(500),
    source_type VARCHAR(50) NOT NULL CHECK (source_type IN ('Website', 'API', 'File', 'Manual')),
    jurisdiction_id UUID REFERENCES jurisdictions(id),
    is_active BOOLEAN DEFAULT true,
    scraping_config JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Documents table
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(1000) NOT NULL,
    doc_type VARCHAR(50) NOT NULL CHECK (doc_type IN ('Act', 'Regulation', 'Policy', 'Guideline', 'Circular', 'Order', 'Amendment', 'Rule', 'Notification')),
    jurisdiction_id UUID REFERENCES jurisdictions(id),
    source_id UUID REFERENCES sources(id),
    
    -- Dates with precision tracking
    enactment_date DATE,
    effective_date DATE,
    last_amended DATE,
    date_precision VARCHAR(20) DEFAULT 'day' CHECK (date_precision IN ('day', 'month', 'year')),
    
    -- Document metadata
    status VARCHAR(50) DEFAULT 'Active' CHECK (status IN ('Active', 'Repealed', 'Superseded', 'Draft', 'Under Review')),
    version VARCHAR(50),
    language VARCHAR(10) DEFAULT 'en',
    format VARCHAR(20) NOT NULL CHECK (format IN ('PDF', 'HTML', 'DOC', 'DOCX', 'TXT')),
    
    -- Content
    full_text TEXT NOT NULL,
    summary TEXT,
    keywords TEXT[],
    
    -- Source tracking
    source_url VARCHAR(1000),
    fetch_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    checksum VARCHAR(64) NOT NULL,
    raw_blob BYTEA,
    
    -- Processing metadata
    extraction_confidence FLOAT DEFAULT 0.0 CHECK (extraction_confidence >= 0.0 AND extraction_confidence <= 1.0),
    processing_status VARCHAR(50) DEFAULT 'Pending' CHECK (processing_status IN ('Pending', 'Processing', 'Completed', 'Failed', 'Reprocessing')),
    notes TEXT,
    
    -- Full-text search
    search_vector TSVECTOR,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    UNIQUE(checksum, source_id)
);

-- Sections table
CREATE TABLE IF NOT EXISTS sections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    section_number VARCHAR(50),
    title VARCHAR(500),
    text TEXT NOT NULL,
    parent_section_id UUID REFERENCES sections(id),
    order_index INTEGER NOT NULL,
    level INTEGER DEFAULT 1,
    checksum VARCHAR(64) NOT NULL,
    
    -- Full-text search
    search_vector TSVECTOR,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    UNIQUE(document_id, order_index)
);

-- Entities table (for NER results)
CREATE TABLE IF NOT EXISTS entities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    section_id UUID REFERENCES sections(id) ON DELETE CASCADE,
    entity_text VARCHAR(500) NOT NULL,
    entity_type VARCHAR(50) NOT NULL CHECK (entity_type IN ('PERSON', 'ORG', 'LAW', 'DATE', 'LOCATION', 'MONEY', 'PERCENT', 'TIME', 'MISC')),
    start_char INTEGER,
    end_char INTEGER,
    confidence FLOAT DEFAULT 0.0 CHECK (confidence >= 0.0 AND confidence <= 1.0),
    context TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Citations table
CREATE TABLE IF NOT EXISTS citations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    source_section_id UUID REFERENCES sections(id) ON DELETE CASCADE,
    cited_text VARCHAR(1000) NOT NULL,
    citation_type VARCHAR(50) DEFAULT 'Reference' CHECK (citation_type IN ('Reference', 'Amendment', 'Repeal', 'Cross-reference')),
    
    -- Target document (if found)
    target_document_id UUID REFERENCES documents(id),
    target_section_id UUID REFERENCES sections(id),
    
    -- Position in source
    start_char INTEGER,
    end_char INTEGER,
    context TEXT,
    confidence FLOAT DEFAULT 0.0 CHECK (confidence >= 0.0 AND confidence <= 1.0),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Extraction audit table
CREATE TABLE IF NOT EXISTS extraction_audit (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    extraction_method VARCHAR(50) NOT NULL CHECK (extraction_method IN ('PyMuPDF', 'Tika', 'OCR', 'Manual')),
    success BOOLEAN NOT NULL,
    error_message TEXT,
    processing_time_seconds FLOAT,
    text_length INTEGER,
    confidence_score FLOAT,
    metadata_extracted JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_documents_jurisdiction ON documents(jurisdiction_id);
CREATE INDEX IF NOT EXISTS idx_documents_source ON documents(source_id);
CREATE INDEX IF NOT EXISTS idx_documents_doc_type ON documents(doc_type);
CREATE INDEX IF NOT EXISTS idx_documents_status ON documents(status);
CREATE INDEX IF NOT EXISTS idx_documents_checksum ON documents(checksum);
CREATE INDEX IF NOT EXISTS idx_documents_created_at ON documents(created_at);

CREATE INDEX IF NOT EXISTS idx_sections_document ON sections(document_id);
CREATE INDEX IF NOT EXISTS idx_sections_parent ON sections(parent_section_id);
CREATE INDEX IF NOT EXISTS idx_sections_order ON sections(document_id, order_index);

CREATE INDEX IF NOT EXISTS idx_entities_document ON entities(document_id);
CREATE INDEX IF NOT EXISTS idx_entities_section ON entities(section_id);
CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(entity_type);

CREATE INDEX IF NOT EXISTS idx_citations_source ON citations(source_document_id);
CREATE INDEX IF NOT EXISTS idx_citations_target ON citations(target_document_id);
CREATE INDEX IF NOT EXISTS idx_citations_type ON citations(citation_type);

CREATE INDEX IF NOT EXISTS idx_audit_document ON extraction_audit(document_id);
CREATE INDEX IF NOT EXISTS idx_audit_method ON extraction_audit(extraction_method);
CREATE INDEX IF NOT EXISTS idx_audit_created ON extraction_audit(created_at);

-- Full-text search indexes
CREATE INDEX IF NOT EXISTS idx_documents_search ON documents USING GIN(search_vector);
CREATE INDEX IF NOT EXISTS idx_sections_search ON sections USING GIN(search_vector);

-- Trigger function to update search vectors
CREATE OR REPLACE FUNCTION update_document_search_vector()
RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector := 
        setweight(to_tsvector('english', COALESCE(NEW.title, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(NEW.summary, '')), 'B') ||
        setweight(to_tsvector('english', COALESCE(NEW.full_text, '')), 'C') ||
        setweight(to_tsvector('english', array_to_string(COALESCE(NEW.keywords, ARRAY[]::TEXT[]), ' ')), 'D');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION update_section_search_vector()
RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector := 
        setweight(to_tsvector('english', COALESCE(NEW.title, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(NEW.text, '')), 'B');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers for automatic search vector updates
DROP TRIGGER IF EXISTS trigger_documents_search_vector ON documents;
CREATE TRIGGER trigger_documents_search_vector
    BEFORE INSERT OR UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_document_search_vector();

DROP TRIGGER IF EXISTS trigger_sections_search_vector ON sections;
CREATE TRIGGER trigger_sections_search_vector
    BEFORE INSERT OR UPDATE ON sections
    FOR EACH ROW EXECUTE FUNCTION update_section_search_vector();

-- Trigger function to update timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers for automatic timestamp updates
DROP TRIGGER IF EXISTS trigger_jurisdictions_updated_at ON jurisdictions;
CREATE TRIGGER trigger_jurisdictions_updated_at
    BEFORE UPDATE ON jurisdictions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS trigger_sources_updated_at ON sources;
CREATE TRIGGER trigger_sources_updated_at
    BEFORE UPDATE ON sources
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS trigger_documents_updated_at ON documents;
CREATE TRIGGER trigger_documents_updated_at
    BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS trigger_sections_updated_at ON sections;
CREATE TRIGGER trigger_sections_updated_at
    BEFORE UPDATE ON sections
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default jurisdictions
INSERT INTO jurisdictions (name, code, level) VALUES
    ('India', 'IN', 'Federal'),
    ('Maharashtra', 'MH', 'State'),
    ('Karnataka', 'KA', 'State'),
    ('Delhi', 'DL', 'State'),
    ('Tamil Nadu', 'TN', 'State'),
    ('West Bengal', 'WB', 'State'),
    ('Gujarat', 'GJ', 'State'),
    ('Rajasthan', 'RJ', 'State'),
    ('Uttar Pradesh', 'UP', 'State'),
    ('Madhya Pradesh', 'MP', 'State')
ON CONFLICT (name) DO NOTHING;

-- Insert default sources
INSERT INTO sources (name, base_url, source_type, jurisdiction_id) VALUES
    ('Legislative Department', 'https://legislative.gov.in', 'Website', 
     (SELECT id FROM jurisdictions WHERE code = 'IN')),
    ('eGazette', 'https://egazette.nic.in', 'Website', 
     (SELECT id FROM jurisdictions WHERE code = 'IN')),
    ('Manual Upload', NULL, 'Manual', 
     (SELECT id FROM jurisdictions WHERE code = 'IN'))
ON CONFLICT DO NOTHING;

-- Create view for document statistics
CREATE OR REPLACE VIEW document_stats AS
SELECT 
    j.name as jurisdiction,
    d.doc_type,
    d.status,
    COUNT(*) as document_count,
    AVG(d.extraction_confidence) as avg_confidence,
    MIN(d.created_at) as first_ingested,
    MAX(d.created_at) as last_ingested
FROM documents d
JOIN jurisdictions j ON d.jurisdiction_id = j.id
GROUP BY j.name, d.doc_type, d.status;

-- Create view for processing statistics
CREATE OR REPLACE VIEW processing_stats AS
SELECT 
    ea.extraction_method,
    COUNT(*) as total_attempts,
    SUM(CASE WHEN ea.success THEN 1 ELSE 0 END) as successful,
    AVG(ea.processing_time_seconds) as avg_processing_time,
    AVG(ea.confidence_score) as avg_confidence
FROM extraction_audit ea
GROUP BY ea.extraction_method;