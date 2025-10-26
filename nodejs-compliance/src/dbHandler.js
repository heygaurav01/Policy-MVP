/**
 * Database Handler - Manages PostgreSQL connections and queries
 */

import pg from 'pg';
import crypto from 'crypto';
import dotenv from 'dotenv';
import { logger } from './logger.js';

dotenv.config();

const { Pool } = pg;

// Create connection pool
const pool = new Pool({
    host: process.env.DB_HOST || 'localhost',
    port: process.env.DB_PORT || 5432,
    database: process.env.DB_NAME || 'compliance_db',
    user: process.env.DB_USER || 'postgres',
    password: process.env.DB_PASSWORD || 'postgres',
    max: 20,
    idleTimeoutMillis: 30000,
    connectionTimeoutMillis: 2000,
});

// Test connection
pool.on('connect', () => {
    logger.info('Connected to PostgreSQL database');
});

pool.on('error', (err) => {
    logger.error('Unexpected database error:', err);
});

/**
 * Execute a query
 */
export async function query(text, params) {
    const start = Date.now();
    try {
        const res = await pool.query(text, params);
        const duration = Date.now() - start;
        logger.debug(`Executed query in ${duration}ms`);
        return res;
    } catch (error) {
        logger.error('Database query error:', error);
        throw error;
    }
}

/**
 * Test database connection
 */
export async function testConnection() {
    try {
        const result = await query('SELECT NOW()');
        logger.info('Database connection test successful');
        return true;
    } catch (error) {
        logger.error('Database connection test failed:', error);
        throw error;
    }
}

/**
 * Insert a document
 */
export async function insertDocument(documentData) {
    const {
        document_name,
        source_url,
        category,
        publication_date,
        version,
        keywords,
        full_content
    } = documentData;

    // Map to Python schema columns
    const title = document_name || 'Untitled Document';
    const doc_type = category || 'Document';
    const full_text = full_content || '';
    const format = 'TXT'; // Default format
    const checksum = crypto.createHash('md5').update(full_text).digest('hex');

    const queryText = `
        INSERT INTO documents (
            title, doc_type, source_url, effective_date,
            version, keywords, full_text, format, checksum
        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
        RETURNING id
    `;

    const values = [
        title,
        doc_type,
        source_url,
        publication_date,
        version,
        keywords ? (Array.isArray(keywords) ? keywords : keywords.split(',').map(k => k.trim())) : null,
        full_text,
        format,
        checksum
    ];

    try {
        logger.debug('Executing INSERT with values:', { title, doc_type, format });
        const result = await query(queryText, values);
        logger.info(`Document inserted with ID: ${result.rows[0].id}`);
        return result.rows[0].id;
    } catch (error) {
        logger.error('Error inserting document:', error);
        logger.error('Query was:', queryText);
        logger.error('Values were:', values);
        throw error;
    }
}

/**
 * Insert sections for a document
 */
export async function insertSections(documentId, sections) {
    const queryText = `
        INSERT INTO sections (
            document_id, section_number, title, text, order_index, checksum
        ) VALUES ($1, $2, $3, $4, $5, $6)
    `;

    try {
        for (let i = 0; i < sections.length; i++) {
            const section = sections[i];
            const checksum = crypto.createHash('md5').update(section.content || '').digest('hex');
            
            const values = [
                documentId,
                section.section_id,
                section.section_title,
                section.content,
                i + 1, // order_index
                checksum
            ];
            await query(queryText, values);
        }
        logger.info(`Inserted ${sections.length} sections for document ${documentId}`);
    } catch (error) {
        logger.error('Error inserting sections:', error);
        throw error;
    }
}

/**
 * Insert definitions for a document
 * Note: Python schema doesn't have definitions table, so we skip this
 */
export async function insertDefinitions(documentId, definitions) {
    // Skip - Python schema doesn't have definitions table
    logger.info(`Skipping ${definitions.length} definitions (not in Python schema)`);
    return;
}

/**
 * Get all documents with pagination
 */
