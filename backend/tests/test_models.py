import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Document, Paragraph
from app.seeds import run_seed


def test_paragraph_ordinal_unique_per_document(db_session):
    run_seed(db_session)
    doc = db_session.query(Document).first()
    duplicate = Paragraph(document_id=doc.id, ordinal=1, heading="h", text="x")
    db_session.add(duplicate)
    with pytest.raises(IntegrityError):
        db_session.commit()
