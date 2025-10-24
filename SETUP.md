# 🚀 Setup Guide - Legislation & Policy Ingestion Pipeline

Complete setup instructions for local development and deployment.

## 📋 Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **Python**: 3.8 or higher
- **PostgreSQL**: 12 or higher
- **RAM**: Minimum 4GB (8GB recommended for OCR processing)
- **Disk Space**: 2GB for application + space for documents

### Required System Packages

#### Windows
```powershell
# Using Chocolatey
choco install python postgresql poppler tesseract

# Or download and install manually:
# - Python: https://www.python.org/downloads/
# - PostgreSQL: https://www.postgresql.org/download/windows/
# - Poppler: https://github.com/oschwartz10612/poppler-windows/releases
# - Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
```

#### macOS
```bash
# Using Homebrew
brew install python postgresql poppler tesseract tesseract-lang
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install -y \
    python3 python3-pip python3-venv \
    postgresql postgresql-contrib \
    poppler-utils \
    tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin
```

## 🔧 Installation Steps

### 1. Clone the Repository
```bash
git clone <repository-url>
cd legislation-ingestion-pipeline
```

### 2. Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Python Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Download NLP Models
```bash
# Download spaCy English model
python -m spacy download en_core_web_sm

# Optional: Download larger model for better accuracy
python -m spacy download en_core_web_lg

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
```

### 5. Setup PostgreSQL Database

#### Create Database
```bash
# Using psql
psql -U postgres
CREATE DATABASE legislation_db;
\q

# Or using createdb command
createdb -U postgres legislation_db
```

#### Configure Database Connection
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your database credentials
# DATABASE_URL=postgresql://username:password@localhost:5432/legislation_db
```

### 6. Initialize Database Schema
```bash
python init_db.py
```

You should see output like:
```
🏛️  Legislation & Policy Ingestion Pipeline
==================================================
Initializing database...

🔧 Connecting to PostgreSQL at localhost:5432...
✅ Database 'legislation_db' already exists.
📜 Executing schema from schema.sql...
✅ Database schema created successfully!

📊 Created tables:
  - citations
  - documents
  - entities
  - extraction_audit
  - jurisdictions
  - sections
  - sources

🎉 Database initialization complete!
```

### 7. Verify Installation
```bash
# Test database connection
python -c "from db import db_manager; session = db_manager.get_session(); print('✅ Database connection successful!'); session.close()"

# Test text extraction
python -c "from text_extractors import text_extractor; print('✅ Text extractor initialized!')"

# Test NLP pipeline
python -c "from nlp_pipeline import nlp_pipeline; print('✅ NLP pipeline initialized!')"
```

## 🎯 Quick Start

### Run Sample Ingestion
```bash
# Process sample documents
python ingest_cli.py run --data ./sample_data

# View statistics
python ingest_cli.py stats
```

### Start Web Application
```bash
python app.py
```

Then open your browser and visit: **http://localhost:5000**

## 🔐 Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/legislation_db

# Optional: Tika Server (for better format support)
TIKA_SERVER_URL=http://localhost:9998

# Optional: OpenAI API (for better summarization)
OPENAI_API_KEY=sk-your-api-key-here

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/ingestion.log

# Web Application
SECRET_KEY=your-secret-key-change-in-production
FLASK_ENV=development
FLASK_DEBUG=1

# Processing Configuration
MAX_WORKERS=4
BATCH_SIZE=10
OCR_DPI=300
MIN_TEXT_THRESHOLD=100
```

### Optional: Apache Tika Server

For better document format support, you can run Apache Tika server:

```bash
# Download Tika server JAR
wget https://dlcdn.apache.org/tika/2.9.1/tika-server-standard-2.9.1.jar

# Run Tika server
java -jar tika-server-standard-2.9.1.jar

# Update .env
TIKA_SERVER_URL=http://localhost:9998
```

## 📊 Usage Examples

### CLI Usage

```bash
# Ingest from folder
python ingest_cli.py run --data ./data

# Ingest from zip file
python ingest_cli.py run --zip data.zip

# Ingest from URL list
python ingest_cli.py run --url-list html_links.json

# Reprocess specific document
python ingest_cli.py reprocess --id <document-uuid>

# Show statistics
python ingest_cli.py stats
```

### Web Interface

1. **Upload Documents**: Navigate to Upload page and drag-drop PDF files
2. **Search**: Use the Search page for full-text search
3. **View Documents**: Browse and view processed documents with sections, entities, and citations
4. **Dashboard**: View statistics and recent documents

### Python API

```python
from db import db_manager, Document
from text_extractors import text_extractor
from nlp_pipeline import nlp_pipeline

# Get database session
session = db_manager.get_session()

# Extract text from PDF
text, method = text_extractor.extract_text('document.pdf')

# Process with NLP
results = nlp_pipeline.process_document(text)

# Query documents
documents = session.query(Document).filter_by(status='Active').all()

session.close()
```

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Run specific test file
pytest tests/test_text_extraction.py -v
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Database Connection Error
```
Error: could not connect to server
```
**Solution**: Ensure PostgreSQL is running
```bash
# Check status
sudo systemctl status postgresql  # Linux
brew services list  # macOS

# Start PostgreSQL
sudo systemctl start postgresql  # Linux
brew services start postgresql  # macOS
```

#### 2. Tesseract Not Found
```
Error: Tesseract not found
```
**Solution**: Install Tesseract and add to PATH
```bash
# Verify installation
tesseract --version

# On Windows, add to PATH:
# C:\Program Files\Tesseract-OCR
```

#### 3. spaCy Model Not Found
```
OSError: [E050] Can't find model 'en_core_web_sm'
```
**Solution**: Download the model
```bash
python -m spacy download en_core_web_sm
```

#### 4. Memory Error During OCR
```
MemoryError: Unable to allocate array
```
**Solution**: Reduce batch size or DPI in `.env`
```bash
BATCH_SIZE=5
OCR_DPI=200
```

#### 5. Port Already in Use
```
Error: Address already in use
```
**Solution**: Change port or kill existing process
```bash
# Change port in app.py or use environment variable
PORT=5001 python app.py

# Or kill existing process
# Windows: netstat -ano | findstr :5000
# Linux/Mac: lsof -ti:5000 | xargs kill
```

## 📈 Performance Optimization

### For Large Document Collections

1. **Increase Database Connection Pool**:
```python
# In db.py
engine = create_engine(database_url, pool_size=20, max_overflow=40)
```

2. **Enable Parallel Processing**:
```bash
# In .env
MAX_WORKERS=8
```

3. **Use SSD Storage**: Store database and work files on SSD

4. **Optimize PostgreSQL**:
```sql
-- In postgresql.conf
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 16MB
```

## 🔄 Updating

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Update database schema (if changed)
python init_db.py

# Restart application
python app.py
```

## 📚 Additional Resources

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [spaCy Documentation](https://spacy.io/usage)
- [Tesseract OCR Documentation](https://tesseract-ocr.github.io/)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 💡 Tips

1. **Use virtual environment** to avoid dependency conflicts
2. **Regular backups** of PostgreSQL database
3. **Monitor disk space** when processing large document collections
4. **Use Tika server** for better format support
5. **Enable logging** for debugging issues

## 🆘 Getting Help

If you encounter issues:

1. Check the logs in `logs/ingestion.log`
2. Review the troubleshooting section above
3. Search existing GitHub issues
4. Create a new issue with:
   - Error message
   - Steps to reproduce
   - System information
   - Log files

---

**Happy Document Processing! 🎉**