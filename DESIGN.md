# Social Media Studio — Phase 1 Design

## Problem and scope
Convert a stored blog URL or Markdown article into platform-specific text variants, require human approval, and publish approved variants at scheduled UTC times. Use Mastodon (owned test account), Mock X and Mock LinkedIn. Non-goal: image generation, engagement analytics and real X/LinkedIn publishing.

## Architecture
```mermaid
flowchart TD
 A[URL or Markdown] --> B[Ingestion and stored post]
 B --> C[Template or optional AI generator]
 C --> D[Constraint validator]
 D --> E[Human review]
 E --> F[Persistent job store]
 F --> G[Worker and SocialPublisher registry]
 G --> H[Mastodon]
 G --> I[Mock X]
 G --> J[Mock LinkedIn]
 H --> K[Publish history]
 I --> K
 J --> K
```
FastAPI separates HTTP, services, repositories and adapters; SQLite persists data; React is optional UI. APScheduler wakes a worker that claims due database jobs atomically. URL ingestion permits public HTTP(S) only, with private-address and redirect checks, timeouts and size limits.

## Constraint profiles (project-defined)
| Platform | Max characters | Max hashtags | Enforceable tone proxy |
|---|---:|---:|---|
| Mastodon | 500 | 5 | No all-caps words of 5+ letters except allowlisted acronyms |
| Mock X | 280 | 2 | No more than one exclamation mark |
| Mock LinkedIn | 1500 | 3 | No configured slang terms or repeated exclamation marks |

Count hashtags and characters deterministically; validate on generation, edit, approval and before publish. Tone proxies are not semantic guarantees. Check actual Mastodon instance limits before publishing.

## Data model
- posts: id, title, body, source_url, created_at; immutable source for generation.
- campaigns: id, post_id, created_at.
- variants: id, campaign_id, platform, text, status, revision; draft/approved/rejected/published.
- jobs: id, variant_id, revision, adapter, target, scheduled_at_utc, key UNIQUE, state, lease_until, next_attempt_at; UNIQUE(variant_id, scheduled_at_utc).
- attempts: id, job_id, started_at, finished_at, outcome, error, external_id, live_url.
- mock_posts: id, key UNIQUE, platform, text, created_at.

## API surface
POST /api/posts; POST /api/campaigns; POST /api/campaigns/{id}/generate; GET /api/campaigns/{id}; PATCH /api/variants/{id}; POST /api/variants/{id}/approve; POST /api/variants/{id}/reject; POST /api/schedule; GET /api/schedule; GET /api/history; GET /api/health. Invalid input returns 422; unapproved scheduling returns 409. Edits invalidate approval; disallow editing/rejecting while an active job exists unless cancelled first.

## Adapter contract and reliability
`SocialPublisher.publish(text, target, idempotency_key) -> PublishResult(external_id, live_url)`; registry selects adapter by configuration, persisted on each job. Stable SHA-256 key from variant ID and normalized UTC slot. Mock adapters use atomic unique-key insertion. Mastodon receives the same Idempotency-Key on retries. Claim jobs using transactional leases; record each attempt before network I/O; atomically persist confirmed success and variant status. Retry transient failures with bounded backoff and Retry-After; never blindly resend ambiguous requests beyond provider deduplication window: mark needs_reconciliation. Exactly-once external delivery cannot be guaranteed indefinitely without provider support. Never publish unapproved content. Keep secrets in .env, redact logs.

## Acceptance plan
1. Ingest and generate valid variants. 2. Reject invalid constraints. 3. Reject unapproved scheduling. 4. Publish approved post to owned Mastodon account two minutes later with live URL. 5. Crash/restart and demonstrate no duplicate within supported retry conditions. 6. Swap adapter by configuration. Record actual outputs in EVIDENCE.md, not fabricated results.

## Phase 4 — Publisher Architecture

### Adapter Pattern

All publishing implementations follow the common
SocialPublisher interface.

Each adapter receives:

- Approved caption
- Destination platform
- Stable idempotency key

Each successful operation returns:

- External publishing identifier
- Live post URL or mock preview URL

### Factory Pattern

The publisher factory selects the implementation
using the configured adapter name.

Mastodon can switch between real and simulated
publishing without modifying business logic.

Scheduled jobs preserve their selected adapter.

### Mock Publishing

Mock publishers persist records in the mock_posts
database table.

A unique idempotency key prevents duplicate records.

Reusing an existing key with different content or
platform raises an idempotency conflict.

