from sqlalchemy.orm import Session
from datetime import datetime
from sqlalchemy import text

def generate_document_sequence(db: Session, doc_type: str) -> str:
    year = datetime.utcnow().year
    
    # We use a simple counter table
    # This is a basic implementation for MVP
    db.execute(text("""
        CREATE TABLE IF NOT EXISTS document_sequences (
            doc_type VARCHAR PRIMARY KEY,
            year INTEGER,
            last_seq INTEGER
        )
    """))
    
    row = db.execute(text("SELECT last_seq, year FROM document_sequences WHERE doc_type = :dt"), {"dt": doc_type}).fetchone()
    
    if not row:
        seq = 1
        db.execute(text("INSERT INTO document_sequences (doc_type, year, last_seq) VALUES (:dt, :y, :s)"), 
                   {"dt": doc_type, "y": year, "s": seq})
    else:
        last_seq, last_year = row
        if last_year != year:
            seq = 1
        else:
            seq = last_seq + 1
        db.execute(text("UPDATE document_sequences SET last_seq = :s, year = :y WHERE doc_type = :dt"),
                   {"s": seq, "y": year, "dt": doc_type})
    
    # Format: TYPE-YYYY-000XXX
    return f"{doc_type}-{year}-{seq:06d}"
