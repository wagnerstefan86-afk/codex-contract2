from pydantic import BaseModel


class EvidenceOut(BaseModel):
    quote: str
    start_char: int
    end_char: int

    model_config = {"from_attributes": True}


class FindingOut(BaseModel):
    id: int
    title: str
    category: str
    severity: str
    rationale: str
    negotiation_relevance: str
    recommendation: str
    scope_text: str
    trigger_spans: list
    heading_path: str
    page_range: str
    confidence: float
    topic: str = ""
    evidence_references: list[EvidenceOut]

    model_config = {"from_attributes": True}


class ParagraphOut(BaseModel):
    id: int
    ordinal: int
    heading: str | None
    text: str
    findings: list[FindingOut]

    model_config = {"from_attributes": True}


class DocumentOut(BaseModel):
    id: int
    external_id: str
    name: str
    source_type: str
    paragraphs: list[ParagraphOut]

    model_config = {"from_attributes": True}


class ContractOut(BaseModel):
    id: int
    external_id: str
    title: str

    model_config = {"from_attributes": True}


class UploadResponse(BaseModel):
    document_id: int
    paragraphs_created: int
