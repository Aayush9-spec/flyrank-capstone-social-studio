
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


---

# Final Development Summary

## Phase 1 — Project Initialization

Created the public GitHub repository, backend structure,
environment configuration, project documentation and
publisher interface.

## Phase 2 — Content Processing

Implemented source content ingestion, campaign creation,
platform-specific caption generation and validation.

Introduced database models, migrations and backend
automated tests.

## Phase 3 — Human Review and Scheduling

Implemented approval, rejection, editing and
approval-gated scheduling.

Introduced deterministic idempotency identifiers and
database uniqueness constraints.

## Phase 4 — Publishing Adapters

Implemented real Mastodon publishing and database-backed
mock publishers.

Introduced provider-specific error classification and
configuration-based adapter selection.

## Phase 5 — Durable Publishing Worker

Implemented database-backed job claims, processing
leases, retry policies, attempt history and crash recovery.

Introduced uncertain outcomes for ambiguous publishing
failures outside the safe recovery policy.

## Phase 6 — Frontend

Developed the React and TypeScript application with
content management, campaign generation, review,
scheduling, publishing history and configuration views.

Implemented frontend automated tests and production
build verification.

## Phase 7 — Deployment and Acceptance Testing

Containerized the application using Docker Compose.

Added persistent database storage, migration services,
Nginx reverse proxy configuration and GitHub Actions CI.

Completed the six acceptance demonstrations.

Performed secret scanning, dependency auditing,
static security analysis and regression testing.

## Development Challenges

### Python Formatting

Indentation and copied code formatting caused syntax
errors during initial implementation.

Terminal heredoc commands and syntax compilation
checks were used to resolve these problems.

### React Dependency Resolution

An invalid React hook call was investigated.

Dependency installation and Vite dependency resolution
were corrected before frontend regression testing.

### Environment Configuration

An environment template was accidentally overwritten
during frontend setup.

The backend environment template was restored from
Git history.

### Docker Networking

Initial real publishing attempts encountered network
connectivity failures inside Docker.

The failed attempts were retained in the database.
A subsequent publishing experiment succeeded after
connectivity was restored.

### Crash Recovery

An initial interrupted job exceeded the safe recovery
window and was marked uncertain.

A later controlled recovery experiment completed
successfully using the original idempotency identifier.

### Acceptance Evidence Verification

The crash recovery verifier initially expected an
incorrect attempt result value.

The verifier was corrected to match the implemented
success result.

A late snapshot during the configuration-switching
experiment was documented as an evidence limitation.

### Security Auditing

Generic secret detection flagged publishing idempotency
identifiers in acceptance evidence.

The findings were investigated before applying narrowly
scoped secret-scanning exceptions.

Nginx security-header inheritance was also corrected
and verified.

## AI Assistance Disclosure

ChatGPT was used throughout development to assist with:

- Project planning and architecture
- Backend and frontend implementation
- Automated test design
- Debugging and error interpretation
- Docker and CI configuration
- Security audit guidance
- Documentation drafting

AI assistance generated and suggested implementation
code and terminal commands.

The developer executed the commands, configured the
local environment, performed application demonstrations,
reviewed outputs and managed the GitHub repository.

The project documentation records observed outcomes,
including failed experiments and known limitations.

## Final Learning Outcomes

This project provided practical experience with:

- REST API development
- Database modeling and migrations
- Human-in-the-loop workflows
- Adapter-based software architecture
- Idempotent external operations
- Durable background processing
- Failure classification and recovery
- Automated software testing
- Containerized deployment
- Continuous integration
- Security auditing
- Technical documentation

