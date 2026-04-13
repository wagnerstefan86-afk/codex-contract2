from sqlalchemy import func, select

from app.models import Contract, Finding
from app.seeds import run_seed


def test_seed_idempotent(db_session):
    run_seed(db_session)
    first = db_session.scalar(select(func.count(Finding.id)))
    run_seed(db_session)
    second = db_session.scalar(select(func.count(Finding.id)))
    assert first == second


def test_seed_parent_update(db_session):
    run_seed(db_session)
    c = db_session.scalar(select(Contract).where(Contract.external_id == "DEMO-CONTRACT"))
    c.title = "Alt"
    db_session.commit()
    run_seed(db_session)
    c2 = db_session.scalar(select(Contract).where(Contract.external_id == "DEMO-CONTRACT"))
    assert c2.title == "Demo Rahmenvertrag IT-Services"
