from uuid import UUID

from pydantic import Field

from app.schemas.common import AppModel, TimestampRead
from app.schemas.enums import ChatRole


class ChatRequest(AppModel):
    message: str = Field(min_length=1, max_length=8000)
    topic_id: UUID | None = None
    script_id: UUID | None = None
    include_tts: bool = False


class ChatResponse(AppModel):
    message: str
    audio_url: str | None = None
    citation_ids: list[UUID] = Field(default_factory=list)


class ChatMessageRead(TimestampRead):
    id: UUID
    run_id: UUID | None
    topic_id: UUID | None
    script_id: UUID | None
    role: ChatRole
    content: str
    audio_url: str | None
