from typing import Any
from uuid import UUID

from sqlalchemy import JSON, Boolean, ForeignKey, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, database_enum
from app.schemas.enums import ContentLanguage


class Setting(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "settings"

    language: Mapped[ContentLanguage] = mapped_column(
        database_enum(ContentLanguage), default=ContentLanguage.HINGLISH, nullable=False
    )
    niches: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    blocked_keywords: Mapped[list[str]] = mapped_column(
        JSON, default=list, nullable=False
    )
    email_recipients: Mapped[list[str]] = mapped_column(
        JSON, default=list, nullable=False
    )
    brand_voice: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=dict, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    sample_scripts: Mapped[list["SampleScript"]] = relationship(
        back_populates="setting", cascade="all, delete-orphan"
    )


class SampleScript(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "sample_scripts"

    setting_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("settings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[ContentLanguage] = mapped_column(
        database_enum(ContentLanguage), default=ContentLanguage.HINGLISH, nullable=False
    )
    source_filename: Mapped[str | None] = mapped_column(nullable=True)

    setting: Mapped[Setting] = relationship(back_populates="sample_scripts")
