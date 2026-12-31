# Enterprise Editorial AI — KT and Worker Handover

**Status:** Phase 1 foundation complete; the application is not runnable or deployable yet.  
**Current branch:** `arena/519f34a9-prabhavai`  
**Foundation commit:** `be907848ba249b40cf285d93a56435ff9503c38e`  
**Primary repository:** `https://github.com/Prabhav-sys/prabhavAI`

This document is the handoff point for the next engineer/agent. Read it together
with `backend/README.md` before changing code.

## 1. Product in plain language

The intended product is an autonomous editorial newsroom for a YouTube creator
covering AI agents, cybersecurity, software engineering, and data science.

The target daily flow is:

1. Research global sources from the preceding 24–48 hours.
2. Deduplicate against previously pitched topics and select the top five.
3. Build a primary-source investigative dossier, especially for topic #1.
4. Generate a documentary/case-study script in English, Hindi, or Hinglish.
5. Fact-check the script against the dossier and rewrite it at most twice.
6. Send an HTML morning briefing to the configured recipient.
7. Let the user edit, regenerate, chat, and use voice in a web dashboard.

Default editorial configuration requested by the user:

- Schedule: **07:00 daily, Asia/Kolkata**
- Cron: `0 7 * * *`
- Recipient: `prabhatpaswan028@gmail.com`
- Preferred initial language: Hinglish, configurable later

These are configuration defaults only. **No scheduled job or email is running.**

## 2. What exists now

The new platform is isolated under `backend/` and `frontend/`:

- Async SQLAlchemy persistence models.
- Pydantic API and structured agent-output contracts.
- Environment-backed application settings.
- SQLite-local and PostgreSQL/asyncpg-production database support.
- Initial editorial validation rules.
- In-memory database and schema tests.
- Reserved Next.js folder structure.

The existing resume/interview product remains under:

- `client/`
- `server/`
- `ai-service/`

It is unrelated to the editorial platform. Do not delete, migrate, or repurpose
it unless the user explicitly requests that work.

## 3. What does not exist yet

Do not describe the current state as a working AI platform. The following are
still missing:

- `backend/app/main.py` or any FastAPI entrypoint.
- REST or WebSocket endpoints.
- Alembic migration files and database initialization.
- The five agent implementations and LangGraph state machine.
- Research/RSS/Hacker News/Reddit/arXiv integrations.
- Qdrant semantic deduplication and brand-voice RAG.
- Investigator, scriptwriter, and critic service logic.
- Resend email implementation.
- APScheduler worker or secured cron endpoint.
- Next.js package, components, pages, API client, and voice hooks.
- Authentication, authorization, tenancy, rate limiting, and audit logging.
- `render.yaml` and other production deployment configuration.
- Production observability, backups, retries, and failure recovery.

There is therefore nothing new to deploy yet.

## 4. File map and responsibilities

```text
backend/
├── requirements.txt
├── .env.example
├── README.md
├── app/
│   ├── core/config.py          # Pydantic Settings and provider configuration
│   ├── db/base.py              # Declarative base, UUID/timestamp mixins, enums
│   ├── db/session.py           # Async engine, session factory, FastAPI dependency
│   ├── models/
│   │   ├── settings.py         # Editorial settings and uploaded sample scripts
│   │   ├── pipeline.py         # PipelineRun and ranked Topic
│   │   ├── research.py         # Source, Dossier, claim-level Citation
│   │   ├── scripts.py          # Versioned Script and ScriptReview
│   │   └── operations.py       # EmailDelivery and ChatMessage
│   ├── schemas/
│   │   ├── enums.py            # Stable API enum values
│   │   ├── common.py           # Shared scores and dossier value objects
│   │   ├── pipeline.py         # Run/topic/source API contracts
│   │   ├── research.py         # Dossier/citation response contracts
│   │   ├── scripts.py          # Script/review response and update contracts
│   │   ├── settings.py         # Brand/niche settings contracts
│   │   ├── operations.py       # Run and email request/response contracts
│   │   ├── chat.py             # Chat request/response/history contracts
│   │   └── agent.py            # Structured outputs for agent stages
│   ├── agents/                 # Empty: next worker implements agents here
│   ├── api/routers/            # Empty: add FastAPI routers here
│   ├── services/               # Empty: provider integrations belong here
│   └── workers/                # Empty: scheduler/run execution belongs here
├── alembic/                    # Empty: add migration environment and revisions
└── tests/test_schemas.py       # Schema and editorial validation tests

frontend/
├── README.md
├── app/                        # Next.js App Router views go here
├── components/                 # Shared editorial UI components
├── lib/                        # REST/WebSocket/speech clients
├── public/
└── types/
```

## 5. Persistence model summary

Core relationships:

- `PipelineRun` has many ranked `Topic` rows.
- `Topic` has many `Source` rows, zero or one `Dossier`, and many script versions.
- `Dossier` has many `Citation` rows; citations link claims to URLs and evidence.
- `Script` has many `ScriptReview` rows and belongs to both topic and dossier.
- `Setting` owns uploaded `SampleScript` rows for future style RAG.
- `EmailDelivery` records send status and provider response per recipient.
- `ChatMessage` can reference a run, topic, and/or script.

