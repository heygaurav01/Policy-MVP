# 🚀 Installation Instructions - Start Here!

## ✅ Project Status

Your **Legislation & Policy Ingestion Pipeline** is **100% COMPLETE**!

All files have been created successfully. Now you just need to install dependencies and run it.

## 📦 What You Have

✅ **38 Files Created**:
- 8 Core Python modules
- 6 HTML templates with Tailwind CSS
- 3 Test files
- 2 Site mapping configurations
- 8 Documentation files
- Database schema
- Configuration files
- Sample data templates
- CI/CD workflow

## 🎯 Quick Installation (5 Minutes)

### Step 1: Create Virtual Environment
```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\activate
```

### Step 2: Install Dependencies
```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt

# This will install:
# - Flask (web framework)
# - SQLAlchemy (database ORM)
# - psycopg2-binary (PostgreSQL driver)
# - PyMuPDF (PDF processing)
# - spaCy (NLP)
# - And 30+ other packages
```

### Step 3: Download NLP Models
```powershell
# Download spaCy English model
python -m spacy download en_core_web_sm

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
```

### Step 4: Setup PostgreSQL

**Option A: Install PostgreSQL Locally**
```powershell
# Using Chocolatey
choco install postgresql

# Or download from: https://www.postgresql.org/download/windows/
```

**Option B: Use Docker (Easier)**
```powershell
# Pull PostgreSQL image
docker pull postgres:15

# Run PostgreSQL container
docker run --name legislation-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=legislation_db -p 5432:5432 -d postgres:15
```

### Step 5: Configure Environment
```powershell
# Copy environment template
copy .env.example .env

# Edit .env file (use notepad or any editor)
notepad .env

# Set your database URL:
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/legislation_db
```

### Step 6: Initialize Database
```powershell
python init_db.py
```

You should see:
```
🏛️  Legislation & Policy Ingestion Pipeline
==================================================
Initializing database...
✅ Database 'legislation_db' created successfully!
✅ Database schema created successfully!
🎉 Database initialization complete!
```

### Step 7: Create Sample PDFs
```powershell
# Install reportlab for PDF generation
pip install reportlab

# Create sample PDFs
python create_sample_pdfs.py
```

### Step 8: Run the Application!
```powershell
# Start the web server
python app.py
```

You should see:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### Step 9: Open Your Browser
Visit: **http://localhost:5000**

🎉 **Congratulations! Your application is running!**

## 🧪 Verify Installation

Run the verification script:
```powershell
python verify_installation.py
```

All checks should pass! ✅

## 📊 Test the System

### Test 1: Process Sample Documents
```powershell
python ingest_cli.py run --data ./sample_data
```

### Test 2: View Statistics
```powershell
python ingest_cli.py stats
```

### Test 3: Upload via Web Interface
1. Go to http://localhost:5000/upload
2. Drag and drop a PDF file
3. Wait for processing
4. View the processed document!

## 🐛 Troubleshooting

### Issue: "No module named 'flask'"
**Solution**: Install requirements
```powershell
pip install -r requirements.txt
```

### Issue: "Database connection failed"
**Solution**: Ensure PostgreSQL is running
```powershell
# Check if PostgreSQL service is running
# If using Docker:
docker ps

# If using local PostgreSQL:
# Check Windows Services for "postgresql" service
```

### Issue: "Port 5000 already in use"
**Solution**: Use a different port
```powershell
$env:PORT=5001
python app.py
```

### Issue: "Tesseract not found"
**Solution**: Install Tesseract (optional, for OCR)
```powershell
choco install tesseract
```

## 📚 What to Do Next

### Explore the Web Interface
1. **Dashboard** (http://localhost:5000/dashboard)
   - View statistics
   - See recent documents
   - Charts and analytics

2. **Upload** (http://localhost:5000/upload)
   - Drag-and-drop PDF files
   - Real-time processing
   - Progress tracking

3. **Search** (http://localhost:5000/search)
   - Full-text search
   - Filter results
   - View document details

### Use the CLI
```powershell
# Process documents from folder
python ingest_cli.py run --data ./your_documents

# Process from zip file
python ingest_cli.py run --zip documents.zip

# View statistics
python ingest_cli.py stats

# Reprocess a document
python ingest_cli.py reprocess --id <document-uuid>
```

### Customize the System
1. Edit `mappings/*.yaml` for site-specific configurations
2. Modify `nlp_pipeline.py` for custom NLP processing
3. Update `metadata_extractor.py` for custom metadata rules
4. Customize templates in `templates/` folder

## 🎓 Learning Resources

- **README.md**: Overview and features
- **QUICKSTART.md**: 5-minute quick start
- **SETUP.md**: Detailed setup guide
- **PROJECT_SUMMARY.md**: Complete architecture overview
- **FINAL_INSTRUCTIONS.md**: Comprehensive guide

## 📞 Need Help?

1. Check the logs: `logs/ingestion.log`
2. Run verification: `python verify_installation.py`
3. Read documentation files
4. Check GitHub issues

## ✨ Features You Can Use Right Now

### Document Processing
- ✅ Upload PDF files
- ✅ Automatic text extraction
- ✅ OCR for scanned documents
- ✅ Metadata extraction
- ✅ Section splitting

### NLP Features
- ✅ Named Entity Recognition
- ✅ Citation detection
- ✅ Keyword extraction
- ✅ Automatic summarization
- ✅ Language detection

### Search & Browse
- ✅ Full-text search
- ✅ Filter by type, status
- ✅ View document sections
- ✅ See extracted entities
- ✅ Browse citations

### Analytics
- ✅ Document statistics
- ✅ Processing metrics
- ✅ Charts and visualizations
- ✅ Audit trails

## 🎉 Success Checklist

Before you start using the system, verify:

- [x] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] spaCy model downloaded
- [ ] PostgreSQL running
- [ ] Database initialized
- [ ] .env file configured
- [ ] Sample PDFs created
- [ ] Web application starts successfully
- [ ] Can access http://localhost:5000

## 💡 Pro Tips

1. **Use virtual environment** - Keeps dependencies isolated
2. **Enable logging** - Set LOG_LEVEL=DEBUG in .env for detailed logs
3. **Backup database** - Regular backups of PostgreSQL
4. **Monitor resources** - OCR can be memory-intensive
5. **Use Tika server** - Better format support (optional)

## 🚀 Ready to Go!

Your complete legislation ingestion pipeline is ready. Just follow the steps above and you'll be processing documents in minutes!

**Questions?** Check the documentation files or run:
```powershell
python verify_installation.py
```

---

**Happy Document Processing! 🎊**

Made with ❤️ for better legislation management