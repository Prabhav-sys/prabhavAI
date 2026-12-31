from datetime import datetime
from typing import Annotated, Any, TypeAlias

from pydantic import BaseModel, ConfigDict, Field

Score: TypeAlias = Annotated[float, Field(ge=0, le=10)]


class AppModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampRead(AppModel):
    created_at: datetime
    updated_at: datetime


class TimelineEvent(AppModel):
    label: str
    occurred_at: datetime
    description: str
    citation_ids: list[str] = Field(default_factory=list)


class KeyNumber(AppModel):
    label: str
    value: str
    as_of: datetime | None = None
    citation_ids: list[str] = Field(default_factory=list)


class AffectedEntity(AppModel):
    name: str
    entity_type: str
    impact: str
    citation_ids: list[str] = Field(default_factory=list)


class ErrorResponse(AppModel):
    detail: str
    context: dict[str, Any] = Field(default_factory=dict)
