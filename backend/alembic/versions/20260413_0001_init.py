"""init schema

Revision ID: 20260413_0001
Revises:
Create Date: 2026-04-13
"""
from alembic import op
import sqlalchemy as sa


revision = "20260413_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "contracts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("external_id", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
    )
    op.create_index("ix_contracts_external_id", "contracts", ["external_id"], unique=True)

    op.create_table(
        "risk_topics",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("label_de", sa.String(length=255), nullable=False),
    )
    op.create_index("ix_risk_topics_code", "risk_topics", ["code"], unique=True)

    op.create_table(
        "documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("external_id", sa.String(length=64), nullable=False),
        sa.Column("contract_id", sa.Integer(), sa.ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("source_type", sa.String(length=32), nullable=False),
        sa.Column("raw_text", sa.Text(), nullable=False),
    )
    op.create_index("ix_documents_external_id", "documents", ["external_id"], unique=True)

    op.create_table(
        "paragraphs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("document_id", sa.Integer(), sa.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("heading", sa.String(length=255), nullable=True),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.UniqueConstraint("document_id", "ordinal", name="uq_document_paragraph_ordinal"),
    )

    op.create_table(
        "findings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("external_id", sa.String(length=64), nullable=False),
        sa.Column("paragraph_id", sa.Integer(), sa.ForeignKey("paragraphs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("risk_topic_id", sa.Integer(), sa.ForeignKey("risk_topics.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("negotiation_relevance", sa.Text(), nullable=False),
        sa.Column("recommendation", sa.Text(), nullable=False),
        sa.Column("scope_text", sa.Text(), nullable=False),
        sa.Column("trigger_spans", sa.JSON(), nullable=False),
        sa.Column("heading_path", sa.String(length=255), nullable=False),
        sa.Column("page_range", sa.String(length=32), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
    )
    op.create_index("ix_findings_external_id", "findings", ["external_id"], unique=True)

    op.create_table(
        "evidence_references",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("finding_id", sa.Integer(), sa.ForeignKey("findings.id", ondelete="CASCADE"), nullable=False),
        sa.Column("paragraph_id", sa.Integer(), sa.ForeignKey("paragraphs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("quote", sa.Text(), nullable=False),
        sa.Column("start_char", sa.Integer(), nullable=False),
        sa.Column("end_char", sa.Integer(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("evidence_references")
    op.drop_index("ix_findings_external_id", table_name="findings")
    op.drop_table("findings")
    op.drop_table("paragraphs")
    op.drop_index("ix_documents_external_id", table_name="documents")
    op.drop_table("documents")
    op.drop_index("ix_risk_topics_code", table_name="risk_topics")
    op.drop_table("risk_topics")
    op.drop_index("ix_contracts_external_id", table_name="contracts")
    op.drop_table("contracts")
