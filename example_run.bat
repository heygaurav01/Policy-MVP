@echo off
REM Example run script for Windows
REM Legislation & Policy Ingestion Pipeline

echo ============================================
echo   Legislation ^& Policy Ingestion Pipeline
echo ============================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Please run setup first:
    echo    python -m venv venv
    echo    venv\Scripts\activate
    echo    pip install -r requirements.txt
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Check if database is initialized
echo Checking database...
python -c "from db import db_manager; db_manager.get_session().close()" 2>nul
if errorlevel 1 (
    echo Database not initialized. Initializing now...
    python init_db.py
)

REM Run sample ingestion
echo.
echo Processing sample documents...
python ingest_cli.py run --data ./sample_data

REM Show statistics
echo.
echo Showing statistics...
python ingest_cli.py stats

REM Query some data
echo.
echo Sample database queries:
echo.

python -c "from db import db_manager, Document; from sqlalchemy import func; session = db_manager.get_session(); total = session.query(Document).count(); print(f'Total documents: {total}'); docs = session.query(Document).order_by(Document.created_at.desc()).limit(5).all(); print('\nRecent documents:'); [print(f'  - {doc.title} ({doc.doc_type})') for doc in docs]; by_type = session.query(Document.doc_type, func.count(Document.id)).group_by(Document.doc_type).all(); print('\nDocuments by type:'); [print(f'  - {doc_type}: {count}') for doc_type, count in by_type]; session.close()"

echo.
echo Example run complete!
echo.
echo To start the web interface, run:
echo    python app.py
echo.
echo Then visit: http://localhost:5000

pause