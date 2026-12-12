# Social Media Studio

A reliable, human-in-the-loop social media publishing
platform developed for the FlyRank Backend AI Engineering
Capstone.

**Developer:** Aayush Kumar Singh

## Overview

Social Media Studio transforms blog articles and Markdown
content into platform-specific social media publications.

The application combines content ingestion, deterministic
caption generation, platform validation, human approval,
durable scheduling and reliable publishing through a
common adapter architecture.

Real publishing is supported through Mastodon, while
database-backed mock adapters provide safe testing for
X and LinkedIn.

## Key Features

- Blog URL and Markdown content ingestion
- Platform-specific caption generation
- Character, hashtag and tone validation
- Human approval, editing and rejection
- Approval-gated scheduling
- Real Mastodon publishing
- Mock X and LinkedIn publishing
- Configuration-based publisher switching
- Durable database-backed scheduling
- Idempotent publishing
- Automatic retry and exponential backoff
- Worker crash recovery
- Publishing attempt history
- Responsive React dashboard
- Docker Compose deployment
- Automated testing and GitHub Actions CI

## Technology Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, FastAPI |
| Frontend | React, TypeScript |
| Styling | Tailwind CSS |
| Database | SQLite |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| HTTP Client | HTTPX |
| Scheduling | Durable polling worker |
| Reverse Proxy | Nginx |
| Backend Testing | Pytest |
| Frontend Testing | Vitest |
| Deployment | Docker Compose |
| CI | GitHub Actions |

## Quick Start

### Prerequisites

- Git
- Docker
- Docker Compose

Clone the repository:

```sh
git clone https://github.com/Aayush9-spec/flyrank-capstone-social-studio.git
cd flyrank-capstone-social-studio
```

Create the local environment file:

```sh
cp .env.example .env
```

Start the complete application:

```sh
docker compose up --build -d --wait
```

The default Docker configuration uses mock publishing
for safe local evaluation.

Seed demonstration content:

```sh
docker compose run --rm migrate python backend/seed.py
```

### Application URLs

| Resource | URL |
| --- | --- |
| Dashboard | http://127.0.0.1:8080 |
| API Health | http://127.0.0.1:8080/api/health |
| Publisher Configuration | http://127.0.0.1:8080/api/publishers |
| Mock Publications | http://127.0.0.1:8080/api/mock-posts |

The backend's OpenAPI documentation is directly available
when running the backend locally on port 8000.
The Docker frontend proxies API routes under /api/.

## Application Workflow

1. Ingest a blog URL or Markdown content.
2. Create a campaign from the stored source.
3. Generate platform-specific variants.
4. Validate platform constraints.
5. Review, edit, approve or reject variants.
6. Schedule an approved publication.
7. Allow the background worker to publish.
8. Inspect publishing attempts and publication links.

## System Architecture

```mermaid
flowchart TD
    U[User] --> F[React Frontend]
    F --> N[Nginx Reverse Proxy]
    N --> A[FastAPI Backend]

    A --> I[Content Ingestion]
    A --> G[Caption Generation]
    G --> V[Platform Validation]
    V --> R[Human Review]
    R --> S[Scheduling Service]

    I --> D[(SQLite Database)]
    S --> D
    A --> D

    D --> W[Durable Publishing Worker]
    W --> P[Publisher Factory]

    P --> M[Mastodon Adapter]
    P --> X[Mock X Adapter]
    P --> L[Mock LinkedIn Adapter]
    P --> MM[Mock Mastodon Adapter]

    X --> D
    L --> D
    MM --> D
    W --> D
```

## Publisher Architecture

All publishing adapters implement the same SocialPublisher
interface.

| Adapter | Mode |
| --- | --- |
| MastodonPublisher | Real |
| MockXPublisher | Mock |
| MockLinkedInPublisher | Mock |
| MockMastodonPublisher | Mock |

Mock adapters persist publication records in the database
and expose them through the application's API.

## Enable Real Mastodon Publishing

Create an application using an account that you own.

Configure the following variables in the private .env file:

```dotenv
MASTODON_BASE_URL=https://mastodon.social
MASTODON_ACCESS_TOKEN=your_private_access_token
MASTODON_VISIBILITY=unlisted
DOCKER_PUBLISHER_ADAPTER=mastodon
```

Never commit real access tokens.

Before switching adapters, inspect existing publishing
jobs and stop the worker:

```sh
docker compose stop worker
```

Apply the configuration:

```sh
docker compose up -d --force-recreate backend worker
docker compose restart frontend
```

Verify the configured publishers:

```sh
curl http://127.0.0.1:8080/api/publishers
```

Only publish to an account that you own or are authorized
to manage.

## Switch Back to Mock Publishing

