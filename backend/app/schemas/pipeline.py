from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import AppModel, Score, TimestampRead
from app.schemas.enums import (
    Niche,
    PipelineStatus,
    RunTrigger,
    SourceType,
    TopicStatus,
)


class SourceRead(TimestampRead):
    id: UUID
    topic_id: UUID
    url: str
    title: str
    publisher: str | None
    source_type: SourceType
    published_at: datetime | None
    fetched_at: datetime
    excerpt: str | None
    community_score: int | None
    metadata_: dict = Field(serialization_alias="metadata")


class TopicRead(TimestampRead):
    id: UUID
    run_id: UUID
    rank: int
    niche: Niche
    title: str
    summary: str
    primary_url: str
    canonical_url: str | None
    status: TopicStatus
    trend_score: Score
    virality_score: int = Field(ge=1, le=10)
    enterprise_relevance_score: int = Field(ge=1, le=10)
    freshness_score: Score
    source_count: int = Field(ge=0)
    deduplication_similarity: float | None
    metadata_: dict = Field(serialization_alias="metadata")
    sources: list[SourceRead] = Field(default_factory=list)


class PipelineRunRead(TimestampRead):
    id: UUID
    status: PipelineStatus
    trigger: RunTrigger
    window_start: datetime
    window_end: datetime
    started_at: datetime | None
    completed_at: datetime | None
    error_message: str | None
    stats: dict
    topics: list[TopicRead] = Field(default_factory=list)


class TopicUpdate(AppModel):
    status: TopicStatus
