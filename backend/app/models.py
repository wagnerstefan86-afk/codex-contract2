from sqlalchemy import JSON, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Contract(Base):
    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))

    documents: Mapped[list["Document"]] = relationship("Document", back_populates="contract", cascade="all,delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(255))
    source_type: Mapped[str] = mapped_column(String(32), default="text")
    raw_text: Mapped[str] = mapped_column(Text)

    contract: Mapped[Contract] = relationship("Contract", back_populates="documents")
    paragraphs: Mapped[list["Paragraph"]] = relationship("Paragraph", back_populates="document", cascade="all,delete-orphan")


class Paragraph(Base):
    __tablename__ = "paragraphs"
    __table_args__ = (UniqueConstraint("document_id", "ordinal", name="uq_document_paragraph_ordinal"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"))
    heading: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ordinal: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)

    document: Mapped[Document] = relationship("Document", back_populates="paragraphs")
    findings: Mapped[list["Finding"]] = relationship("Finding", back_populates="paragraph", cascade="all,delete-orphan")


class RiskTopic(Base):
    __tablename__ = "risk_topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True)
    label_de: Mapped[str] = mapped_column(String(255))

    findings: Mapped[list["Finding"]] = relationship("Finding", back_populates="risk_topic")


class Finding(Base):
    __tablename__ = "findings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    paragraph_id: Mapped[int] = mapped_column(ForeignKey("paragraphs.id", ondelete="CASCADE"))
    risk_topic_id: Mapped[int] = mapped_column(ForeignKey("risk_topics.id"))
    title: Mapped[str] = mapped_column(String(255))
    category: Mapped[str] = mapped_column(String(64))
    severity: Mapped[str] = mapped_column(String(16))
    rationale: Mapped[str] = mapped_column(Text)
    negotiation_relevance: Mapped[str] = mapped_column(Text)
    recommendation: Mapped[str] = mapped_column(Text)
    scope_text: Mapped[str] = mapped_column(Text)
    trigger_spans: Mapped[list] = mapped_column(JSON, default=list)
    heading_path: Mapped[str] = mapped_column(String(255), default="")
    page_range: Mapped[str] = mapped_column(String(32), default="1-1")
    confidence: Mapped[float] = mapped_column(Float, default=0.5)

    paragraph: Mapped[Paragraph] = relationship("Paragraph", back_populates="findings")
    risk_topic: Mapped[RiskTopic] = relationship("RiskTopic", back_populates="findings")
    evidence_references: Mapped[list["EvidenceReference"]] = relationship(
        "EvidenceReference", back_populates="finding", cascade="all,delete-orphan"
    )


class EvidenceReference(Base):
    __tablename__ = "evidence_references"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    finding_id: Mapped[int] = mapped_column(ForeignKey("findings.id", ondelete="CASCADE"))
    paragraph_id: Mapped[int] = mapped_column(ForeignKey("paragraphs.id", ondelete="CASCADE"))
    quote: Mapped[str] = mapped_column(Text)
    start_char: Mapped[int] = mapped_column(Integer)
    end_char: Mapped[int] = mapped_column(Integer)

    finding: Mapped[Finding] = relationship("Finding", back_populates="evidence_references")
