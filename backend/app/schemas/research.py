from uuid import UUID

from pydantic import Field

from app.schemas.common import AffectedEntity, KeyNumber, TimelineEvent, TimestampRead
from app.schemas.enums import DossierStatus


class CitationRead(TimestampRead):
    id: UUID
    dossier_id: UUID
    source_id: UUID | None
    claim: str = Field(min_length=1)
    url: str
    quote: str | None
    locator: str | None
    verified: bool


class DossierRead(TimestampRead):
    id: UUID
    topic_id: UUID
    status: DossierStatus
    what_happened: str
    why_now: str
    technical_breakdown: str
    future_impact: str
    timeline: list[TimelineEvent]
    key_numbers: list[KeyNumber]
    affected_entities: list[AffectedEntity]
    open_questions: list[str]
    citations: list[CitationRead] = Field(default_factory=list)
