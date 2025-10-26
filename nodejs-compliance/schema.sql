-- Compliance Management System Database Schema
-- PostgreSQL

-- Documents table
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    document_name VARCHAR(255) NOT NULL,
    source_url TEXT,
    authority VARCHAR(255),
    category VARCHAR(255),
    publication_date DATE,
    commencement_date DATE,
    amendment_history TEXT,
    applicable_entities TEXT,
    related_acts TEXT,
    version VARCHAR(50),
    keywords TEXT,
    full_content TEXT,
    scrape_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sections table
CREATE TABLE IF NOT EXISTS sections (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    section_id VARCHAR(50),
    section_title VARCHAR(255),
    content TEXT NOT NULL,
    requirements TEXT,
    penalties TEXT,
    notification_rules TEXT,
    applicable_entities TEXT,
    effective_date DATE,
    keywords TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Definitions table
CREATE TABLE IF NOT EXISTS definitions (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    term VARCHAR(255) NOT NULL,
    definition TEXT NOT NULL,
    section_reference VARCHAR(50),
    keywords TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Compliance tracking table
CREATE TABLE IF NOT EXISTS compliance_tracking (
    id SERIAL PRIMARY KEY,
    section_id INTEGER REFERENCES sections(id) ON DELETE CASCADE,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    responsible_department VARCHAR(255),
    responsible_person VARCHAR(255),
    compliance_status VARCHAR(50),
    review_frequency VARCHAR(50),
    next_review_date DATE,
    evidence_link TEXT,
    notes TEXT,
    audit_date DATE,
    risk_level VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_documents_category ON documents(category);
CREATE INDEX IF NOT EXISTS idx_documents_authority ON documents(authority);
CREATE INDEX IF NOT EXISTS idx_sections_document ON sections(document_id);
CREATE INDEX IF NOT EXISTS idx_definitions_document ON definitions(document_id);
CREATE INDEX IF NOT EXISTS idx_compliance_document ON compliance_tracking(document_id);
CREATE INDEX IF NOT EXISTS idx_compliance_section ON compliance_tracking(section_id);
CREATE INDEX IF NOT EXISTS idx_compliance_status ON compliance_tracking(compliance_status);

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply triggers
CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_sections_updated_at BEFORE UPDATE ON sections
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_definitions_updated_at BEFORE UPDATE ON definitions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_compliance_updated_at BEFORE UPDATE ON compliance_tracking
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();