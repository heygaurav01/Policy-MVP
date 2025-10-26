/**
 * Database Initialization Script
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { query } from './dbHandler.js';
import { logger } from './logger.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export async function initializeDatabase() {
    try {
        logger.info('Initializing database schema...');
        
        const schemaPath = path.join(__dirname, '..', 'schema.sql');
        const schema = fs.readFileSync(schemaPath, 'utf8');
        
        await query(schema);
        
        logger.info('Database schema initialized successfully');
        
        await insertSampleData();
        
        logger.info('Database initialization complete');
        
    } catch (error) {
        logger.error('Database initialization failed:', error);
        throw error;
    }
}

async function insertSampleData() {
    try {
        const result = await query('SELECT COUNT(*) FROM documents');
        const count = parseInt(result.rows[0].count);
        
        if (count > 0) {
            logger.info('Sample data already exists');
            return;
        }
        
        logger.info('Inserting sample data...');
        
        await query(`
            INSERT INTO jurisdictions (name, code, level) VALUES
            ('India', 'IN', 'Federal'),
            ('Maharashtra', 'MH', 'State'),
            ('Karnataka', 'KA', 'State')
            ON CONFLICT (name) DO NOTHING
        `);
        
        await query(`
            INSERT INTO sources (name, base_url, source_type) VALUES
            ('Legislative Department', 'https://legislative.gov.in', 'Website'),
            ('eGazette', 'https://egazette.nic.in', 'Website'),
            ('Manual Upload', NULL, 'Manual')
            ON CONFLICT (name) DO NOTHING
        `);
        
        logger.info('Sample data inserted successfully');
        
    } catch (error) {
        logger.error('Failed to insert sample data:', error);
    }
}

if (import.meta.url === `file://${process.argv[1]}`) {
    initializeDatabase()
        .then(() => {
            logger.info('Initialization complete');
            process.exit(0);
        })
        .catch((error) => {
            logger.error('Initialization failed:', error);
            process.exit(1);
        });
}
