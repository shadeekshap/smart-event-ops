# Smart Event Ops Platform

Starter scaffold for a full-stack cloud/devops portfolio project:

- Frontend: Next.js + TypeScript (`apps/web`)
- Backend: FastAPI (`apps/api`)
- Worker: Redis/RQ (`apps/worker`)
- Infra (local): Postgres + Redis (`infra/docker-compose.yml`)

Current implemented pipeline:

- Ingest API endpoint: `POST /v1/events/ingest`
- Queue: Redis + RQ (`event_ingest`)
- Worker processor: `apps.worker.jobs.process_ingested_event`
- Event storage/status: Postgres (`ingestedevent` table)

## 1) Install

```bash
cd "/Users/shade/Internship/smart-event-ops"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Frontend deps:

```bash
cd "/Users/shade/Internship/smart-event-ops/apps/web"
npm install
```

## 2) Start local infra

```bash
cd "/Users/shade/Internship/smart-event-ops"
docker compose -f infra/docker-compose.yml up -d
```

## 3) Run backend

```bash
cd "/Users/shade/Internship/smart-event-ops"
source .venv/bin/activate
uvicorn apps.api.main:app --reload --host 127.0.0.1 --port 8000
```

Health check: `http://127.0.0.1:8000/health`

## 4) Run worker

In a second terminal:

```bash
cd "/Users/shade/Internship/smart-event-ops"
source .venv/bin/activate
export REDIS_URL="redis://127.0.0.1:6379/0"
export DATABASE_URL="postgresql://eventops:eventops@127.0.0.1:5432/eventops"
rq worker event_ingest
```

## 5) Run frontend

```bash
cd "/Users/shade/Internship/smart-event-ops/apps/web"
npm run dev -- --host 127.0.0.1 --port 5173
```

Open: `http://127.0.0.1:5173`

## 6) Test ingestion pipeline

Create an event:

```bash
curl -X POST "http://127.0.0.1:8000/v1/events/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "webhook:stripe",
    "event_type": "invoice.paid",
    "payload": {
      "customer_id": "cus_123",
      "amount": 4200
    }
  }'
```

Check events:

```bash
curl "http://127.0.0.1:8000/v1/events"
```

Check one event by id:

```bash
curl "http://127.0.0.1:8000/v1/events/<event_id>"
```

Check job status:

```bash
curl "http://127.0.0.1:8000/v1/jobs/<job_id>"
```

## Next build steps

1. Add auth (`admin`, `attendee`, `volunteer`) with JWT.
2. Add core domain models (`users`, `events`, `rsvps`, `volunteer_slots`).
3. Add RSVP and volunteer APIs + role checks.
4. Expand worker jobs (email/SMS reminders, retries, DLQ).
5. Add tests, CI (GitHub Actions), Docker image builds, and deploy.
