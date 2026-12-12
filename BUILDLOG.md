
# Development Build Log

## Phase 1 — Project Design and Initialization

### Objective

Define the architecture, technology stack, data model,
API surface and publishing adapter interface.

### AI Assistance

ChatGPT assisted with:
- Interpreting the updated capstone requirements.
- Proposing the project architecture.
- Drafting DESIGN.md.
- Generating initial FastAPI and adapter code.
- Preparing repository setup instructions.

### Verification and Corrections

Pending local execution and manual code review.

Record actual errors, corrections and design changes
here after testing.

### Next Phase

Implement database persistence, blog ingestion,
content generation and constraint validation.


## Phase 2 — Database and Content Generation

### Objective

Implement persistent blog storage, campaign generation,
platform-specific content validation and automated tests.

### Implementation

- SQLAlchemy database models
- SQLite database configuration
- Alembic database migrations
- Blog URL and Markdown ingestion
- Platform-specific caption generation
- Character, hashtag and tone validation
- FastAPI REST API endpoints
- Draft variant editing
- Automated testing
- Database seed script

### AI Assistance

ChatGPT assisted with:

- Database schema design
- SQLAlchemy model implementation
- Alembic configuration
- Blog ingestion service
- Content generation logic
- Platform constraint validation
- REST API development
- Automated test generation
- Database seed script
- Python indentation and syntax corrections
- Project documentation

### Errors Encountered

1. IndentationError in backend/app/main.py.
2. SyntaxError in backend/app/routes/content.py.
3. Inconsistent indentation in REST API functions.
4. Incorrect formatting in automated test code.
5. Incorrect indentation in the database seed script.
6. Unnecessary backslashes introduced during code copying.

### Corrections

- Replaced incorrectly formatted Python code.
- Standardized indentation to four spaces.
- Corrected try and except block alignment.
- Corrected nested conditional statements and loops.
- Removed unnecessary escape characters.
- Corrected the Python main entry-point condition.
- Added syntax verification commands.
- Improved test database cleanup.
- Improved seed script duplicate prevention.

### Manual Verification

Actual local test results must be recorded in EVIDENCE.md.

### Known Limitations

- Template-based content generation.
- Rule-based tone validation.
- Additional production-level SSRF protection required.
- Human approval workflow is pending.
- External publishing and scheduling are pending.

### Next Phase

Phase 3 — Human review and approval workflow.
### Phase 3 Testing Issue and Resolution

Initially, Pytest collected only 15 tests instead
of the expected 39 tests.

Root cause:

- test_review.py was empty.
- test_scheduling.py was empty.

Resolution:

- Implemented 12 human review tests.
- Implemented 12 scheduling authorization tests.
- Updated pytest.ini to explicitly configure
  the asynchronous fixture loop scope.

Final verification:

39 passed, 1 warning in 0.99s.

All Phase 3 automated tests passed.


## Phase 4 — Publishing Adapters

### Objective

Implement interchangeable real and simulated
social media publishing adapters.

### Implementation

- Common asynchronous publisher interface
- Mastodon API adapter
- Mock X adapter
- Mock LinkedIn adapter
- Mock Mastodon adapter
- Configuration-based publisher factory
- Persistent mock publishing previews
- Publishing error classification
- Idempotency handling
- Credential verification script
- Controlled publishing smoke test
- 25 additional automated tests

### AI Assistance

ChatGPT assisted with adapter architecture,
Python implementation, HTTP error handling,
test design and terminal-based file creation.

Implementation decisions and generated code
require local developer verification.

### Design Decisions

Mastodon is the real publishing platform.

Mock publishers use persistent SQLite records
instead of external social media APIs.

Unlisted visibility is the default for test posts.

Uncertain publishing outcomes are distinguished
from ordinary retryable connection failures.

### Verification

Actual test output and manual publishing evidence
will be recorded in EVIDENCE.md.

### Next Phase

Durable scheduling, retries, publishing history
and crash recovery.


## Phase 5 — Durable Scheduling and Crash Recovery

### Objective

Automatically publish approved scheduled variants
with persistent state and recoverable execution.

### Implementation

- Persistent background worker
- Atomic job claiming
- Processing leases
- Attempt-number fencing
- Retry policy
- Rate-limit handling
- Publishing attempt history
- Crash recovery
- Idempotency preservation
- Safe job cancellation
- Controlled crash demonstration
- 25 additional automated tests

### AI Assistance

ChatGPT assisted with worker architecture,
database transaction design, retry classification,
crash recovery logic and automated test generation.

The developer is responsible for reviewing the code,
executing the tests and recording actual results.

### Design Decisions

SQLite is the durable queue.

The worker runs separately from the FastAPI server.

Real publishing recovery uses a bounded time window.

Uncertain external outcomes are not treated as
ordinary permanent failures.

### Verification

Actual automated test results and acceptance
demonstration evidence are recorded in EVIDENCE.md.

### Next Phase

Frontend dashboard and backend integration.


## Phase 6: Frontend Development and Integration

### Implementation

Implemented a responsive React and TypeScript dashboard
for the existing Social Media Studio backend.

Added content ingestion, campaign generation, platform
previews, human review, scheduling, publishing history
and publisher settings.

Created a centralized API client and reusable UI components.

### Issues Encountered

1. Frontend source files were initially created in the
   repository root instead of the frontend directory.

2. The Vite starter application appeared instead of the
   intended dashboard.

3. React reported an invalid hook call during routing.

4. ESLint reported an impure Date.now call during rendering.

5. Vitest initially reported that no test files were found.

### Resolution

- Backed up and transferred misplaced frontend source files.
- Corrected the frontend configuration and directory structure.
- Added React dependency deduplication and refreshed Vite.
- Used lazy state initialization for the scheduler date.
- Created Vitest configuration, setup and test files.

### Automated Testing

Added infrastructure, utility, API client and React
component tests.

Mocked API calls prevent accidental real publishing
during automated frontend testing.

Actual test outputs are stored in docs/evidence/.

### AI Assistance

ChatGPT assisted with architecture, frontend implementation,
terminal commands, debugging, automated test creation and
documentation.

Local execution, integration checks and repository
management were performed by the developer.

