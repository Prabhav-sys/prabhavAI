from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import JSON, Float, ForeignKey, Integer, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, database_enum
from app.schemas.enums import ContentLanguage, ScriptStatus

if TYPE_CHECKING:
    from app.models.pipeline import Topic
    from app.models.research import Dossier


class Script(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "scripts"
    __table_args__ = (
        UniqueConstraint("topic_id", "version", name="uq_script_topic_version"),
    )

    topic_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    dossier_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dossiers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    language: Mapped[ContentLanguage] = mapped_column(
        database_enum(ContentLanguage), default=ContentLanguage.HINGLISH, nullable=False
    )
    title: Mapped[str] = mapped_column(nullable=False)
    hook: Mapped[str] = mapped_column(Text, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    estimated_duration_seconds: Mapped[float] = mapped_column(
        Float, default=0, nullable=False
    )
    status: Mapped[ScriptStatus] = mapped_column(
        database_enum(ScriptStatus),
        default=ScriptStatus.DRAFT,
        nullable=False,
        index=True,
    )
    model_name: Mapped[str | None] = mapped_column()
    prompt_version: Mapped[str | None] = mapped_column()

    topic: Mapped["Topic"] = relationship(back_populates="scripts")
    dossier: Mapped["Dossier"] = relationship(back_populates="scripts")
    reviews: Mapped[list["ScriptReview"]] = relationship(
        back_populates="script", cascade="all, delete-orphan"
    )


class ScriptReview(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "script_reviews"

    script_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("scripts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    loop_number: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    hook_strength: Mapped[float] = mapped_column(nullable=False)
    clarity: Mapped[float] = mapped_column(nullable=False)
    human_feel: Mapped[float] = mapped_column(nullable=False)
    citation_accuracy: Mapped[float] = mapped_column(nullable=False)
    overall_score: Mapped[float] = mapped_column(nullable=False)
    passed: Mapped[bool] = mapped_column(nullable=False)
    notes: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    rewrite_instructions: Mapped[str | None] = mapped_column(Text)

    script: Mapped[Script] = relationship(back_populates="reviews")
