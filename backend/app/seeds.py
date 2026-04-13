from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import Contract, Document, EvidenceReference, Finding, Paragraph, RiskTopic
from .rules import generate_findings_for_paragraph

TOPICS = [
    ("AUDIT", "Auditrechte"),
    ("CERT", "Zertifizierungen/Nachweise"),
    ("BCM", "BCM/ITSCM/Verfügbarkeit"),
    ("INCIDENT", "Incident-/Meldepflichten"),
    ("SUBPROC", "Subdienstleister"),
    ("LIABILITY", "Haftung / Risikoübernahme"),
    ("CHANGE", "Leistungsänderungen / Change"),
    ("EXIT", "Exit / Rückgabe / Unterstützungsleistungen"),
]

DEMO_TEXT = """1. Audit und Zertifikat\nDer Kunde erhält ein Audit nur nach Vorankündigung. Ein Zertifikat wird nicht garantiert.\n\n2. Incident und Haftung\nEin Incident wird gemeldet, aber ohne feste Frist. Haftung ist unbegrenzt.\n\n3. Exit und Subdienstleister\nExit Support ist optional. Subdienstleister können ohne Zustimmung eingesetzt werden."""


def _upsert_topic(db: Session, code: str, label_de: str) -> RiskTopic:
    topic = db.scalar(select(RiskTopic).where(RiskTopic.code == code))
    if topic:
        topic.label_de = label_de
        return topic
    topic = RiskTopic(code=code, label_de=label_de)
    db.add(topic)
    return topic


def run_seed(db: Session) -> None:
    topic_map: dict[str, RiskTopic] = {}
    for code, label in TOPICS:
        topic_map[code] = _upsert_topic(db, code, label)
    db.flush()

    contract = db.scalar(select(Contract).where(Contract.external_id == "DEMO-CONTRACT"))
    if not contract:
        contract = Contract(external_id="DEMO-CONTRACT", title="Demo Rahmenvertrag IT-Services")
        db.add(contract)
    else:
        contract.title = "Demo Rahmenvertrag IT-Services"
    db.flush()

    document = db.scalar(select(Document).where(Document.external_id == "DEMO-DOC-001"))
    if not document:
        document = Document(
            external_id="DEMO-DOC-001",
            contract_id=contract.id,
            name="Demo Vertragstext",
            source_type="text",
            raw_text=DEMO_TEXT,
        )
        db.add(document)
    else:
        document.contract_id = contract.id
        document.name = "Demo Vertragstext"
        document.raw_text = DEMO_TEXT
    db.flush()

    paragraphs = [p.strip() for p in DEMO_TEXT.split("\n\n") if p.strip()]
    existing = {p.ordinal: p for p in db.scalars(select(Paragraph).where(Paragraph.document_id == document.id)).all()}
    for idx, para_text in enumerate(paragraphs, start=1):
        first_line = para_text.split("\n", 1)[0]
        body = para_text.split("\n", 1)[1] if "\n" in para_text else para_text
        para = existing.pop(idx, None)
        if not para:
            para = Paragraph(document_id=document.id, ordinal=idx, heading=first_line, text=body)
            db.add(para)
        else:
            para.heading = first_line
            para.text = body
    for orphan in existing.values():
        db.delete(orphan)
    db.flush()

    for para in db.scalars(select(Paragraph).where(Paragraph.document_id == document.id)).all():
        rule_matches = generate_findings_for_paragraph(f"{para.heading} {para.text}")
        keep_keys = set()
        for pos, match in enumerate(rule_matches, start=1):
            ext_id = f"DEMO-F-{para.id}-{match.topic_code}-{pos}"
            keep_keys.add(ext_id)
            finding = db.scalar(select(Finding).where(Finding.external_id == ext_id))
            if not finding:
                finding = Finding(
                    external_id=ext_id,
                    paragraph_id=para.id,
                    risk_topic_id=topic_map[match.topic_code].id,
                    title=match.title,
                    category=match.category,
                    severity=match.severity,
                    rationale=match.rationale,
                    negotiation_relevance="Verhandlungsrelevant für Risikoallokation.",
                    recommendation=match.recommendation,
                    scope_text=para.text,
                    trigger_spans=[{"keyword": match.keyword}],
                    heading_path=para.heading or "",
                    page_range="1-1",
                    confidence=0.8,
                )
                db.add(finding)
            else:
                finding.risk_topic_id = topic_map[match.topic_code].id
                finding.title = match.title
                finding.category = match.category
                finding.severity = match.severity
                finding.rationale = match.rationale
                finding.recommendation = match.recommendation
                finding.scope_text = para.text
                finding.trigger_spans = [{"keyword": match.keyword}]

            db.flush()
            evidence = db.scalar(select(EvidenceReference).where(EvidenceReference.finding_id == finding.id))
            start_char = para.text.lower().find(match.keyword)
            end_char = start_char + len(match.keyword) if start_char >= 0 else len(match.keyword)
            quote = para.text[max(0, start_char - 10) : min(len(para.text), end_char + 40)] if start_char >= 0 else para.text[:80]
            if not evidence:
                db.add(
                    EvidenceReference(
                        finding_id=finding.id,
                        paragraph_id=para.id,
                        quote=quote,
                        start_char=max(start_char, 0),
                        end_char=max(end_char, len(match.keyword)),
                    )
                )
            else:
                evidence.paragraph_id = para.id
                evidence.quote = quote
                evidence.start_char = max(start_char, 0)
                evidence.end_char = max(end_char, len(match.keyword))

        stale = db.scalars(select(Finding).where(Finding.paragraph_id == para.id)).all()
        for finding in stale:
            if finding.external_id.startswith("DEMO-F-") and finding.external_id not in keep_keys:
                db.delete(finding)

    db.commit()


def main() -> None:
    with SessionLocal() as db:
        run_seed(db)
        print("Seed erfolgreich ausgeführt.")


if __name__ == "__main__":
    main()
