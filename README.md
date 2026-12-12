# Social Media Studio

FlyRank Internship — Backend AI Engineering Capstone

## Overview

Social Media Studio converts a single blog post into
platform-specific social media content with human
approval, durable scheduling and idempotent publishing.

The project aims to provide a reliable backend system
for content generation, validation, campaign management
and multi-platform social media publishing.

## Implemented Features

- Blog URL ingestion
- Markdown content ingestion
- SQLAlchemy database models
- SQLite persistent storage
- Alembic database migrations
- Campaign creation and management
- Platform-specific caption generation
- Character limit validation
- Hashtag limit validation
- Tone validation
- Draft variant editing
- Duplicate variant prevention
- REST API endpoints
- Automated test suite
- Database seed script

## Planned Features

- Human review and approval workflow
- Real Mastodon publishing
- Mock X publishing adapter
- Mock LinkedIn publishing adapter
- Durable background scheduling
- Idempotent publishing
- Automatic retry handling
- Publish history and attempt tracking
- React and Tailwind CSS dashboard
- Restart-safe publishing workflow

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python and FastAPI |
| Frontend (planned) | React and Tailwind CSS |
| Database | SQLite |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Content generation | Deterministic templates |
| Scheduling (planned) | APScheduler |
| Real publishing (planned) | Mastodon API |
| HTTP client | HTTPX |
| HTML extraction | BeautifulSoup |
| Testing | Pytest |
| Version control | Git and GitHub |

## Current Development Status

- [x] Phase 1 — Project initialization and system design
- [x] Phase 2 — Database, ingestion and content generation
- [x] Phase 3 — Human review and approval workflow
- [ ] Phase 4 — Social media publishing adapters
- [ ] Phase 5 — Durable scheduling and retry handling
- [ ] Phase 6 — Frontend dashboard and integration
- [ ] Phase 7 — Final testing, evidence and submission

Phase 3 automated verification completed. Phase 4 is next.

## Architecture

See [DESIGN.md](DESIGN.md) for the system architecture
and design decisions.

### System Workflow

```text
Blog URL / Markdown
        |
        v
Content Ingestion
        |
        v
Persistent Database
        |
        v
Campaign Creation
        |
        v
Platform-Specific Generation
        |
        v
Constraint Validation
        |
        v
Draft Variants
        |
        v
Human Review and Approval
        |
        v
Durable Scheduler
        |
        v
Publishing Adapters
        |
        v
Publish History
```

Human review, scheduling and publishing are planned
for subsequent development phases.

## Platform Constraints

| Platform | Character Limit | Hashtag Limit | Tone |
|---|---:|---:|---|
| Mastodon | 500 | 5 | Conversational |
| Mock X | 280 | 2 | Concise |
| Mock LinkedIn | 1500 | 3 | Professional |

These are the application's configured validation rules.

## Local Setup

### 1. Create a Virtual Environment

```bash
python3 -m venv .venv
```

### 2. Activate the Virtual Environment

For macOS and Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Never commit the actual `.env` file or API credentials
to the repository.

### 5. Initialize the Database

```bash
alembic upgrade head
```

### 6. Seed Sample Data

```bash
PYTHONPATH=backend python backend/seed.py
```

### 7. Start the Backend

```bash
python -m uvicorn app.main:app --app-dir backend --reload
```

## API Documentation

- Application: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health Check: http://127.0.0.1:8000/api/health

## Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Check backend health |
| POST | /api/posts | Ingest blog content |
| GET | /api/posts | List source posts |
| GET | /api/posts/{post_id} | Retrieve a source post |
| POST | /api/campaigns | Create a campaign |
| GET | /api/campaigns | List campaigns |
| POST | /api/campaigns/{campaign_id}/generate | Generate variants |
| GET | /api/campaigns/{campaign_id}/variants | List campaign variants |
| GET | /api/variants/{variant_id} | Retrieve a variant |
| PATCH | /api/variants/{variant_id} | Edit and validate a variant |
| POST | /api/validate | Validate platform content |
| GET | /api/platforms | List platform constraints |

## Database Models

The database contains the following core models:

- Post
- Campaign
- Variant
- ScheduledJob
- PublishAttempt
- MockPost

ScheduledJob, PublishAttempt and MockPost provide
the database foundation for upcoming publishing
and scheduling functionality.

## Automated Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The test suite contains 15 test cases covering:

- Application health
- Markdown ingestion
- Missing source validation
- Multiple source rejection
- Private URL blocking
- Campaign creation validation
- Character limits
- Hashtag limits
- Professional tone validation
- Valid caption acceptance
- Platform-specific generation
- Campaign variant generation
- Duplicate variant prevention
- Invalid variant editing
- Valid variant editing

Tests use an isolated in-memory SQLite database.

## Project Structure

```text
flyrank-capstone-social-studio/
├── backend/
│   ├── app/
│   │   ├── adapters/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── workers/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── migrations/
│   ├── tests/
│   ├── requirements.txt
│   └── seed.py
├── frontend/
├── docs/
├── .env.example
├── .gitignore
├── alembic.ini
├── pytest.ini
├── DESIGN.md
├── BUILDLOG.md
├── EVIDENCE.md
├── README.md
└── LICENSE
```

## Security Considerations

- Environment variables are used for credentials.
- Sensitive configuration files are excluded from Git.
- URL ingestion includes private network checks.
- Content is validated before entering the review workflow.
- Database constraints help prevent duplicate variants.
- Additional SSRF protection is required before public
  deployment.

## Known Limitations

