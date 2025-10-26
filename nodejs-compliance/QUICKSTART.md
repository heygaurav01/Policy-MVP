# Quick Start Guide

Get the Compliance Management System up and running in 5 minutes!

## Prerequisites Check

Before starting, ensure you have:
- ✅ Node.js 18+ installed (`node --version`)
- ✅ PostgreSQL 12+ installed and running
- ✅ npm or yarn package manager

## Step-by-Step Setup

### 1. Install Dependencies

```bash
cd nodejs-compliance
npm install
```

This will install all required packages including Express, PostgreSQL client, Winston logger, and document parsers.

### 2. Configure Database

Create a PostgreSQL database:

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE compliance_db;

-- Exit psql
\q
```

### 3. Set Environment Variables

Copy the example environment file and configure it:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Edit `.env` file with your database credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=compliance_db
DB_USER=postgres
DB_PASSWORD=your_password_here

PORT=3000
NODE_ENV=development
```

### 4. Initialize Database

Run the initialization script to create tables:

```bash
npm run init-db
```

This will:
- Create all necessary tables (documents, sections, definitions, etc.)
- Set up indexes for fast searching
- Insert sample data

### 5. Start the Server

```bash
npm start
```

For development with auto-reload:

```bash
npm run dev
```

You should see:

```
Server running on port 3000
Environment: development
API available at http://localhost:3000/api
```

### 6. Test the System

Open your browser and visit:

```
http://localhost:3000
```

You should see the web interface for uploading documents.

## Quick Test

### Test API Health

```bash
curl http://localhost:3000/api/health
```

Expected response:
```json
{
  "status": "ok",
  "timestamp": "2024-10-25T10:30:00.000Z"
}
```

### Upload a Test Document

Create a simple test file:

```bash
echo "Section 1. Test Section
This is a test document for the compliance system.

Section 2. Definitions
\"Test\" means a verification procedure." > test_document.txt
```

Upload via API:

```bash
curl -X POST -F "file=@test_document.txt" http://localhost:3000/api/upload
```

### View Statistics

```bash
curl http://localhost:3000/api/stats
```

## Common Issues

### Database Connection Failed

**Problem**: Cannot connect to PostgreSQL

**Solution**:
1. Verify PostgreSQL is running: `pg_isready`
2. Check credentials in `.env` file
3. Ensure database exists: `psql -U postgres -l`

### Port Already in Use

**Problem**: Port 3000 is already in use

**Solution**:
Change the port in `.env`:
```env
PORT=3001
```

### Module Not Found

**Problem**: Cannot find module errors

**Solution**:
```bash
rm -rf node_modules
npm install
```

### Upload Directory Error

**Problem**: Cannot create upload directory

**Solution**:
Create it manually:
```bash
mkdir uploads
mkdir logs
```

## Next Steps

1. **Upload Documents**: Use the web interface at `http://localhost:3000`
2. **Explore API**: Check `README.md` for all available endpoints
3. **Run Tests**: Execute `npm test` to verify everything works
4. **Customize**: Modify parsing rules in `src/parser.js`

## Useful Commands

```bash
# Start server
npm start

# Development mode with auto-reload
npm run dev

# Initialize/reset database
npm run init-db

# Run tests
npm test

# View logs
# Windows
type logs\combined.log

# Linux/Mac
tail -f logs/combined.log
```

## API Quick Reference

```bash
# Upload document
curl -X POST -F "file=@document.pdf" http://localhost:3000/api/upload

# Get all documents
curl http://localhost:3000/api/documents

# Search documents
curl "http://localhost:3000/api/search?q=compliance"

# Get document by ID
curl http://localhost:3000/api/documents/1

# Get statistics
curl http://localhost:3000/api/stats
```

## Support

If you encounter issues:
1. Check the logs in `logs/error.log`
2. Verify all prerequisites are installed
3. Ensure PostgreSQL is running
4. Review the full `README.md` for detailed documentation

## Success!

If you can see the web interface and upload a document successfully, you're all set! 🎉

The system is now ready to:
- Parse legislative documents
- Extract sections and definitions
- Store structured data in PostgreSQL
- Provide search and retrieval APIs
