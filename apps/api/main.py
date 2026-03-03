from __future__ import annotations

import os

from fastapi import Depends, FastAPI, HTTPException
from redis import Redis
from rq import Queue
from rq.job import Job
from sqlmodel import Session, desc, select

from apps.api.db import create_db_and_tables, get_session
from apps.api.models import IngestedEvent
from apps.api.schemas import (
    EventIngestRequest,
    EventIngestResponse,
    EventRead,
    JobStatusResponse,
)

app = FastAPI(title="Smart Event Ops API", version="0.1.0")


def get_queue() -> Queue:
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    conn = Redis.from_url(redis_url)
    return Queue("event_ingest", connection=conn)


@app.on_event("startup")
def on_startup() -> None:
    create_db_and_tables()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Smart Event Ops API is running"}


@app.post("/v1/events/ingest", response_model=EventIngestResponse)
def ingest_event(
    payload: EventIngestRequest, session: Session = Depends(get_session)
) -> EventIngestResponse:
    event = IngestedEvent(
        source=payload.source,
        event_type=payload.event_type,
        payload=payload.payload,
        status="queued",
    )
    session.add(event)
    session.commit()
    session.refresh(event)

    job = get_queue().enqueue("apps.worker.jobs.process_ingested_event", event.id)
    event.job_id = job.id
    session.add(event)
    session.commit()

    return EventIngestResponse(event_id=event.id, job_id=job.id, status=event.status)


@app.get("/v1/events", response_model=list[EventRead])
def list_events(
    limit: int = 20, session: Session = Depends(get_session)
) -> list[EventRead]:
    safe_limit = max(1, min(limit, 100))
    events = session.exec(
        select(IngestedEvent).order_by(desc(IngestedEvent.created_at)).limit(safe_limit)
    ).all()
    return [EventRead.model_validate(event) for event in events]


@app.get("/v1/events/{event_id}", response_model=EventRead)
def get_event(event_id: str, session: Session = Depends(get_session)) -> EventRead:
    event = session.get(IngestedEvent, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return EventRead.model_validate(event)


@app.get("/v1/jobs/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: str) -> JobStatusResponse:
    queue = get_queue()
    try:
        job = Job.fetch(job_id, connection=queue.connection)
    except Exception as exc:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}") from exc

    return JobStatusResponse(
        job_id=job.id,
        status=job.get_status(),
        is_finished=job.is_finished,
        is_failed=job.is_failed,
        result=job.result,
    )
