# Compliance Management System - Node.js Implementation

A comprehensive Node.js-based system for managing Indian legislative and regulatory documents with automated parsing, storage, and retrieval capabilities.

## Features

- **Document Upload**: Support for PDF, DOCX, TXT, and HTML files
- **Automated Parsing**: Extracts sections, definitions, and metadata
- **Database Storage**: PostgreSQL with full-text search
- **RESTful API**: Complete API for document management
- **IST Timezone**: All timestamps in Indian Standard Time
- **Logging**: Winston-based logging with file and console output

## Prerequisites

- Node.js 18+ 
- PostgreSQL 12+
- npm or yarn

## Installation

1. Clone the repository:
```bash
cd nodejs-compliance
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

4. Initialize the database:
```bash
npm run init-db
```

5. Start the server:
```bash
npm start
```

For development with auto-reload:
```bash
npm run dev
```

## Database Setup

1. Create PostgreSQL database:
```sql
CREATE DATABASE compliance_db;
```

2. Run initialization script:
```bash
npm run init-db
```

This will create all necessary tables and insert sample data.

## API Endpoints

### Health Check
```
GET /api/health
```

### Document Upload
```
POST /api/upload
Content-Type: multipart/form-data
Body: file (PDF, DOCX, TXT, HTML)
```

### Multiple Document Upload
```
POST /api/upload-multiple
Content-Type: multipart/form-data
Body: files[] (up to 10 files)
```

### Upload from URLs
```
POST /api/upload-urls
Content-Type: application/json
Body: {
  "urls": [
    {
      "url": "https://example.com/document.pdf",
      "title": "Document Title",
      "authority": "Authority Name",
      "category": "Act"
    }
  ]
}
```

### Get Documents
```
GET /api/documents?page=1&limit=20&category=Act&search=keyword
```

### Get Document by ID
```
GET /api/documents/:id
```

### Get Document Sections
```
GET /api/documents/:id/sections
```

### Get Document Definitions
```
GET /api/documents/:id/definitions
```

### Search Documents
```
GET /api/search?q=keyword&type=all&page=1&limit=20
```

### Update Document
```
PUT /api/documents/:id
Content-Type: application/json
Body: { field: value }
```

### Delete Document
```
DELETE /api/documents/:id
```

### Get Statistics
```
GET /api/stats
```

## Project Structure

```
nodejs-compliance/
├── src/
│   ├── server.js          # Express server setup
│   ├── routes.js          # API routes
│   ├── dbHandler.js       # Database operations
│   ├── uploadHandler.js   # File upload and processing
│   ├── parser.js          # Document parsing logic
│   ├── logger.js          # Winston logger configuration
│   └── initDb.js          # Database initialization
├── schema.sql             # Database schema
├── package.json           # Dependencies and scripts
├── .env.example           # Environment variables template
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Configuration

Edit `.env` file:

```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=compliance_db
DB_USER=postgres
DB_PASSWORD=your_password

# Server
PORT=3000
NODE_ENV=development

# Upload
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=52428800

# Logging
LOG_LEVEL=info
```

## Document Parsing

The system automatically extracts:

- **Metadata**: Document name, authority, category, version, dates
- **Sections**: Structured sections with titles and content
- **Definitions**: Terms and their definitions
- **Keywords**: Automatically extracted keywords
- **Requirements**: Mandatory obligations
- **Penalties**: Fines and punishments
- **Notification Rules**: Reporting requirements

## Supported Document Types

- **PDF**: Extracted using pdf-parse
- **DOCX**: Extracted using mammoth
- **TXT**: Plain text files
- **HTML**: Basic HTML parsing

## Logging

Logs are stored in:
- `logs/combined.log` - All logs
- `logs/error.log` - Error logs only

Console output in development mode.

## Testing

Run tests:
```bash
npm test
```

## Development

Watch mode with auto-reload:
```bash
npm run dev
```

## Production Deployment

1. Set environment to production:
```env
NODE_ENV=production
```

2. Use process manager (PM2):
```bash
npm install -g pm2
pm2 start src/server.js --name compliance-api
pm2 save
pm2 startup
```

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check credentials in `.env`
- Ensure database exists

### Upload Errors
- Check file size limits
- Verify upload directory permissions
- Check supported file formats

### Parsing Issues
- Ensure documents are text-based (not scanned images)
- Check document structure matches expected patterns
- Review logs for detailed error messages

## License

MIT

## Support

For issues and questions, please open an issue on the repository.
