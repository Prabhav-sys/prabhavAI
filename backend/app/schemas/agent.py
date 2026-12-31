from pydantic import Field, field_validator, model_validator

from app.schemas.common import (
    AffectedEntity,
    AppModel,
    KeyNumber,
    Score,
    TimelineEvent,
)
from app.schemas.enums import Niche, SourceType

BANNED_SCRIPT_PHRASES = (
    "delve",
    "testament",
    "game-changer",
    "game changer",
    "crucial role",
    "landscape",
    "in conclusion",
    "in today's fast-paced world",
    "hello guys, welcome back",
)


class SourceCandidate(AppModel):
    title: str = Field(min_length=1)
    url: str = Field(min_length=1, max_length=2048)
    publisher: str | None = None
    source_type: SourceType = SourceType.OTHER
    published_at: str | None = None
    excerpt: str | None = Field(default=None, max_length=4000)
    community_score: int | None = Field(default=None, ge=0)


class TopicCandidate(AppModel):
    title: str = Field(min_length=10, max_length=500)
    summary: str = Field(min_length=30, max_length=2000)
    niche: Niche
    primary_url: str = Field(min_length=1, max_length=2048)
    virality_score: int = Field(ge=1, le=10)
    enterprise_relevance_score: int = Field(ge=1, le=10)
    freshness_score: Score
    trend_score: Score
    sources: list[SourceCandidate] = Field(min_length=1)
    deduplication_similarity: float | None = Field(default=None, ge=0, le=1)

    @field_validator("sources")
    @classmethod
    def unique_source_urls(
        cls, sources: list[SourceCandidate]
    ) -> list[SourceCandidate]:
        urls = [source.url.rstrip("/").lower() for source in sources]
        if len(urls) != len(set(urls)):
            raise ValueError("A topic cannot contain duplicate source URLs")
        return sources


class TopicCandidates(AppModel):
    topics: list[TopicCandidate] = Field(min_length=1, max_length=10)


class CitationCreate(AppModel):
    claim: str = Field(min_length=10)
    url: str = Field(min_length=1, max_length=2048)
    quote: str | None = Field(default=None, max_length=4000)
    locator: str | None = Field(default=None, max_length=500)
    verified: bool = False


class DossierCreate(AppModel):
    what_happened: str = Field(min_length=50)
    why_now: str = Field(min_length=30)
    technical_breakdown: str = Field(min_length=50)
    future_impact: str = Field(min_length=30)
    timeline: list[TimelineEvent] = Field(default_factory=list)
    key_numbers: list[KeyNumber] = Field(default_factory=list)
    affected_entities: list[AffectedEntity] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    citations: list[CitationCreate] = Field(min_length=1)


class ScriptDraft(AppModel):
    title: str = Field(min_length=5, max_length=300)
    hook: str = Field(min_length=40, max_length=3000)
    body: str = Field(min_length=300)
    citation_urls: list[str] = Field(default_factory=list)

    @field_validator("hook", "body")
    @classmethod
    def reject_ai_cliches(cls, text: str) -> str:
        normalized = text.casefold()
        found = [phrase for phrase in BANNED_SCRIPT_PHRASES if phrase in normalized]
        if found:
            raise ValueError(f"Banned generic phrasing: {', '.join(found)}")
        return text

    @model_validator(mode="after")
    def require_production_cues(self) -> "ScriptDraft":
        if "[visual:" not in self.body.casefold():
            raise ValueError("Script body must contain at least one [VISUAL: ...] cue")
        if "[text:" not in self.body.casefold():
            raise ValueError("Script body must contain at least one [TEXT: ...] cue")
        return self


class ScriptReviewResult(AppModel):
    hook_strength: Score
    clarity: Score
    human_feel: Score
    citation_accuracy: Score
    overall_score: Score
    passed: bool
    notes: list[str] = Field(default_factory=list)
    unsupported_claims: list[str] = Field(default_factory=list)
    rewrite_instructions: str | None = None

    @model_validator(mode="after")
    def require_rewrite_feedback_when_failed(self) -> "ScriptReviewResult":
        if not self.passed and not self.rewrite_instructions:
            raise ValueError("A failed review must include rewrite instructions")
        return self
