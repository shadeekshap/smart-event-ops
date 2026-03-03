from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class EventIngestRequest(BaseModel):
    source: str = Field(min_length=1, max_length=100)
    event_type: str = Field(min_length=1, max_length=100)
    payload: dict[str, Any] = Field(default_factory=dict)


class EventIngestResponse(BaseModel):
    event_id: str
    job_id: str
    status: str


class EventRead(BaseModel):
    id: str
    source: str
    event_type: str
    payload: dict[str, Any]
    status: str
    job_id: str | None
    error_message: str | None
    created_at: datetime
    processed_at: datetime | None

    model_config = {"from_attributes": True}


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    is_finished: bool
    is_failed: bool
    result: Any | None