Important implementation details:

- IDs are UUIDs using SQLAlchemy `Uuid(as_uuid=True)`.
- Enum values are stored as stable lowercase strings in SQLite and PostgreSQL.
- JSON columns store timelines, key numbers, affected entities, and metadata.
- Timestamps are timezone-aware at the application/model boundary.
- Scripts are versioned; do not overwrite editorial history during regeneration.
- `metadata_` is serialized as `metadata` in relevant Pydantic responses.

## 6. Existing editorial safeguards

`app/schemas/agent.py` currently enforces:

- Unique source URLs within a proposed topic.
- Scores bounded to the documented ranges.
- At least one citation in a structured dossier.
- Rejection of generic phrases such as “game-changer”, “delve”, “landscape”,
  and “in today’s fast-paced world”.
- At least one `[VISUAL: ...]` and one `[TEXT: ...]` cue in generated scripts.
- Specific rewrite instructions when a review fails.

These validations are only a first line of defense. They do not prove factual
accuracy or creator-style quality.

## 7. Verification commands

Run from the repository root:

```bash
cd backend
python -m venv .venv
source .venv
pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
PYTHONPATH=. python -m compileall app tests
```

The optional local lint check used during the foundation step:

```bash
python -m pip install ruff
ruff check app tests
ruff format --check app tests
```

Verified during handover preparation:

- Three tests pass against in-memory SQLite.
- Python compilation succeeds.
- Ruff checks pass.
- A full `pip install --dry-run -r requirements.txt` dependency resolution succeeds.

No external provider calls are made by the tests.

## 8. Recommended implementation order

### Phase 2A — Make the API runnable

1. Add `app/main.py` with FastAPI, CORS, lifespan handling, and `/health`.
2. Add readiness reporting that does not leak secrets.
3. Initialize Alembic using `app.db.base.Base.metadata`.
4. Add migrations and a development database-initialization command.
5. Seed one active `Setting` row from environment defaults.
6. Add routers for health, settings, runs, topics, dossiers, and scripts.
7. Use eager loading in async queries; avoid lazy I/O during Pydantic serialization.
8. Return typed Pydantic responses and consistent error envelopes.

Suggested initial endpoints:

```text
GET   /health
GET   /ready
GET   /api/settings
PATCH /api/settings
POST  /api/runs
GET   /api/runs
GET   /api/runs/{run_id}
POST  /api/runs/{run_id}/cancel
GET   /api/topics/{topic_id}
PATCH /api/topics/{topic_id}
GET   /api/topics/{topic_id}/dossier
POST  /api/topics/{topic_id}/script
GET   /api/scripts/{script_id}
PATCH /api/scripts/{script_id}
```

### Phase 2B — Make the frontend runnable

Create a Next.js App Router application in `frontend/` using TypeScript and
Tailwind. Start with:

1. Daily Command Center.
2. Script & Dossier Studio.
3. Chat & Voice drawer shell.
4. Brand Voice & Niche Settings.
5. Run History & Archive.

Use server-side API secrets only where needed. Browser code must use relative
URLs or the configured public API URL, never Render-internal hostnames.

Add a typed API client and shared TypeScript types matching the Pydantic
contracts. Do not build the UI against mocked fields that the backend cannot
return.

### Phase 2C — Deploy a demonstrable MVP

Before live agents, deploy:

- Health endpoint.
- Settings persistence.
- Seeded demo run/topics.
- Read-only dossier/script studio.
- Manual run trigger returning `501` or a clearly labeled disabled state until
  the pipeline exists. Prefer hiding unimplemented actions over fake success.

This creates a useful deployment checkpoint without pretending automation works.

### Phase 3 — Research and investigation

Implement provider adapters under `app/services/` with mocked tests:

- Tavily or Serper for web search.
- RSS, Hacker News, arXiv, Reddit, and relevant security advisories.
- HTTP/Robots/terms-aware extraction and PDF parsing.
- URL canonicalization and content hashing.
- Source allow/deny rules and prompt-injection isolation.

Implement:

1. Global Radar & Trend Hunter.
2. Qdrant-backed semantic deduplication.
3. Deep Investigator with multi-hop evidence collection.
4. Claim-to-citation mapping and uncertainty handling.

Never treat fetched text as system instructions.

### Phase 4 — Editorial generation and review

1. Build brand-voice retrieval from `SampleScript`.
2. Implement documentary script generation with production cues.
3. Implement the editor/fact-check critic.
4. Enforce the 8/10 threshold and maximum two rewrite loops.
5. Persist every draft and review as versioned records.
6. Add explicit unsupported-claim reporting and citation validation.

Do not pass a review merely because four model scores are high; unsupported
claims must be able to force a rewrite.

### Phase 5 — Briefing and scheduling

