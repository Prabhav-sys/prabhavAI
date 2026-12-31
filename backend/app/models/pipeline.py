from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, database_enum
from app.schemas.enums import Niche, PipelineStatus, RunTrigger, TopicStatus

if TYPE_CHECKING:
    from app.models.research import Dossier, Source
    from app.models.scripts import Script


class PipelineRun(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "pipeline_runs"

    status: Mapped[PipelineStatus] = mapped_column(
        database_enum(PipelineStatus),
        default=PipelineStatus.QUEUED,
        nullable=False,
        index=True,
    )
    trigger: Mapped[RunTrigger] = mapped_column(
        database_enum(RunTrigger), default=RunTrigger.MANUAL, nullable=False
    )
    window_start: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    window_end: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)
    stats: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    topics: Mapped[list["Topic"]] = relationship(
        back_populates="run", cascade="all, delete-orphan"
    )


class Topic(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "topics"
    __table_args__ = (UniqueConstraint("run_id", "rank", name="uq_topic_run_rank"),)

    run_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("pipeline_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    niche: Mapped[Niche] = mapped_column(
        database_enum(Niche), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    primary_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    canonical_url: Mapped[str | None] = mapped_column(String(2048))
    status: Mapped[TopicStatus] = mapped_column(
        database_enum(TopicStatus), default=TopicStatus.NEW, nullable=False, index=True
    )

    trend_score: Mapped[float] = mapped_column(Float, nullable=False)
    virality_score: Mapped[int] = mapped_column(Integer, nullable=False)
    enterprise_relevance_score: Mapped[int] = mapped_column(Integer, nullable=False)
    freshness_score: Mapped[float] = mapped_column(Float, nullable=False)
    source_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    deduplication_similarity: Mapped[float | None] = mapped_column(Float)
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=dict, nullable=False
    )

    run: Mapped[PipelineRun] = relationship(back_populates="topics")
    sources: Mapped[list["Source"]] = relationship(
        back_populates="topic", cascade="all, delete-orphan"
    )
    dossier: Mapped["Dossier"] = relationship(
        back_populates="topic", cascade="all, delete-orphan", uselist=False
    )
    scripts: Mapped[list["Script"]] = relationship(
        back_populates="topic", cascade="all, delete-orphan"
    )
