/**
 * Upload Handler - File uploads and processing
 */

import multer from 'multer';
import path from 'path';
import fs from 'fs';
import pdfParse from 'pdf-parse';
import mammoth from 'mammoth';
import { logger } from './logger.js';
import DocumentParser from './parser.js';
import * as dbHandler from './dbHandler.js';

// Configure multer
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        const uploadDir = process.env.UPLOAD_DIR || './uploads';
        if (!fs.existsSync(uploadDir)) {
            fs.mkdirSync(uploadDir, { recursive: true });
        }
        cb(null, uploadDir);
    },
    filename: (req, file, cb) => {
        const timestamp = Date.now();
        const ext = path.extname(file.originalname);
        const name = path.basename(file.originalname, ext);
        cb(null, `${name}_${timestamp}${ext}`);
    }
});

const fileFilter = (req, file, cb) => {
    const allowed = ['.pdf', '.docx', '.doc', '.txt', '.html', '.htm'];
    const ext = path.extname(file.originalname).toLowerCase();
    
    if (allowed.includes(ext)) {
        cb(null, true);
    } else {
        cb(new Error(`Unsupported file type: ${ext}`), false);
    }
};

export const upload = multer({
    storage,
    fileFilter,
    limits: {
        fileSize: parseInt(process.env.MAX_FILE_SIZE) || 50 * 1024 * 1024
    }
});

export class FileProcessor {
    constructor() {
        this.parser = new DocumentParser();
    }

    async processFile(file) {
        logger.info(`Processing: ${file.originalname}`);
        
        try {
            const { text } = await this.extractText(file);
            
            if (!text || text.trim().length === 0) {
                throw new Error('No text extracted');
            }

            const parsed = this.parser.parseDocument(text, file.originalname);
            
            const documentData = {
                ...parsed.metadata,
                full_content: text,
                source_url: null
            };

            const documentId = await this.storeDocument(documentData, parsed.sections, parsed.definitions);
            
            this.cleanupFile(file.path);
            
            return {
                success: true,
                documentId,
                message: 'File processed successfully',
                stats: {
                    textLength: text.length,
                    sectionsCount: parsed.sections.length,
                    definitionsCount: parsed.definitions.length
                }
            };
            
        } catch (error) {
            logger.error(`Error processing ${file.originalname}:`, error);
            this.cleanupFile(file.path);
            throw error;
        }
    }

    async extractText(file) {
        const ext = path.extname(file.originalname).toLowerCase();
        
        switch (ext) {
            case '.pdf':
                return await this.extractFromPDF(file.path);
            case '.docx':
            case '.doc':
                return await this.extractFromDOCX(file.path);
            case '.txt':
                return await this.extractFromTXT(file.path);
            case '.html':
            case '.htm':
                return await this.extractFromHTML(file.path);
            default:
                throw new Error(`Unsupported format: ${ext}`);
        }
    }

    async extractFromPDF(filePath) {
        const buffer = fs.readFileSync(filePath);
        const data = await pdfParse(buffer);
        return { text: data.text, metadata: {} };
    }

    async extractFromDOCX(filePath) {
        const result = await mammoth.extractRawText({ path: filePath });
        return { text: result.value, metadata: {} };
    }

    async extractFromTXT(filePath) {
        const text = fs.readFileSync(filePath, 'utf8');
        return { text, metadata: {} };
    }

    async extractFromHTML(filePath) {
        const html = fs.readFileSync(filePath, 'utf8');
        const text = html
            .replace(/<script[^>]*>[\s\S]*?<\/script>/gi, '')
            .replace(/<style[^>]*>[\s\S]*?<\/style>/gi, '')
            .replace(/<[^>]+>/g, ' ')
            .replace(/\s+/g, ' ')
            .trim();
        return { text, metadata: {} };
    }

    async storeDocument(documentData, sections, definitions) {
        const documentId = await dbHandler.insertDocument(documentData);
        
        if (sections && sections.length > 0) {
            await dbHandler.insertSections(documentId, sections);
        }
        
        if (definitions && definitions.length > 0) {
            await dbHandler.insertDefinitions(documentId, definitions);
        }
        
        return documentId;
    }

    cleanupFile(filePath) {
        try {
            if (fs.existsSync(filePath)) {
                fs.unlinkSync(filePath);
            }
        } catch (error) {
            logger.warn(`Cleanup failed: ${filePath}`);
        }
    }

    async processURLList(urls) {
        const results = [];
        
        for (const urlData of urls) {
            try {
                const response = await fetch(urlData.url);
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                
                const content = await response.text();
                const parsed = this.parser.parseDocument(content, urlData.title || urlData.url);
                
                const documentData = {
                    ...parsed.metadata,
                    document_name: urlData.title || parsed.metadata.document_name,
                    source_url: urlData.url,
                    full_content: content,
                    authority: urlData.authority || parsed.metadata.authority,
                    category: urlData.category || parsed.metadata.category
                };
                
                const documentId = await this.storeDocument(documentData, parsed.sections, parsed.definitions);
                
                results.push({
                    url: urlData.url,
                    documentId,
                    success: true,
                    stats: {
                        textLength: content.length,
                        sectionsCount: parsed.sections.length,
                        definitionsCount: parsed.definitions.length
                    }
                });
                
            } catch (error) {
                logger.error(`Failed URL ${urlData.url}:`, error);
                results.push({
                    url: urlData.url,
                    success: false,
                    error: error.message
                });
            }
        }
        
        return results;
    }
}

export default FileProcessor;
