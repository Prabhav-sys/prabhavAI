# Enterprise Editorial AI — Backend

Phase 1 foundation for the autonomous YouTube editorial platform. The existing
resume/interview application remains under `server/`, `client/`, and
`ai-service/`; this FastAPI service is independent and lives here.

## Implemented in this step

- Modular `backend/` and `frontend/` monorepo layout.
- Async SQLAlchemy schema for settings, sample scripts, pipeline runs, topics,
  sources, dossiers, citations, scripts, editorial reviews, email deliveries,
  and chat messages.
- Pydantic API contracts and structured outputs for all five agents.
- Script validation for generic AI clichés and required `[VISUAL: ...]` /
  `[TEXT: ...]` production cues.
- SQLite-local / PostgreSQL-production configuration and provider-agnostic
  environment settings.
- Default daily briefing schedule: **07:00 Asia/Kolkata**, with the requested
  recipient in `backend/.env.example`.

No research agent, API route, dashboard, scheduler, or email is enabled yet;
those are the next implementation steps. This is not yet a production-ready
system.

## Layout

```text
backend/
├── app/
│   ├── agents/             # Five specialized agents and orchestration
│   ├── api/routers/        # REST and WebSocket endpoints
│   ├── core/               # Environment-backed settings
│   ├── db/                 # Async engine and declarative base
│   ├── models/             # SQLAlchemy persistence models
│   ├── schemas/            # Pydantic API and agent contracts
│   ├── services/           # Research, email, RAG, speech integrations
│   └── workers/            # APScheduler jobs and run queue
├── alembic/                # Database migrations
├── tests/
├── .env.example
└── requirements.txt
frontend/
├── app/                    # Next.js App Router views
├── components/             # Editorial studio UI components
├── lib/                    # API, WebSocket, and speech clients
├── public/
└── types/
```

## Local setup

Python 3.11 or 3.12 is recommended.

```bash
cd backend
python -m venv .venv
source .venv                 # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env         # Windows: copy .env.example .env
```

Edit `.env` before enabling providers. Never commit the real `.env`, API keys,
brand scripts, or research data. The default local SQLite database is created
under `backend/data/` by the migration/initialization step in the next phase.

For PostgreSQL, install the included `asyncpg` driver and use:

```dotenv
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@localhost:5432/editorial
```

The database schema is currently represented by SQLAlchemy models; Alembic
migration files will be added with the first runnable API milestone.

## Validation

```bash
cd backend
PYTHONPATH=. python -m unittest discover -s tests -v
PYTHONPATH=. python -m compileall app tests
```

The tests use an in-memory SQLite database and do not call external providers.

## Security and rollout notes

- Set `APP_ENV=production`, a PostgreSQL URL, exact HTTPS CORS origins, and
  rotated provider keys before any shared deployment.
- Keep the scheduler disabled during local development. It will use
  `CRON_SCHEDULE` and `TIMEZONE` once wired.
- Research content and uploaded scripts are untrusted input; agent prompts must
  isolate them from system instructions.
- Citation presence alone is not verification. The investigator and critic
  stages must preserve claim-to-source evidence and mark uncertainty.
- Add authentication, per-tenant authorization, rate limits, audit logging,
  migration checks, provider failure tests, and email retry monitoring before
  calling the platform production-ready.