- Content generation currently uses deterministic templates.
- Tone validation uses rule-based heuristics.
- JavaScript-rendered websites may not be extractable.
- Some websites may block automated HTTP requests.
- Production-level SSRF protection is not complete.
- Human review and approval are not implemented yet.
- External publishing and durable scheduling are planned.
- The frontend dashboard is under development.

## Project Documentation

- [DESIGN.md](DESIGN.md) — System architecture and design
- [BUILDLOG.md](BUILDLOG.md) — Development progress and AI assistance
- [EVIDENCE.md](EVIDENCE.md) — Test results and acceptance evidence

## License

MIT
### Latest Automated Test Results

- Total tests: 39
- Passed: 39
- Failed: 0
- Success rate: 100%

Phase 3 automated verification completed.


## Phase 4 — Social Media Publishing Adapters

The publishing layer uses a common SocialPublisher
interface with interchangeable platform implementations.

### Supported Publishers

| Platform | Adapter | Publishing Mode |
|---|---|---|
| Mastodon | MastodonPublisher | Real API |
| X | MockXPublisher | SQLite simulation |
| LinkedIn | MockLinkedInPublisher | SQLite simulation |
| Mastodon | MockMastodonPublisher | SQLite simulation |

### Mastodon Configuration

Configure the following variables in the local .env file:

- PUBLISHER_ADAPTER
- MASTODON_BASE_URL
- MASTODON_ACCESS_TOKEN
- MASTODON_VISIBILITY
- PUBLISH_TIMEOUT_SECONDS

Never commit real access tokens.

### Configuration Switching

Set PUBLISHER_ADAPTER to mastodon for real publishing
or mock for simulated Mastodon publishing.

Restart the application after changing configuration.

Existing scheduled jobs retain their stored adapter.

### Publishing API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/publishers | List publisher configuration |
| GET | /api/mock-posts | List simulated posts |
| GET | /api/mock-posts/{id} | View simulated post |

### Publishing Reliability

- Common publisher interface
- Persistent mock publishing records
- Idempotency key forwarding
- Duplicate mock post prevention
- HTTP rate-limit handling
- Permanent and retryable error classification
- Uncertain publishing outcome classification
- Secure environment-based credentials

### Current Limitations

- Durable background publishing is implemented in Phase 5.
- Mastodon idempotency retention is limited.
- Smoke publishing is a local developer verification tool.
- Mock preview endpoints are intended for local use.
- Real X and LinkedIn publishing are not supported.
- Local configuration validity does not verify remote credentials.


## Phase 5 — Durable Scheduling and Publishing

The application uses a persistent SQLite job queue
and a separate asynchronous publishing worker.

### Start the API

```bash
python -m uvicorn app.main:app --app-dir backend
```

### Start the Publishing Worker

```bash
WORKER_ENABLED=true PYTHONPATH=backend \
python backend/scripts/run_worker.py
```

The worker must be enabled explicitly.

Inspect pending jobs before starting the worker,
especially when using real publishing credentials.

### Implemented Reliability Features

- Persistent scheduled jobs
- Atomic SQLite job claiming
- Processing leases
- Attempt-number fencing
- Exponential retry backoff
- HTTP rate-limit handling
- Persistent publishing attempt history
- Idempotency key preservation
- Expired lease recovery
- Bounded uncertain outcome recovery
- Pending job cancellation

### Publishing History API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/publish-attempts | List publishing attempts |
| GET | /api/jobs/{id}/attempts | View job history |
| POST | /api/jobs/{id}/cancel | Cancel a pending job |

### Worker Configuration

- WORKER_ENABLED
- WORKER_LEASE_SECONDS
- SCHEDULER_INTERVAL_SECONDS
- MAX_PUBLISH_RETRIES
- RETRY_BASE_SECONDS
- RETRY_MAX_SECONDS
- REAL_RECOVERY_WINDOW_SECONDS

### Recovery Limitations

Real Mastodon publishing depends on server-side
idempotency support and its retention window.

Jobs with unresolved publishing outcomes outside
the recovery window require manual reconciliation.

The system does not claim unconditional exactly-once
delivery across arbitrary external failures.

The crash simulation flag is intended only for
controlled development demonstrations.


## Frontend Dashboard

Social Media Studio includes a responsive frontend built with
React, TypeScript, Vite, Tailwind CSS and React Router.

### Frontend Features

- Dashboard with backend-powered statistics.
- Markdown and URL content ingestion.
- Platform-specific campaign generation.
- Caption previews and character counters.
- Backend-powered caption validation.
- Human approval, rejection and editing.
- Scheduling of approved variants.
- Publishing status monitoring.
- Publishing attempt history.
- Mock publication previews.
- Pending job cancellation.
- Publisher configuration overview.
- Responsive navigation and error handling.

### Install Frontend Dependencies

    npm --prefix frontend ci

### Start Backend

    source .venv/bin/activate
    python -m uvicorn app.main:app --app-dir backend --reload

### Start Frontend

    npm --prefix frontend run dev

Open http://127.0.0.1:5173 in your browser.

### Start Publishing Worker

    WORKER_ENABLED=true PYTHONPATH=backend python backend/scripts/run_worker.py

Review pending jobs and publisher configuration before
enabling the worker.

### Automated Testing

Frontend tests:

    npm --prefix frontend run test

Backend tests:

    python -m pytest -v

Frontend linting:

    npm --prefix frontend run lint

Production build:

    npm --prefix frontend run build

### Frontend Environment Configuration

The frontend uses VITE_API_BASE_URL to configure its API
base URL. The default development value is /api.

Vite proxies development API requests to the FastAPI backend.

Publishing credentials remain on the backend and must never
be included in frontend environment variables.