Set the following variable in .env:

```dotenv
DOCKER_PUBLISHER_ADAPTER=mock
```

Inspect existing jobs before restarting the worker.

```sh
docker compose stop worker
docker compose up -d --force-recreate backend worker
docker compose restart frontend
```

Existing scheduled jobs retain their stored adapter.
Changing the configuration affects newly scheduled jobs.

## Reliability Design

Scheduled jobs are persisted in SQLite rather than
being held only in process memory.

Each scheduled variant and publication time receives
a deterministic SHA-256 idempotency identifier.

The worker uses database-backed job claims, processing
leases, bounded retries and publishing attempt records.

Interrupted jobs can be recovered after lease expiry.

Mock publishers enforce database-backed duplicate
prevention. Mastodon publishing uses the provider's
native idempotency mechanism.

Real publishing recovery is bounded by the configured
recovery window and provider idempotency guarantees.

Ambiguous outcomes outside the safe recovery window
are marked uncertain instead of being blindly retried.

## API Overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /api/health | Application health |
| POST | /api/posts | Ingest content |
| GET | /api/posts | List stored content |
| POST | /api/campaigns | Create campaign |
| POST | /api/campaigns/{id}/generate | Generate variants |
| GET | /api/campaigns/{id}/variants | List variants |
| POST | /api/validate | Validate caption |
| PATCH | /api/variants/{id} | Edit variant |
| POST | /api/variants/{id}/approve | Approve variant |
| POST | /api/variants/{id}/reject | Reject variant |
| GET | /api/review/queue | Review queue |
| POST | /api/schedule | Schedule approved variant |
| GET | /api/jobs | List publishing jobs |
| GET | /api/jobs/{id}/attempts | Job attempt history |
| POST | /api/jobs/{id}/cancel | Cancel eligible job |
| GET | /api/publish-attempts | Publishing history |
| GET | /api/publishers | Publisher configuration |
| GET | /api/mock-posts | Mock publications |

## Local Development

### Backend

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.lock.txt
alembic upgrade head
```

Start the API:

```sh
python -m uvicorn app.main:app --app-dir backend --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Frontend

In a separate terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open:

http://127.0.0.1:5173

### Background Worker

Configure PUBLISHER_ADAPTER=mock in the local .env
before starting a safe local development worker.

From the repository root:

```sh
source .venv/bin/activate
WORKER_ENABLED=true PYTHONPATH=backend python backend/scripts/run_worker.py
```

## Automated Testing

Backend:

```sh
python -m pytest -q
```

Frontend:

```sh
cd frontend
npm ci
npm run test -- --run
npm run lint
npm run build
```

Basic acceptance probes against Docker:

```sh
python scripts/acceptance_basic.py
```

Security-header verification:

```sh
python scripts/verify-security-headers.py
```

## Acceptance Probes

| Probe | Verification |
| --- | --- |
| 1 | Generate valid platform-specific variants |
| 2 | Block invalid captions with named validation rules |
| 3 | Reject scheduling of unapproved variants |
| 4 | Publish an approved scheduled post to Mastodon |
| 5 | Recover an interrupted worker without duplicate publishing |
| 6 | Switch real publishing to a mock through configuration |

Detailed results and supporting evidence are available
in EVIDENCE.md and docs/evidence/.

## Security

- Private environment files excluded from Git
- Restricted local environment file permissions
- Non-root backend and worker containers
- Localhost-only Docker frontend exposure
- Platform validation before publication
- Human approval before scheduling
- Public URL validation for content ingestion
- Bounded network timeouts
- Nginx security headers
- Secret scanning and dependency vulnerability auditing

## Known Limitations

- Designed for local capstone evaluation rather than
  public multi-tenant production deployment.
- No application-level authentication or role-based
  authorization.
- SQLite is used instead of a distributed database.
- Real provider idempotency guarantees are time-bounded.
- Ambiguous publishing outcomes may require manual review.
- URL ingestion requires stronger network-level SSRF
  protection before public deployment.
- Caption generation uses deterministic templates rather
  than requiring a paid AI service.
- X and LinkedIn publishing are simulated.
- Image generation and social engagement analytics are
  outside the implemented scope.

## Project Documentation

- [DESIGN.md](DESIGN.md): Architecture and design decisions
- [EVIDENCE.md](EVIDENCE.md): Acceptance and testing evidence
- [BUILDLOG.md](BUILDLOG.md): Development process and AI usage
- [docs/evidence/](docs/evidence/): Supporting verification files

## Stop the Application

```sh
docker compose down
```

The database volume is retained.

Do not use docker compose down -v unless you intentionally
want to delete the stored application data.

## License

See the LICENSE file.
