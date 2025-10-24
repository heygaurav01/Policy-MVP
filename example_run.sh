#!/bin/bash

# Example run script for Legislation & Policy Ingestion Pipeline
# This script demonstrates the complete workflow

echo "🏛️  Legislation & Policy Ingestion Pipeline"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first:"
    echo "   python -m venv venv"
    echo "   source venv/bin/activate  # On Windows: venv\\Scripts\\activate"
    echo "   pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if database is initialized
echo "🔧 Checking database..."
python -c "from db import db_manager; db_manager.get_session().close()" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Database not initialized. Initializing now..."
    python init_db.py
fi

# Run sample ingestion
echo ""
echo "📄 Processing sample documents..."
python ingest_cli.py run --data ./sample_data

# Show statistics
echo ""
echo "📊 Showing statistics..."
python ingest_cli.py stats

# Query some data
echo ""
echo "🔍 Sample database queries:"
echo ""

python << EOF
from db import db_manager, Document
from sqlalchemy import func

session = db_manager.get_session()

# Count documents
total = session.query(Document).count()
print(f"Total documents: {total}")

# Show recent documents
print(f"\nRecent documents:")
docs = session.query(Document).order_by(Document.created_at.desc()).limit(5).all()
for doc in docs:
    print(f"  - {doc.title} ({doc.doc_type})")

# Count by type
print(f"\nDocuments by type:")
by_type = session.query(Document.doc_type, func.count(Document.id)).group_by(Document.doc_type).all()
for doc_type, count in by_type:
    print(f"  - {doc_type}: {count}")

session.close()
EOF

echo ""
echo "✅ Example run complete!"
echo ""
echo "🌐 To start the web interface, run:"
echo "   python app.py"
echo ""
echo "Then visit: http://localhost:5000"