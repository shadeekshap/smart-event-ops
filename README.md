# Smart Event Ops Platform

Starter scaffold for a full-stack cloud/devops portfolio project:

- Frontend: Next.js + TypeScript (`apps/web`)
- Backend: FastAPI (`apps/api`)
- Worker: Redis/RQ (`apps/worker`)
- Infra (local): Postgres + Redis (`infra/docker-compose.yml`)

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

## 4) Run frontend

```bash
cd "/Users/shade/Internship/smart-event-ops/apps/web"
npm run dev -- --host 127.0.0.1 --port 5173
```

Open: `http://127.0.0.1:5173`

## Next build steps

1. Add auth (`admin`, `attendee`, `volunteer`) with JWT.
2. Add core models (`users`, `events`, `rsvps`, `volunteer_slots`).
3. Add RSVP and volunteer APIs.
4. Add report export pipeline and queue-backed reminders.
5. Add tests, CI (GitHub Actions), Docker, and deploy.
