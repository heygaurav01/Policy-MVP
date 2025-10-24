"""
Verification script to check if all components are properly set up.
"""

import sys
import os
from pathlib import Path

def print_header(text):
    """Print a formatted header."""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_python_version():
    """Check Python version."""
    print("✓ Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"  ❌ Python {version.major}.{version.minor}.{version.micro} (Need 3.8+)")
        return False

def check_required_packages():
    """Check if required packages are installed."""
    print("\n✓ Checking required packages...")
    
    packages = {
        'flask': 'Flask',
        'sqlalchemy': 'SQLAlchemy',
        'psycopg2': 'psycopg2-binary',
        'fitz': 'PyMuPDF',
        'click': 'Click',
        'dotenv': 'python-dotenv',
    }
    
    all_ok = True
    for module, package in packages.items():
        try:
            __import__(module)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} (Not installed)")
            all_ok = False
    
    return all_ok

def check_optional_packages():
    """Check optional packages."""
    print("\n✓ Checking optional packages...")
    
    packages = {
        'spacy': 'spaCy',
        'nltk': 'NLTK',
        'sklearn': 'scikit-learn',
        'PIL': 'Pillow',
        'pdf2image': 'pdf2image',
        'pytesseract': 'pytesseract',
    }
    
    for module, package in packages.items():
        try:
            __import__(module)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ⚠️  {package} (Optional, not installed)")

def check_project_structure():
    """Check if all required files exist."""
    print("\n✓ Checking project structure...")
    
    required_files = [
        'README.md',
        'requirements.txt',
        'schema.sql',
        'init_db.py',
        'app.py',
        'ingest_cli.py',
        'db.py',
        'text_extractors.py',
        'ocr_helpers.py',
        'section_splitter.py',
        'nlp_pipeline.py',
        'metadata_extractor.py',
        '.env.example',
    ]
    
    all_ok = True
    for file in required_files:
        if Path(file).exists():
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} (Missing)")
            all_ok = False
    
    return all_ok

def check_directories():
    """Check if required directories exist."""
    print("\n✓ Checking directories...")
    
    required_dirs = [
        'templates',
        'static',
        'tests',
        'sample_data',
        'mappings',
    ]
    
    all_ok = True
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"  ✅ {dir_name}/")
        else:
            print(f"  ❌ {dir_name}/ (Missing)")
            all_ok = False
    
    return all_ok

def check_templates():
    """Check if all templates exist."""
    print("\n✓ Checking templates...")
    
    templates = [
        'base.html',
        'index.html',
        'dashboard.html',
        'upload.html',
        'search.html',
        'document.html',
    ]
    
    all_ok = True
    for template in templates:
        template_path = Path('templates') / template
        if template_path.exists():
            print(f"  ✅ {template}")
        else:
            print(f"  ❌ {template} (Missing)")
            all_ok = False
    
    return all_ok

def check_environment():
    """Check environment configuration."""
    print("\n✓ Checking environment configuration...")
    
    if Path('.env').exists():
        print("  ✅ .env file exists")
        return True
    elif Path('.env.example').exists():
        print("  ⚠️  .env file not found (copy from .env.example)")
        return False
    else:
        print("  ❌ No environment configuration found")
        return False

def test_imports():
    """Test if core modules can be imported."""
    print("\n✓ Testing module imports...")
    
    modules = [
        'db',
        'text_extractors',
        'ocr_helpers',
        'section_splitter',
        'nlp_pipeline',
        'metadata_extractor',
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✅ {module}.py")
        except Exception as e:
            print(f"  ❌ {module}.py (Error: {str(e)[:50]})")
            all_ok = False
    
    return all_ok

def main():
    """Run all verification checks."""
    print_header("Legislation & Policy Ingestion Pipeline")
    print("Verification Script")
    print("\nThis script will verify your installation is complete.\n")
    
    results = []
    
    # Run all checks
    results.append(("Python Version", check_python_version()))
    results.append(("Required Packages", check_required_packages()))
    check_optional_packages()  # Optional, doesn't affect result
    results.append(("Project Structure", check_project_structure()))
    results.append(("Directories", check_directories()))
    results.append(("Templates", check_templates()))
    results.append(("Environment", check_environment()))
    results.append(("Module Imports", test_imports()))
    
    # Summary
    print_header("Verification Summary")
    
    all_passed = all(result[1] for result in results)
    
    for check_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {check_name}")
    
    print("\n" + "="*60)
    
    if all_passed:
        print("\n🎉 All checks passed! Your installation is complete.")
        print("\nNext steps:")
        print("  1. Copy .env.example to .env and configure database")
        print("  2. Run: python init_db.py")
        print("  3. Run: python create_sample_pdfs.py")
        print("  4. Run: python app.py")
        print("  5. Visit: http://localhost:5000")
    else:
        print("\n⚠️  Some checks failed. Please review the errors above.")
        print("\nTo fix:")
        print("  1. Install missing packages: pip install -r requirements.txt")
        print("  2. Ensure all files are present")
        print("  3. Run this script again")
    
    print("\n" + "="*60 + "\n")
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
