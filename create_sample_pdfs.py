"""
Create sample PDF files for testing.
"""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from pathlib import Path

def create_sample_act():
    """Create a sample Act PDF."""
    filename = "sample_data/pdfs/sample_act.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height - inch, "THE SAMPLE ACT, 2024")
    
    # Subtitle
    c.setFont("Helvetica", 12)
    c.drawCentredString(width/2, height - 1.5*inch, "An Act to provide for sample legislation")
    c.drawCentredString(width/2, height - 1.8*inch, "Enacted by Parliament of India")
    c.drawCentredString(width/2, height - 2.1*inch, "Date of Enactment: 15th January, 2024")
    
    # Content
    y = height - 3*inch
    c.setFont("Helvetica-Bold", 14)
    c.drawString(inch, y, "CHAPTER I")
    y -= 0.3*inch
    c.drawString(inch, y, "Preliminary")
    
    y -= 0.5*inch
    c.setFont("Helvetica-Bold", 12)
    c.drawString(inch, y, "Section 1. Short title and commencement")
    
    y -= 0.3*inch
    c.setFont("Helvetica", 11)
    text = "(1) This Act may be called the Sample Act, 2024."
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.25*inch
    text = "(2) It shall come into force on such date as the Central Government may,"
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.2*inch
    text = "by notification in the Official Gazette, appoint."
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.5*inch
    c.setFont("Helvetica-Bold", 12)
    c.drawString(inch, y, "Section 2. Definitions")
    
    y -= 0.3*inch
    c.setFont("Helvetica", 11)
    text = "In this Act, unless the context otherwise requires:"
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.3*inch
    text = '(a) "authority" means the authority constituted under Section 3;'
    c.drawString(inch + 0.5*inch, y, text)
    
    y -= 0.25*inch
    text = '(b) "document" means any written, printed or electronic record;'
    c.drawString(inch + 0.5*inch, y, text)
    
    y -= 0.25*inch
    text = '(c) "prescribed" means prescribed by rules made under this Act.'
    c.drawString(inch + 0.5*inch, y, text)
    
    y -= 0.5*inch
    c.setFont("Helvetica-Bold", 14)
    c.drawString(inch, y, "CHAPTER II")
    y -= 0.3*inch
    c.drawString(inch, y, "The Authority")
    
    y -= 0.5*inch
    c.setFont("Helvetica-Bold", 12)
    c.drawString(inch, y, "Section 3. Constitution of Authority")
    
    y -= 0.3*inch
    c.setFont("Helvetica", 11)
    text = "(1) The Central Government shall, by notification, constitute an authority"
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.2*inch
    text = "to be known as the Sample Authority for the purposes of this Act."
    c.drawString(inch + 0.3*inch, y, text)
    
    c.save()
    print(f"✅ Created: {filename}")

def create_sample_regulation():
    """Create a sample Regulation PDF."""
    filename = "sample_data/pdfs/sample_regulation.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width/2, height - inch, "SAMPLE REGULATIONS, 2024")
    
    c.setFont("Helvetica", 11)
    c.drawCentredString(width/2, height - 1.5*inch, "Issued under the Sample Act, 2024")
    c.drawCentredString(width/2, height - 1.8*inch, "Government of Maharashtra")
    c.drawCentredString(width/2, height - 2.1*inch, "Notification No. REG/2024/001")
    
    y = height - 3*inch
    c.setFont("Helvetica-Bold", 12)
    c.drawString(inch, y, "Rule 1. Application")
    
    y -= 0.3*inch
    c.setFont("Helvetica", 11)
    text = "These regulations shall apply to all entities registered under the Sample Act."
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.5*inch
    c.setFont("Helvetica-Bold", 12)
    c.drawString(inch, y, "Rule 2. Registration Process")
    
    y -= 0.3*inch
    c.setFont("Helvetica", 11)
    text = "(1) Every entity shall submit an application in Form A."
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.25*inch
    text = "(2) The application shall be accompanied by the prescribed fee."
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.25*inch
    text = "(3) The authority shall process the application within 30 days."
    c.drawString(inch + 0.3*inch, y, text)
    
    c.save()
    print(f"✅ Created: {filename}")

def create_sample_policy():
    """Create a sample Policy PDF."""
    filename = "sample_data/pdfs/sample_policy.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width/2, height - inch, "SAMPLE POLICY DOCUMENT")
    
    c.setFont("Helvetica", 11)
    c.drawCentredString(width/2, height - 1.5*inch, "Department of Policy Implementation")
    c.drawCentredString(width/2, height - 1.8*inch, "Government of Karnataka")
    c.drawCentredString(width/2, height - 2.1*inch, "Draft for Public Consultation")
    
    y = height - 3*inch
    c.setFont("Helvetica-Bold", 14)
    c.drawString(inch, y, "1. Introduction")
    
    y -= 0.4*inch
    c.setFont("Helvetica", 11)
    text = "This policy document outlines the framework for implementation of"
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.2*inch
    text = "digital governance initiatives in the state of Karnataka."
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.5*inch
    c.setFont("Helvetica-Bold", 14)
    c.drawString(inch, y, "2. Objectives")
    
    y -= 0.4*inch
    c.setFont("Helvetica", 11)
    text = "The key objectives of this policy are:"
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.3*inch
    text = "• To promote digital literacy among citizens"
    c.drawString(inch + 0.5*inch, y, text)
    
    y -= 0.25*inch
    text = "• To enhance government service delivery through technology"
    c.drawString(inch + 0.5*inch, y, text)
    
    y -= 0.25*inch
    text = "• To ensure data privacy and security"
    c.drawString(inch + 0.5*inch, y, text)
    
    y -= 0.5*inch
    c.setFont("Helvetica-Bold", 14)
    c.drawString(inch, y, "3. Implementation Timeline")
    
    y -= 0.4*inch
    c.setFont("Helvetica", 11)
    text = "Phase 1 (2024-2025): Infrastructure development"
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.25*inch
    text = "Phase 2 (2025-2026): Pilot implementation"
    c.drawString(inch + 0.3*inch, y, text)
    
    y -= 0.25*inch
    text = "Phase 3 (2026-2027): Full-scale rollout"
    c.drawString(inch + 0.3*inch, y, text)
    
    c.save()
    print(f"✅ Created: {filename}")

if __name__ == '__main__':
    print("📄 Creating sample PDF files...")
    print()
    
    # Ensure directory exists
    Path("sample_data/pdfs").mkdir(parents=True, exist_ok=True)
    
    try:
        create_sample_act()
        create_sample_regulation()
        create_sample_policy()
        print()
        print("✅ All sample PDFs created successfully!")
        print("📁 Location: sample_data/pdfs/")
    except Exception as e:
        print(f"❌ Error creating PDFs: {e}")
        print("💡 Install reportlab: pip install reportlab")