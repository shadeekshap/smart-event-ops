from __future__ import annotations

from datetime import datetime, timezone

from sqlmodel import Session, select

from apps.api.db import engine
from apps.api.models import IngestedEvent


def process_ingested_event(event_id: str) -> str:
    with Session(engine) as session:
        event = session.exec(
            select(IngestedEvent).where(IngestedEvent.id == event_id)
        ).first()
        if event is None:
            return f"missing:{event_id}"

        try:
            event.payload = {
                **event.payload,
                "processed_metadata": {
                    "processed_at": datetime.now(timezone.utc).isoformat(),
                    "pipeline": "rq-worker-v1",
                },
            }
            event.status = "processed"
            event.processed_at = datetime.now(timezone.utc)
            event.error_message = None
            session.add(event)
            session.commit()
            return f"processed:{event_id}"
        except Exception as exc:  # pragma: no cover
            event.status = "failed"
            event.error_message = str(exc)[:500]
            event.processed_at = datetime.now(timezone.utc)
            session.add(event)
            session.commit()
            raise
