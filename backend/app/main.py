from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from .database import get_db
from .models import Contract, Document, Finding, Paragraph, RiskTopic
from .rules import generate_findings_for_paragraph
from .schemas import ContractOut, DocumentOut, FindingOut, UploadResponse

app = FastAPI(title="InfoSec Contract Review API", version="0.1.0")


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/contracts", response_model=list[ContractOut])
def list_contracts(db: Session = Depends(get_db)):
    return db.scalars(select(Contract).order_by(Contract.id)).all()


@app.get("/api/documents/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    document = db.scalar(
        select(Document)
        .options(
            selectinload(Document.paragraphs)
            .selectinload(Paragraph.findings)
            .selectinload(Finding.evidence_references),
            selectinload(Document.paragraphs).selectinload(Paragraph.findings).selectinload(Finding.risk_topic),
        )
        .where(Document.id == document_id)
    )
    if not document:
        raise HTTPException(status_code=404, detail="Dokument nicht gefunden")
    return document


@app.get("/api/findings", response_model=list[FindingOut])
def list_findings(db: Session = Depends(get_db)):
    findings = db.scalars(
        select(Finding).options(selectinload(Finding.evidence_references), selectinload(Finding.risk_topic)).order_by(Finding.id)
    ).all()
    result = []
    for finding in findings:
        payload = FindingOut.model_validate(finding, from_attributes=True).model_dump()
        payload["topic"] = finding.risk_topic.label_de
        result.append(payload)
    return result


@app.get("/api/management/top-risks")
def management_view(db: Session = Depends(get_db)):
    rows = db.execute(
        select(RiskTopic.label_de, Finding.severity, func.count(Finding.id))
        .join(Finding, Finding.risk_topic_id == RiskTopic.id)
        .group_by(RiskTopic.label_de, Finding.severity)
        .order_by(func.count(Finding.id).desc())
    ).all()
    return [{"thema": r[0], "schweregrad": r[1], "anzahl": r[2]} for r in rows]


@app.post("/api/documents/upload", response_model=UploadResponse)
def upload_document(contract_external_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = file.file.read()
    if len(raw) == 0:
        raise HTTPException(status_code=400, detail="Hochgeladene Datei ist leer")
    text = raw.decode("utf-8", errors="ignore")
    contract = db.scalar(select(Contract).where(Contract.external_id == contract_external_id))
    if not contract:
        contract = Contract(external_id=contract_external_id, title=f"Vertrag {contract_external_id}")
        db.add(contract)
        db.flush()

    document_external_id = f"UP-{contract_external_id}-{file.filename}"
    existing_document = db.scalar(select(Document).where(Document.external_id == document_external_id))
    if existing_document:
        raise HTTPException(status_code=409, detail="Datei für diesen Vertrag bereits hochgeladen")

    doc = Document(
        external_id=document_external_id,
        contract_id=contract.id,
        name=file.filename,
        source_type="pdf" if file.filename.endswith(".pdf") else "text",
        raw_text=text,
    )
    db.add(doc)
    db.flush()

    sections = [p.strip() for p in text.split("\n\n") if p.strip()]
    for idx, sec in enumerate(sections, start=1):
        para = Paragraph(document_id=doc.id, ordinal=idx, heading=f"Abschnitt {idx}", text=sec)
        db.add(para)
        db.flush()

        matches = generate_findings_for_paragraph(sec)
        for pos, match in enumerate(matches, start=1):
            topic = db.scalar(select(RiskTopic).where(RiskTopic.code == match.topic_code))
            if not topic:
                continue
            db.add(
                Finding(
                    external_id=f"UPF-{doc.id}-{idx}-{pos}",
                    paragraph_id=para.id,
                    risk_topic_id=topic.id,
                    title=match.title,
                    category=match.category,
                    severity=match.severity,
                    rationale=match.rationale,
                    negotiation_relevance="Automatisch erkannt.",
                    recommendation=match.recommendation,
                    scope_text=sec,
                    trigger_spans=[{"keyword": match.keyword}],
                    heading_path=para.heading,
                    page_range="1-1",
                    confidence=0.7,
                )
            )

    db.commit()
    return UploadResponse(document_id=doc.id, paragraphs_created=len(sections))
