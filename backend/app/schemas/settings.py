from typing import Any
from uuid import UUID

from pydantic import EmailStr, Field

from app.schemas.common import AppModel, TimestampRead
from app.schemas.enums import ContentLanguage, Niche


class SampleScriptRead(TimestampRead):
    id: UUID
    setting_id: UUID
    title: str
    content: str
    language: ContentLanguage
    source_filename: str | None


class SettingRead(TimestampRead):
    id: UUID
    language: ContentLanguage
    niches: list[Niche]
    blocked_keywords: list[str]
    email_recipients: list[EmailStr]
    brand_voice: dict[str, Any]
    is_active: bool


class SettingUpdate(AppModel):
    language: ContentLanguage | None = None
    niches: list[Niche] | None = Field(default=None, min_length=1)
    blocked_keywords: list[str] | None = None
    email_recipients: list[EmailStr] | None = Field(default=None, min_length=1)
    brand_voice: dict[str, Any] | None = None
    is_active: bool | None = None


class SampleScriptCreate(AppModel):
    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=20)
    language: ContentLanguage = ContentLanguage.HINGLISH
    source_filename: str | None = Field(default=None, max_length=500)
