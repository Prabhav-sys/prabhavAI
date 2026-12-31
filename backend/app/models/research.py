from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, database_enum
from app.models.pipeline import Topic
from app.schemas.enums import DossierStatus, SourceType

if TYPE_CHECKING:
    from app.models.scripts import Script


class Source(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "sources"
    __table_args__ = (UniqueConstraint("topic_id", "url", name="uq_source_topic_url"),)

    topic_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    title: Mapped[str] = mapped_column(String(1000), nullable=False)
    publisher: Mapped[str | None] = mapped_column(String(300))
    source_type: Mapped[SourceType] = mapped_column(
        database_enum(SourceType), default=SourceType.OTHER, nullable=False
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    excerpt: Mapped[str | None] = mapped_column(Text)
    community_score: Mapped[int | None] = mapped_column(Integer)
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=dict, nullable=False
    )

    topic: Mapped[Topic] = relationship(back_populates="sources")


class Dossier(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "dossiers"

    topic_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    status: Mapped[DossierStatus] = mapped_column(
        database_enum(DossierStatus), default=DossierStatus.RESEARCHING, nullable=False
    )
    what_happened: Mapped[str] = mapped_column(Text, nullable=False)
    why_now: Mapped[str] = mapped_column(Text, nullable=False)
    technical_breakdown: Mapped[str] = mapped_column(Text, nullable=False)
    future_impact: Mapped[str] = mapped_column(Text, nullable=False)
    timeline: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, default=list, nullable=False
    )
    key_numbers: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, default=list, nullable=False
    )
    affected_entities: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, default=list, nullable=False
    )
    open_questions: Mapped[list[str]] = mapped_column(
        JSON, default=list, nullable=False
    )

    topic: Mapped[Topic] = relationship(back_populates="dossier")
    citations: Mapped[list["Citation"]] = relationship(
        back_populates="dossier", cascade="all, delete-orphan"
    )
    scripts: Mapped[list["Script"]] = relationship(
        back_populates="dossier", cascade="all, delete-orphan"
    )


class Citation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "citations"

    dossier_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dossiers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("sources.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    claim: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    quote: Mapped[str | None] = mapped_column(Text)
    locator: Mapped[str | None] = mapped_column(String(500))
    verified: Mapped[bool] = mapped_column(default=False, nullable=False)

    dossier: Mapped[Dossier] = relationship(back_populates="citations")
    source: Mapped[Source | None] = relationship()
