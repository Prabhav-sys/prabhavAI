from datetime import datetime
from uuid import UUID

from pydantic import EmailStr, Field

from app.schemas.common import AppModel, TimestampRead
from app.schemas.enums import ContentLanguage, DeliveryStatus, Niche


class PipelineRunCreate(AppModel):
    window_hours: int = Field(default=48, ge=1, le=168)
    top_n_topics: int = Field(default=5, ge=1, le=10)
    niches: list[Niche] | None = Field(default=None, min_length=1)
    language: ContentLanguage | None = None


class EmailDeliveryRead(TimestampRead):
    id: UUID
    run_id: UUID
    recipient_email: EmailStr
    subject: str
    status: DeliveryStatus
    provider_message_id: str | None
    error_message: str | None
    sent_at: datetime | None


class EmailSendRequest(AppModel):
    recipients: list[EmailStr] = Field(min_length=1)
    include_script: bool = True
