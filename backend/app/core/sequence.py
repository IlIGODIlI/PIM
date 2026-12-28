from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, text
from sqlalchemy.orm import Session

from app.core.database import Base


class DocumentSequence(Base):
    __tablename__ = "document_sequences"
    doc_type = Column(String, primary_key=True)
    year = Column(Integer, primary_key=True)
    last_seq = Column(Integer, nullable=False)


def generate_document_sequence(db: Session, doc_type: str) -> str:
    """Return the next number, such as DMD-2027-000042.

    Reading the last number and then writing it back would give two simultaneous
    requests the same number. A single statement lets the database do both steps.
    """
    year = datetime.now(timezone.utc).year
    number = db.execute(
        text(
            "INSERT INTO document_sequences (doc_type, year, last_seq) VALUES (:type, :year, 1) "
            "ON CONFLICT (doc_type, year) DO UPDATE SET last_seq = document_sequences.last_seq + 1 "
            "RETURNING last_seq"
        ),
        {"type": doc_type, "year": year},
    ).scalar_one()
    return f"{doc_type}-{year}-{number:06d}"
