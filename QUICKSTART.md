# ⚡ Quick Start Guide

Get up and running with the Legislation & Policy Ingestion Pipeline in 5 minutes!

## 🎯 Prerequisites

- Python 3.8+
- PostgreSQL 12+
- 10 minutes of your time

## 🚀 Installation (5 Steps)

### Step 1: Install System Dependencies

**Windows:**
```powershell
choco install python postgresql poppler tesseract
```

**macOS:**
```bash
brew install python postgresql poppler tesseract
```

**Linux (Ubuntu):**
```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip postgresql poppler-utils tesseract-ocr
```

### Step 2: Clone and Setup
```bash
# Clone repository
git clone <repository-url>
cd legislation-ingestion-pipeline

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Download NLP Models
```bash
python -m spacy download en_core_web_sm
```

### Step 4: Setup Database
```bash
# Create database
createdb legislation_db

# Copy environment file
cp .env.example .env

# Initialize database
python init_db.py
```

### Step 5: Create Sample Data & Run
```bash
# Install reportlab for PDF generation
pip install reportlab

# Create sample PDFs
python create_sample_pdfs.py

# Process sample documents
python ingest_cli.py run --data ./sample_data

# Start web application
python app.py
```

## 🎉 You're Done!

Open your browser and visit: **http://localhost:5000**

## 📖 What's Next?

### Upload Your First Document
1. Click "Upload" in the navigation
2. Drag and drop a PDF file
3. Wait for processing
4. View the processed document!

### Search Documents
1. Click "Search" in the navigation
2. Enter keywords (e.g., "Act 2024")
3. Browse results

### View Dashboard
1. Click "Dashboard" to see statistics
2. View recent documents
3. See charts and analytics

## 💡 Common Commands

```bash
# Process documents from folder
python ingest_cli.py run --data ./your_data_folder

# Process from zip file
python ingest_cli.py run --zip data.zip

# View statistics
python ingest_cli.py stats

# Start web app on different port
PORT=8000 python app.py
```

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql  # Linux
brew services list  # macOS

# Start PostgreSQL
sudo systemctl start postgresql  # Linux
brew services start postgresql  # macOS
```

### Tesseract Not Found
```bash
# Verify installation
tesseract --version

# If not found, reinstall
# Windows: choco install tesseract
# macOS: brew install tesseract
# Linux: sudo apt-get install tesseract-ocr
```

### Port Already in Use
```bash
# Use different port
PORT=5001 python app.py
```

## 📚 Learn More

- Full documentation: [README.md](README.md)
- Detailed setup: [SETUP.md](SETUP.md)
- Project overview: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

## 🆘 Need Help?

- Check logs: `logs/ingestion.log`
- GitHub Issues: [repository-url]/issues
- Documentation: [repository-url]/wiki

---

**Happy Processing! 🎉**