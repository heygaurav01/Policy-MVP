/**
 * Express Server Configuration
 */

import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import compression from 'compression';
import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';
import expressLayouts from 'express-ejs-layouts';
import { logger } from './logger.js';
import routes from './routes.js';
import { testConnection } from './dbHandler.js';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = process.env.PORT || 3000;

// View engine setup
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, '..', 'views'));
app.use(expressLayouts);
app.set('layout', 'base');

// Middleware
app.use(helmet({
    contentSecurityPolicy: false, // Disable for Tailwind CDN
}));
app.use(cors());
app.use(compression());
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true, limit: '10mb' }));

// Request logging
app.use((req, res, next) => {
    logger.info(`${req.method} ${req.path}`);
    next();
});

// Static files
app.use('/static', express.static(path.join(__dirname, '..', 'public')));

// View routes
app.get('/', (req, res) => {
    res.render('index', { title: 'Home - Legislation & Policy Pipeline' });
});

app.get('/dashboard', (req, res) => {
    res.render('dashboard', { title: 'Dashboard - Legislation & Policy Pipeline' });
});

app.get('/upload', (req, res) => {
    res.render('upload', { title: 'Upload - Legislation & Policy Pipeline' });
});

app.get('/search', (req, res) => {
    res.render('search', { title: 'Search - Legislation & Policy Pipeline' });
});

// API routes
app.use('/api', routes);

// Error handling middleware
app.use((err, req, res, next) => {
    logger.error('Unhandled error:', err);
    
    res.status(err.status || 500).json({
        success: false,
        error: err.message || 'Internal server error',
        ...(process.env.NODE_ENV === 'development' && { stack: err.stack })
    });
});

// 404 handler
app.use((req, res) => {
    res.status(404).json({
        success: false,
        error: 'Endpoint not found'
    });
});

/**
 * Start server
 */
async function startServer() {
    try {
        // Test database connection
        logger.info('Testing database connection...');
        await testConnection();
        logger.info('Database connection successful');

        // Start listening
        app.listen(PORT, () => {
            logger.info(`Server running on port ${PORT}`);
            logger.info(`Environment: ${process.env.NODE_ENV || 'development'}`);
            logger.info(`API available at http://localhost:${PORT}/api`);
        });

    } catch (error) {
        logger.error('Failed to start server:', error);
        process.exit(1);
    }
}

// Handle graceful shutdown
process.on('SIGTERM', () => {
    logger.info('SIGTERM received, shutting down gracefully...');
    process.exit(0);
});

process.on('SIGINT', () => {
    logger.info('SIGINT received, shutting down gracefully...');
    process.exit(0);
});

// Start the server
startServer();

export default app;