export async function getDocuments(options = {}) {
    const { page = 1, limit = 20, category, search } = options;
    const offset = (page - 1) * limit;

    let queryText = 'SELECT id, title as document_name, doc_type as category, source_url, effective_date as publication_date, version, keywords, created_at, updated_at FROM documents WHERE 1=1';
    const values = [];
    let paramCount = 1;

    if (category) {
        queryText += ` AND doc_type = $${paramCount}`;
        values.push(category);
        paramCount++;
    }

    if (search) {
        queryText += ` AND (title ILIKE $${paramCount} OR full_text ILIKE $${paramCount})`;
        values.push(`%${search}%`);
        paramCount++;
    }

    queryText += ` ORDER BY created_at DESC LIMIT $${paramCount} OFFSET $${paramCount + 1}`;
    values.push(limit, offset);

    try {
        const result = await query(queryText, values);
        // Convert keywords array to string if needed
        return result.rows.map(row => ({
            ...row,
            keywords: Array.isArray(row.keywords) ? row.keywords.join(', ') : row.keywords,
            authority: null // Python schema doesn't have authority field
        }));
    } catch (error) {
        logger.error('Error getting documents:', error);
        throw error;
    }
}

/**
 * Get document by ID
 */
export async function getDocumentById(id) {
    const queryText = 'SELECT * FROM documents WHERE id = $1';
    
    try {
        const result = await query(queryText, [id]);
        return result.rows[0];
    } catch (error) {
        logger.error('Error getting document:', error);
        throw error;
    }
}

/**
 * Get sections by document ID
 */
export async function getSectionsByDocumentId(documentId) {
    const queryText = 'SELECT * FROM sections WHERE document_id = $1 ORDER BY id';
    
    try {
        const result = await query(queryText, [documentId]);
        return result.rows;
    } catch (error) {
        logger.error('Error getting sections:', error);
        throw error;
    }
}

/**
 * Get definitions by document ID
 * Note: Python schema doesn't have definitions table
 */
export async function getDefinitionsByDocumentId(documentId) {
    // Return empty array - Python schema doesn't have definitions table
    return [];
}

/**
 * Search documents using full-text search
 */
export async function searchDocuments(options = {}) {
    const { query: searchQuery, type = 'all', page = 1, limit = 20 } = options;
    const offset = (page - 1) * limit;

    let queryText = `
        SELECT id, title as document_name, doc_type as category, source_url, 
               effective_date as publication_date, version, keywords, created_at, updated_at
        FROM documents 
        WHERE to_tsvector('english', title || ' ' || COALESCE(full_text, '')) 
        @@ plainto_tsquery('english', $1)
        ORDER BY created_at DESC
        LIMIT $2 OFFSET $3
    `;

    try {
        const result = await query(queryText, [searchQuery, limit, offset]);
        return result.rows.map(row => ({
            ...row,
            keywords: Array.isArray(row.keywords) ? row.keywords.join(', ') : row.keywords,
            authority: null
        }));
    } catch (error) {
        logger.error('Error searching documents:', error);
        throw error;
    }
}

/**
 * Update document
 */
export async function updateDocument(id, updates) {
    const fields = Object.keys(updates);
    const values = Object.values(updates);
    
    const setClause = fields.map((field, index) => `${field} = $${index + 1}`).join(', ');
    const queryText = `UPDATE documents SET ${setClause}, updated_at = NOW() WHERE id = $${fields.length + 1}`;
    
    try {
        await query(queryText, [...values, id]);
        logger.info(`Document ${id} updated`);
    } catch (error) {
        logger.error('Error updating document:', error);
        throw error;
    }
}

/**
 * Delete document
 */
export async function deleteDocument(id) {
    const queryText = 'DELETE FROM documents WHERE id = $1';
    
    try {
        await query(queryText, [id]);
        logger.info(`Document ${id} deleted`);
    } catch (error) {
        logger.error('Error deleting document:', error);
        throw error;
    }
}

/**
 * Get statistics
 */
export async function getStatistics() {
    try {
        const docCount = await query('SELECT COUNT(*) FROM documents');
        const sectionCount = await query('SELECT COUNT(*) FROM sections');

        return {
            totalDocuments: parseInt(docCount.rows[0].count),
            totalSections: parseInt(sectionCount.rows[0].count),
            totalDefinitions: 0 // Python schema doesn't have definitions table
        };
    } catch (error) {
        logger.error('Error getting statistics:', error);
        throw error;
    }
}

export default {
    query,
    testConnection,
    insertDocument,
    insertSections,
    insertDefinitions,
    getDocuments,
    getDocumentById,
    getSectionsByDocumentId,
    getDefinitionsByDocumentId,
    searchDocuments,
    updateDocument,
    deleteDocument,
    getStatistics
};