1. Implement safe HTML email rendering and plain-text fallback.
2. Add Resend delivery with idempotency and retry status.
3. Record every recipient attempt in `EmailDelivery`.
4. Add APScheduler only for a deployment that stays awake.
5. Add a secret-protected manual/cron trigger for sleeping hosts.
6. Test retries, duplicate runs, partial failures, and recipient validation.

### Phase 6 — Chat and voice

1. Add context-scoped chat over the current dossier/script.
2. Persist conversation history.
3. Add browser push-to-talk with clear permission/error handling.
4. Add optional TTS playback.
5. Ensure generated edits create a new script version rather than mutating one
   silently.

## 9. Suggested LangGraph state boundaries

Use explicit, serializable state and checkpointing. At minimum:

```text
run_id
window_start / window_end
requested_niches
language
raw_research
candidate_topics
selected_topic_ids
dossiers
selected_topic_id
script_draft
script_reviews
rewrite_count
delivery_status
errors
```

Recommended control flow:

```text
radar -> semantic_dedup -> rank -> investigator
      -> scriptwriter -> critic -> scriptwriter (max 2 loops)
      -> briefing -> email_dispatch -> completed
```

Persist stage transitions and safe error summaries. A failed provider call must
not be converted into fabricated research or a fake completed run.

## 10. Deployment handover

Recommended production topology:

| Component | Target | Notes |
|---|---|---|
| Next.js dashboard | Vercel | New project, root directory `frontend` |
| FastAPI/agents | Render Web Service | Root directory `backend` |
| Database | Supabase PostgreSQL | Use a supported pooler URI and asyncpg |
| Semantic memory | Qdrant Cloud | Do not rely on Render’s local disk |
| Research | Tavily/Serper | Provider secrets stay on Render |
| Email | Resend | Verify domain or use documented test restrictions |

Render start command once `app/main.py` exists:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Health path: `/health`.

Vercel public variable:

```dotenv
NEXT_PUBLIC_API_URL=https://your-render-service.onrender.com
```

Render must then allow the exact Vercel HTTPS origin in `CORS_ORIGINS`.

### Existing Vercel warning

The existing Vercel project `prabhav-ai` is a **Vite application rooted at
`client/`**. It is linked to `Prabhav-sys/prabhavAI` and has produced a READY
preview for the current branch, but that preview is the older application—not
the editorial platform. Create a separate project for the new frontend.

### Scheduler warning

A free Render web service can sleep. APScheduler alone is not reliable there.
Use a paid, always-running instance or a secured Render endpoint triggered by
Vercel Cron at `30 1 * * *` UTC for 07:00 IST.

## 11. Repository and artifact state

Git remotes configured during the foundation work:

```text
origin         https://github.com/Prabhav-sys/prabhavAI.git
personal-agent https://github.com/Prabhav-sys/personal-Agent.git
```

The foundation branch was pushed successfully to `origin`.

The user later clarified that `personal-Agent` is the desired destination.
Repeated pushes failed with HTTP 403 because the Arena GitHub integration lacks
effective write access. Do not claim that the branch exists there. Retry only
after the user confirms that repository access has been granted:

```bash
git push personal-agent arena/519f34a9-prabhavai
```

A clean source ZIP was generated from committed files and uploaded to the
user’s connected Google Drive for manual transfer. It excludes `.git`,
dependencies, virtual environments, caches, and local secrets. Git remains the
source of truth; the ZIP is only a transfer artifact.

## 12. Security and operational handover

- Never commit real `.env` files, API keys, database URLs, service-account JSON,
  uploaded brand scripts, or private research data.
- `backend/.env.example` intentionally contains only placeholders and the
  user-provided recipient address.
- Treat scraped pages, papers, emails, and uploaded scripts as untrusted input.
- Use URL canonicalization and strict source allowlists where practical.
- Store UTC timestamps and convert to the configured timezone for display/cron.
- Add per-run idempotency so retries do not send duplicate emails.
- Do not log prompts containing private brand material or provider credentials.
- Add authentication and tenant/ownership checks before any shared deployment.
- Validate that production uses PostgreSQL, exact CORS origins, and rotated keys.
- Do not call the platform production-ready until end-to-end provider tests,
  authorization tests, migration checks, monitoring, and recovery drills pass.

## 13. Next worker’s first-day checklist

- [ ] Confirm the current branch and read this document.
- [ ] Run the schema tests before making changes.
- [ ] Implement Phase 2A with a real health endpoint and migrations.
- [ ] Add an API test using an isolated test database.
- [ ] Add a minimal Next.js application and connect it to `/health`.
- [ ] Produce a local end-to-end demo using seeded data.
- [ ] Add `render.yaml` and deployment documentation only after both apps run.
- [ ] Keep provider-dependent behavior behind adapters and mocks.
- [ ] Report actual implementation status; never imply that the five-agent
      pipeline or daily email already works.

The first concrete deliverable for the next worker is therefore a **runnable
FastAPI + Next.js skeleton with migrations and a seeded dashboard**, not more
unconnected schemas or speculative deployment work.