### Real Publishing

Mastodon publishing uses:

POST /api/v1/statuses

The request includes bearer authentication,
caption content, visibility and an idempotency key.

### Failure Classification

Permanent failures should not be automatically retried.

Rate-limited requests may be retried after the
specified delay.

Uncertain outcomes require careful recovery because
the external post may already exist.

Mastodon idempotency keys are retained for up to
one hour. Recovery outside the retention window
must not blindly repeat an uncertain request.

### Future Worker Integration

Phase 5 will implement:

- Persistent job execution
- Job claiming and leases
- Retry scheduling
- Publish attempt history
- Crash recovery
- Successful job status transitions
- Uncertain outcome reconciliation
- Restart-safe publishing verification


## Phase 5 — Durable Worker Architecture

### Persistent Queue

Scheduled jobs are stored in SQLite.

The worker polls the database for due pending jobs
and retrying jobs whose next attempt time has arrived.

### Atomic Claiming

BEGIN IMMEDIATE serializes SQLite write transactions.

A job claim updates its processing status, assigns
a lease and creates an attempt record before the
external publishing operation begins.

### Fencing

Attempt numbers act as fencing tokens.

An older worker cannot overwrite the result of a
newer attempt after its lease has expired.

### Retry Policy

Temporary failures use exponential backoff.

Rate-limit delays respect the external service's
Retry-After value.

Permanent failures are not automatically retried.

### Crash Recovery

Expired processing leases are recovered.

The interrupted attempt is recorded and the original
idempotency key is reused.

Mock adapters provide database-backed deduplication.

Real Mastodon recovery is limited to a conservative
time window and depends on remote idempotency.

Unresolved outcomes are marked uncertain rather than
blindly retried indefinitely.

### Transaction Boundaries

Database transactions are committed before external
network calls.

The publishing result and attempt outcome are
persisted in a subsequent database transaction.

### Deployment Constraints

The current implementation targets local SQLite use.

Production deployment would require authentication,
stronger operational monitoring, account binding,
lease renewal and additional concurrency testing.


## Phase 6: Frontend Architecture

### Technology Stack

- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- Lucide React
- Vitest
- React Testing Library

### Frontend Structure

    frontend/
        src/
            api/
            components/
            hooks/
            layouts/
            pages/
            tests/
            types/
            utils/
            App.tsx
            main.tsx
            index.css

### Architectural Responsibilities

The API client centralizes HTTP requests, request timeouts,
response parsing and backend error handling.

TypeScript interfaces describe the frontend API contracts.

Reusable components provide platform previews, status
indicators, validation feedback and user interactions.

Page components organize content ingestion, campaign
generation, human review, scheduling and publishing history.

The backend remains the authoritative source of validation,
approval, scheduling and publishing state.

### Human Review Enforcement

The frontend prevents approval of unsaved captions and
restricts editing of published variants.

Scheduling links are displayed for approved variants
without unsaved changes.

Backend authorization and validation remain mandatory,
regardless of frontend restrictions.

### Security Considerations

- Publishing credentials remain on the backend.
- External publication links are restricted to HTTPS.
- Backend errors are displayed through the API client.
- Real publishing is not performed by frontend unit tests.
- Mocked API responses isolate frontend automated tests.

### Testing Strategy

Frontend infrastructure tests verify rendering, routing
and user interaction.

Utility tests cover date formatting, platform constraints,
error messages and external URL handling.

API client tests verify request construction and error
handling using mocked HTTP responses.

Component tests cover caption editing, approval, rejection,
validation, scheduling links and published-state restrictions.

Live integration and worker recovery require separate
end-to-end acceptance testing.


---

# Final Architecture and Deployment Decisions

## 1. Architectural Approach

The application uses a modular backend with separate
responsibilities for ingestion, generation, validation,
review, scheduling and publishing.

The frontend communicates with the backend through
REST APIs. Publishing is executed by a separate worker
process rather than inside the HTTP request lifecycle.

## 2. Deployment Architecture

```mermaid
flowchart LR
    B[Browser] --> N[Nginx and React]
    N --> A[FastAPI]
    A --> D[(Persistent SQLite Volume)]
    W[Publishing Worker] --> D
    W --> F[Publisher Factory]
    F --> M[Mastodon API]
    F --> K[Mock Publishers]
    K --> D
    MIG[Alembic Migration Service] --> D
```

The Docker Compose deployment contains:

