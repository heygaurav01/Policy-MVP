/**
 * API Routes
 */

import express from 'express';
import { upload, FileProcessor } from './uploadHandler.js';
import * as dbHandler from './dbHandler.js';
import { logger } from './logger.js';

const router = express.Router();
const fileProcessor = new FileProcessor();

/**
 * Health check endpoint
 */
router.get('/health', (req, res) => {
    res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

/**
 * Upload document file
 */
router.post('/upload', upload.single('file'), async (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json({ error: 'No file uploaded' });
        }

        logger.info(`File upload received: ${req.file.originalname}`);

        const result = await fileProcessor.processFile(req.file);

        res.json({
            success: true,
            message: 'Document uploaded and processed successfully',
            documentId: result.documentId,
            stats: result.stats
        });

    } catch (error) {
        logger.error('Upload error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Upload multiple documents
 */
router.post('/upload-multiple', upload.array('files', 10), async (req, res) => {
    try {
        if (!req.files || req.files.length === 0) {
            return res.status(400).json({ error: 'No files uploaded' });
        }

        logger.info(`Multiple file upload received: ${req.files.length} files`);

        const results = [];
        for (const file of req.files) {
            try {
                const result = await fileProcessor.processFile(file);
                results.push({
                    filename: file.originalname,
                    success: true,
                    documentId: result.documentId,
                    stats: result.stats
                });
            } catch (error) {
                results.push({
                    filename: file.originalname,
                    success: false,
                    error: error.message
                });
            }
        }

        const successCount = results.filter(r => r.success).length;

        res.json({
            success: true,
            message: `Processed ${successCount} of ${req.files.length} files`,
            results
        });

    } catch (error) {
        logger.error('Multiple upload error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Upload from URL list
 */
router.post('/upload-urls', async (req, res) => {
    try {
        const { urls } = req.body;

        if (!urls || !Array.isArray(urls) || urls.length === 0) {
            return res.status(400).json({ error: 'Invalid URL list' });
        }

        logger.info(`URL upload received: ${urls.length} URLs`);

        const results = await fileProcessor.processURLList(urls);

        const successCount = results.filter(r => r.success).length;

        res.json({
            success: true,
            message: `Processed ${successCount} of ${urls.length} URLs`,
            results
        });

    } catch (error) {
        logger.error('URL upload error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Get all documents
 */
router.get('/documents', async (req, res) => {
    try {
        const { page = 1, limit = 20, category, authority, search } = req.query;
        
        const documents = await dbHandler.getDocuments({
            page: parseInt(page),
            limit: parseInt(limit),
            category,
            authority,
            search
        });

        res.json({
            success: true,
            data: documents
        });

    } catch (error) {
        logger.error('Get documents error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Get document by ID
 */
router.get('/documents/:id', async (req, res) => {
    try {
        const { id } = req.params;
        const document = await dbHandler.getDocumentById(id);

        if (!document) {
            return res.status(404).json({
                success: false,
                error: 'Document not found'
            });
        }

        res.json({
            success: true,
            data: document
        });

    } catch (error) {
        logger.error('Get document error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Get document sections
 */
router.get('/documents/:id/sections', async (req, res) => {
    try {
        const { id } = req.params;
        const sections = await dbHandler.getSectionsByDocumentId(id);

        res.json({
            success: true,
            data: sections
        });

    } catch (error) {
        logger.error('Get sections error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Get document definitions
 */
router.get('/documents/:id/definitions', async (req, res) => {
    try {
        const { id } = req.params;
        const definitions = await dbHandler.getDefinitionsByDocumentId(id);

        res.json({
            success: true,
            data: definitions
        });

    } catch (error) {
        logger.error('Get definitions error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Search documents
 */
router.get('/search', async (req, res) => {
    try {
        const { q, type = 'all', page = 1, limit = 20 } = req.query;

        if (!q || q.trim().length === 0) {
            return res.status(400).json({ error: 'Search query is required' });
        }

        const results = await dbHandler.searchDocuments({
            query: q,
            type,
            page: parseInt(page),
            limit: parseInt(limit)
        });

        res.json({
            success: true,
            data: results
        });

    } catch (error) {
        logger.error('Search error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Update document
 */
router.put('/documents/:id', async (req, res) => {
    try {
        const { id } = req.params;
        const updates = req.body;

        await dbHandler.updateDocument(id, updates);

        res.json({
            success: true,
            message: 'Document updated successfully'
        });

    } catch (error) {
        logger.error('Update document error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Delete document
 */
router.delete('/documents/:id', async (req, res) => {
    try {
        const { id } = req.params;

        await dbHandler.deleteDocument(id);

        res.json({
            success: true,
            message: 'Document deleted successfully'
        });

    } catch (error) {
        logger.error('Delete document error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

/**
 * Get statistics
 */
router.get('/stats', async (req, res) => {
    try {
        const stats = await dbHandler.getStatistics();

        res.json({
            success: true,
            data: stats
        });

    } catch (error) {
        logger.error('Get stats error:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

export default router;
