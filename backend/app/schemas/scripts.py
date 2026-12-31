from uuid import UUID

from pydantic import Field

from app.schemas.common import AppModel, Score, TimestampRead
from app.schemas.enums import ContentLanguage, ScriptStatus


class ScriptReviewRead(TimestampRead):
    id: UUID
    script_id: UUID
    loop_number: int = Field(ge=0)
    hook_strength: Score
    clarity: Score
    human_feel: Score
    citation_accuracy: Score
    overall_score: Score
    passed: bool
    notes: list[str]
    rewrite_instructions: str | None


class ScriptRead(TimestampRead):
    id: UUID
    topic_id: UUID
    dossier_id: UUID
    version: int = Field(ge=1)
    language: ContentLanguage
    title: str
    hook: str
    body: str
    word_count: int = Field(ge=0)
    estimated_duration_seconds: float = Field(ge=0)
    status: ScriptStatus
    model_name: str | None
    prompt_version: str | None
    reviews: list[ScriptReviewRead] = Field(default_factory=list)


class ScriptUpdate(AppModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    hook: str | None = Field(default=None, min_length=1)
    body: str | None = Field(default=None, min_length=1)
    status: ScriptStatus | None = None