- Migration service
- Backend API service
- Publishing worker service
- Frontend and reverse proxy service
- Persistent database volume

The migration service initializes the database before
dependent application services start.

## 3. Database Design

The main database entities are:

- Post: Original source content
- Campaign: Group of generated social variants
- Variant: Platform-specific publication content
- ScheduledJob: Durable publishing work item
- PublishAttempt: Individual publishing attempt
- MockPost: Persisted simulated publication

```mermaid
erDiagram
    POST ||--o{ CAMPAIGN : contains
    CAMPAIGN ||--o{ VARIANT : generates
    VARIANT ||--o{ SCHEDULED_JOB : schedules
    SCHEDULED_JOB ||--o{ PUBLISH_ATTEMPT : records

    POST {
        int id PK
        string title
        text content
        string source_url
    }

    CAMPAIGN {
        int id PK
        int post_id FK
    }

    VARIANT {
        int id PK
        int campaign_id FK
        string platform
        text caption
        string status
    }

    SCHEDULED_JOB {
        int id PK
        int variant_id FK
        string idempotency_key UK
        string adapter_name
        datetime scheduled_at
        string status
        int retry_count
    }

    PUBLISH_ATTEMPT {
        int id PK
        int job_id FK
        int attempt_number
        string result
        text error
    }

    MOCK_POST {
        int id PK
        string platform
        text caption
        string idempotency_key UK
    }
```

Mock publications are correlated with scheduled jobs
through idempotency identifiers rather than a direct
foreign-key relationship.

## 4. Human Review State Machine

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Approved: Approve
    Draft --> Rejected: Reject
    Rejected --> Draft: Edit
    Approved --> Draft: Edit when eligible
    Approved --> Rejected: Reject when eligible
    Approved --> Published: Successful publishing
    Published --> [*]
```

Only approved variants can be scheduled.

Active publishing jobs prevent unsafe changes to
associated variants.

## 5. Publishing Job State Machine

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Processing: Due and claimed
    Pending --> Cancelled: Eligible cancellation
    Processing --> Published: Success
    Processing --> Retrying: Recoverable failure
    Processing --> Failed: Permanent failure
    Processing --> Uncertain: Ambiguous outcome
    Retrying --> Processing: Retry due
    Retrying --> Cancelled: Eligible cancellation
    Retrying --> Uncertain: Recovery no longer safe
    Published --> [*]
    Failed --> [*]
    Cancelled --> [*]
```

The worker records each publishing attempt and uses
processing leases to recover interrupted work.

## 6. Adapter Abstraction

The SocialPublisher interface separates publishing
business logic from provider-specific implementations.

The worker obtains the appropriate implementation
through the publisher factory.

New adapters can be introduced without rewriting
the scheduling or human-review workflows.

## 7. Idempotency

A deterministic SHA-256 identifier is generated from
the variant identifier and scheduled publication time.

Database uniqueness constraints prevent duplicate
scheduled slots and duplicate mock publications.

The same identifier is reused across retries.

For real Mastodon publishing, the identifier is sent
through the provider's native idempotency mechanism.

## 8. Failure Handling

Failures are classified as:

- Permanent publishing failures
- Retryable connection failures
- Rate-limited requests
- Uncertain publishing outcomes
- Interrupted processing attempts

Retryable failures use bounded exponential backoff.

Rate-limit responses can influence retry timing.

An uncertain real publishing outcome is retried only
within the configured safe recovery policy.

## 9. Security Decisions

The application uses:

- Environment-based credential configuration
- Git and Docker exclusions for private files
- Non-root backend and worker execution
- Localhost-only frontend port exposure
- Nginx response security headers
- Public URL validation and network timeouts
- Human approval before publication
- Secret and dependency scanning

## 10. Architectural Trade-offs

SQLite simplifies reproducible local installation
and avoids external infrastructure requirements.

A polling worker provides durable scheduling without
requiring Redis or a separate message broker.

Deterministic generation keeps the application
functional without paid AI services.

These choices prioritize capstone reproducibility,
testability and reliable demonstration.

## 11. Production Improvements

Future production deployment would require:

- Authentication and role-based authorization
- Multi-tenant isolation
- PostgreSQL or another suitable production database
- Stronger network-level SSRF controls
- Encrypted credential storage and rotation
- Distributed worker coordination
- Centralized monitoring and alerting
- Provider-account binding for scheduled jobs
- Operational reconciliation of uncertain outcomes
- HTTPS and production deployment hardening

