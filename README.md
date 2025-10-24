# 🏛️ Legislation & Policy Ingestion Pipeline

A complete, production-ready system for ingesting, processing, and managing legislation and policy documents with advanced NLP, OCR capabilities, and a luxurious web interface.

## ✨ Features

- **📄 Multi-format Support**: PDF (native & scanned), HTML pages
- **🔍 Intelligent Text Extraction**: PyMuPDF → Tika → OCR fallback chain
- **🤖 Advanced NLP**: Named Entity Recognition, citation detection, keyword extraction, summarization
- **📊 PostgreSQL Storage**: Full-text search, audit trails, version control
- **🎨 Luxurious Web UI**: Modern, responsive interface for document management
- **⚡ CLI Tools**: Powerful command-line interface for batch processing
- **🧪 Comprehensive Tests**: Full test coverage with pytest

## 🚀 Quick Start

### Prerequisites

**System Packages:**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y poppler-utils tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin postgresql

# macOS (with Homebrew)
brew install poppler tesseract tesseract-lang postgresql

# Windows (with Chocolatey)
choco install poppler tesseract postgresql
```

**Python 3.8+** is required.

### Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd legislation-ingestion-pipeline
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

4. **Download NLP models**:
```bash
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt stopwords wordnet
```

5. **Setup PostgreSQL**:
```bash
# Create database
createdb legislation_db

# Or using psql
psql -U postgres
CREATE DATABASE legislation_db;
\q
```

6. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

7. **Initialize database**:
```bash
python init_db.py
```

8. **Start the web application**:
```bash
python app.py
```

Visit `http://localhost:5000` to access the luxurious web interface! 🎉

## 🎨 Web Interface

The application includes a beautiful, modern web interface with:

- **Dashboard**: Overview of all documents with statistics
- **Document Upload**: Drag-and-drop interface for PDFs
- **Search**: Full-text search with filters
- **Document Viewer**: Rich document display with sections, entities, and citations
- **Analytics**: Visual insights into your document collection
- **Dark Mode**: Eye-friendly dark theme

## 💻 CLI Usage

### Ingest Documents

```bash
# From folder
python ingest_cli.py run --data ./data

# From zip file
python ingest_cli.py run --zip data.zip

# From URL list
python ingest_cli.py run --url-list data/html_links.json
```

### Reprocess Document

```bash
python ingest_cli.py reprocess --id <document_uuid>
```

### View Statistics

```bash
python ingest_cli.py stats
```

## 📁 Data Input Format

### Folder Structure
```
data/
├── pdfs/
│   ├── document1.pdf
│   ├── document2.pdf
│   └── ...
├── html_links.json  # Optional
└── metadata_seed.json  # Optional
```

### html_links.json
```json
[
  {
    "url": "https://example.gov/policy1.html",
    "title": "Policy Document 1",
    "jurisdiction": "Federal"
  }
]
```

### metadata_seed.json
```json
{
  "document1.pdf": {
    "jurisdiction": "Maharashtra",
    "doc_type": "Act",
    "source_url": "https://example.gov/doc1.pdf"
  }
}
```

## 🗄️ Database Schema

The system uses PostgreSQL with:
- **documents**: Core document metadata and content
- **sections**: Document sections with hierarchical structure
- **entities**: Named entities (NER results)
- **citations**: Cross-references between documents
- **jurisdictions**: Geographic/administrative regions
- **sources**: Document sources
- **extraction_audit**: Processing history

Full schema in `schema.sql`.

## 🏗️ Architecture

### Processing Pipeline

1. **Input Loader**: Handles folders, zip files, and URLs
2. **Text Extraction**: PyMuPDF → Tika → OCR fallback
3. **Metadata Extraction**: Regex patterns and heuristics
4. **Section Splitting**: Structure-aware parsing
5. **NLP Processing**: NER, citations, keywords, summarization
6. **Storage**: PostgreSQL with full-text indexing

### Text Extraction Fallback Chain

```
PyMuPDF (Fast, native PDFs)
    ↓ (if insufficient text)
Apache Tika (Complex formats)
    ↓ (if still insufficient)
OCR (pdf2image + Tesseract)
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test categories
pytest tests/test_text_extraction.py
pytest tests/test_section_splitter.py
pytest tests/test_db.py

# With coverage
pytest tests/ --cov=. --cov-report=html
```

## 🔧 Configuration

### Environment Variables

```bash
# Required
DATABASE_URL=postgresql://user:pass@localhost:5432/legislation_db

# Optional
OPENAI_API_KEY=sk-...  # For better summarization
TIKA_SERVER_URL=http://localhost:9998  # If using Tika server
LOG_LEVEL=INFO
LOG_FILE=logs/ingestion.log
SECRET_KEY=your-secret-key-here  # For web app sessions
```

## 📊 Performance Notes

- **Batch Processing**: Process 10-50 documents per batch
- **OCR Limits**: Limit concurrent OCR (CPU intensive)
- **Caching**: Text cached by file checksum
- **Reprocessing**: Only when checksum changes
- **Database**: Use connection pooling for high loads

## 🗺️ Site-specific Mappings

The `mappings/` folder contains YAML configurations for government websites:
- `legislative_gov_in.yaml`: Indian Parliament legislation
- `egazette_nic_in.yaml`: Official Gazette of India

## 🐛 Troubleshooting

### Common Issues

**OCR not working**
```bash
# Check Tesseract installation
tesseract --version

# Install language packs
sudo apt-get install tesseract-ocr-eng tesseract-ocr-hin
```

**PDF extraction fails**
```bash
# Check poppler installation
pdftoppm -v

# Install poppler
sudo apt-get install poppler-utils
```

**Database connection errors**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U postgres -d legislation_db
```

**Memory issues**
- Reduce batch size in configuration
- Increase system swap space
- Process large PDFs individually

## 📚 API Documentation

The web application exposes a REST API:

- `GET /api/documents` - List all documents
- `GET /api/documents/<id>` - Get document details
- `POST /api/documents/upload` - Upload new document
- `GET /api/search?q=<query>` - Search documents
- `GET /api/stats` - Get statistics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- spaCy for NLP capabilities
- PyMuPDF for PDF processing
- Tesseract OCR for text extraction
- PostgreSQL for robust storage

## 📞 Support

For issues and questions:
- GitHub Issues: [repository-url]/issues
- Documentation: [repository-url]/wiki

---

Made with ❤️ for better legislation management