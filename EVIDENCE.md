
# Capstone Evidence

## Phase 1

- [ ] Public GitHub repository created
- [ ] Design document added
- [ ] FastAPI server started
- [ ] Health endpoint verified

## Acceptance Probes

| Probe | Description | Status |
|---|---|---|
| 1 | Valid platform variants | Pending |
| 2 | Invalid variant blocked | Pending |
| 3 | Unapproved schedule refused | Pending |
| 4 | Real scheduled publishing | Pending |
| 5 | Crash recovery without duplicates | Pending |
| 6 | Configuration-based adapter swap | Pending |

Actual test outputs and command transcripts will
be added as implementation progresses.


## Phase 2 — Ingestion and Generation

### Database Migration

Command:

```bash
alembic upgrade head
alembic current
```

Actual output:

PENDING

### Python Syntax Verification

Command:

```bash
python -m compileall -q backend
```

Actual output:

PENDING

### Backend Health Check

Command:

```bash
curl http://127.0.0.1:8000/api/health
```

Actual output:

PENDING

### Acceptance Probe 1 — Valid Platform Variants

Relevant tests:

- test_generation
- test_campaign_generation
- test_markdown_ingestion

Actual output:

PENDING

### Acceptance Probe 2 — Invalid Variant Blocked

Relevant tests:

- test_character_limit
- test_hashtag_limit
- test_professional_tone
- test_invalid_edit_blocked

Actual output:

PENDING

### Duplicate Variant Prevention

Relevant test:

- test_duplicate_generation

Actual output:

PENDING

### Full Automated Test Suite

Command:

```bash
python -m pytest -v
```

Actual output:

PENDING

### Database Seed Verification

Command:

```bash
PYTHONPATH=backend python backend/seed.py
```

Actual output:

PENDING

### Database Records

Command:

```bash
sqlite3 social_studio.db "SELECT id, platform, status FROM variants;"
```

Actual output:

PENDING

### Public Blog URL Ingestion

Source URL:

PENDING

Actual API response:

PENDING

### Phase 2 Verification Status

Pending completion of local verification.
## Phase 3 — Verified Automated Test Results

Verification date: 2026-12-11

### Environment

- Operating system: macOS
- Python: 3.14.6
- Pytest: 9.2.0

### Test Execution

Command:

```bash
python -m pytest -v
```

Actual result:

```text
collected 39 items
39 passed, 1 warning in 0.99s
```

### Test Summary

| Test Suite | Passed | Failed |
|---|---:|---:|
| Content and ingestion | 15 | 0 |
| Human review | 12 | 0 |
| Scheduling authorization | 12 | 0 |
| Total | 39 | 0 |

### Acceptance Probe 3

Test: test_unapproved_variant_cannot_be_scheduled

Result: PASSED

Unapproved variants receive HTTP 409 and no
scheduled publishing job is created.

### Additional Verified Behaviour

- Variant approval and rejection
- Duplicate approval prevention
- Approval removal after editing
- Rejected variant scheduling prevention
- Approved variant scheduling
- Duplicate scheduled job prevention
- Past timestamp rejection
- Timezone validation
- Approved caption snapshot preservation
- Active scheduled job protection
- Equivalent timezone idempotency

### Known Warning

Starlette reports a deprecation warning regarding
HTTPX usage with TestClient.

This warning does not cause test failures.

### Verification Status

All 39 automated tests passed successfully.


## Phase 4 — Publishing Adapter Evidence

### Mastodon Credential Verification

Status: PENDING

Record actual account verification output.
Do not include access tokens.

### Real Mastodon Publishing

Status: PENDING

- Variant ID:
- External post ID:
- Live post URL:
- Verification date:

### Mock X Publishing

Status: PENDING

- External ID:
- Mock preview URL:

### Mock LinkedIn Publishing

Status: PENDING

- External ID:
- Mock preview URL:

### Mock Idempotency

Status: PENDING

Record the original and repeated publishing
identifiers and database duplicate-check output.

### Acceptance Probe 6

Status: PENDING

Demonstrate changing PUBLISHER_ADAPTER from
mastodon to mock without changing Python code.

Record the publisher configuration response
and the simulated publishing result.

### Automated Verification

Status: PENDING

Expected existing tests: 39
Expected new tests: 25
Expected total tests: 64

Record actual test results after execution.

### Remaining Acceptance Probes

Scheduled real publishing and worker crash recovery
will be verified during Phase 5.


### Phase 4 Actual Automated Test Output

```text
============================= test session starts ==============================
platform darwin -- Python 3.14.6, pytest-9.2.0, pluggy-1.7.0 -- /Users/aayushkumarsingh/flyrank-capstone-social-studio/.venv/bin/python3
cachedir: .pytest_cache
rootdir: /Users/aayushkumarsingh/flyrank-capstone-social-studio
configfile: pytest.ini
testpaths: backend/tests
plugins: anyio-4.16.0, asyncio-1.5.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 64 items

backend/tests/test_content.py::test_health PASSED                        [  1%]
backend/tests/test_content.py::test_markdown_ingestion PASSED            [  3%]
backend/tests/test_content.py::test_missing_source PASSED                [  4%]
backend/tests/test_content.py::test_multiple_sources_rejected PASSED     [  6%]
backend/tests/test_content.py::test_private_url_blocked PASSED           [  7%]
backend/tests/test_content.py::test_campaign_missing_post PASSED         [  9%]
backend/tests/test_content.py::test_character_limit PASSED               [ 10%]
backend/tests/test_content.py::test_hashtag_limit PASSED                 [ 12%]
backend/tests/test_content.py::test_professional_tone PASSED             [ 14%]
backend/tests/test_content.py::test_valid_caption PASSED                 [ 15%]
backend/tests/test_content.py::test_generation PASSED                    [ 17%]
backend/tests/test_content.py::test_campaign_generation PASSED           [ 18%]
backend/tests/test_content.py::test_duplicate_generation PASSED          [ 20%]
backend/tests/test_content.py::test_invalid_edit_blocked PASSED          [ 21%]
backend/tests/test_content.py::test_valid_edit PASSED                    [ 23%]
backend/tests/test_publishers.py::test_mastodon_factory PASSED           [ 25%]
backend/tests/test_publishers.py::test_mock_x_factory PASSED             [ 26%]
backend/tests/test_publishers.py::test_mock_linkedin_factory PASSED      [ 28%]
backend/tests/test_publishers.py::test_configuration_switch PASSED       [ 29%]
backend/tests/test_publishers.py::test_unknown_adapter PASSED            [ 31%]
backend/tests/test_publishers.py::test_missing_mastodon_token PASSED     [ 32%]
backend/tests/test_publishers.py::test_insecure_mastodon_url PASSED      [ 34%]
backend/tests/test_publishers.py::test_mastodon_success PASSED           [ 35%]
backend/tests/test_publishers.py::test_mastodon_idempotency_header PASSED [ 37%]
backend/tests/test_publishers.py::test_mastodon_authentication_error PASSED [ 39%]
backend/tests/test_publishers.py::test_mastodon_permission_error PASSED  [ 40%]
backend/tests/test_publishers.py::test_mastodon_invalid_content PASSED   [ 42%]
backend/tests/test_publishers.py::test_mastodon_rate_limit PASSED        [ 43%]
backend/tests/test_publishers.py::test_mastodon_rate_limit_fallback PASSED [ 45%]
backend/tests/test_publishers.py::test_mastodon_server_error PASSED      [ 46%]
backend/tests/test_publishers.py::test_mastodon_read_timeout PASSED      [ 48%]
backend/tests/test_publishers.py::test_mastodon_connection_error PASSED  [ 50%]
backend/tests/test_publishers.py::test_mastodon_invalid_success_response PASSED [ 51%]
backend/tests/test_publishers.py::test_mock_x_persistence PASSED         [ 53%]
backend/tests/test_publishers.py::test_mock_linkedin_persistence PASSED  [ 54%]
backend/tests/test_publishers.py::test_mock_duplicate_prevention PASSED  [ 56%]
backend/tests/test_publishers.py::test_mock_idempotency_conflict PASSED  [ 57%]
backend/tests/test_publishers.py::test_mock_empty_caption PASSED         [ 59%]
backend/tests/test_publishers.py::test_publishers_endpoint PASSED        [ 60%]
backend/tests/test_publishers.py::test_missing_mock_post PASSED          [ 62%]
backend/tests/test_review.py::test_review_queue PASSED                   [ 64%]
backend/tests/test_review.py::test_approve_variant PASSED                [ 65%]
backend/tests/test_review.py::test_reject_variant PASSED                 [ 67%]
backend/tests/test_review.py::test_approve_missing_variant PASSED        [ 68%]
backend/tests/test_review.py::test_reject_missing_variant PASSED         [ 70%]
backend/tests/test_review.py::test_duplicate_approval PASSED             [ 71%]
backend/tests/test_review.py::test_rejected_variant_requires_edit PASSED [ 73%]
backend/tests/test_review.py::test_edit_rejected_variant PASSED          [ 75%]
backend/tests/test_review.py::test_edit_approved_variant_resets_status PASSED [ 76%]
backend/tests/test_review.py::test_approved_variant_removed_from_queue PASSED [ 78%]
backend/tests/test_review.py::test_scheduled_variant_cannot_be_edited PASSED [ 79%]
backend/tests/test_review.py::test_scheduled_variant_cannot_be_rejected PASSED [ 81%]
backend/tests/test_scheduling.py::test_unapproved_variant_cannot_be_scheduled PASSED [ 82%]
backend/tests/test_scheduling.py::test_rejected_variant_cannot_be_scheduled PASSED [ 84%]
backend/tests/test_scheduling.py::test_approved_variant_can_be_scheduled PASSED [ 85%]
backend/tests/test_scheduling.py::test_duplicate_scheduling_returns_same_job PASSED [ 87%]
backend/tests/test_scheduling.py::test_schedule_in_past_is_blocked PASSED [ 89%]
backend/tests/test_scheduling.py::test_schedule_without_timezone_is_blocked PASSED [ 90%]
backend/tests/test_scheduling.py::test_schedule_missing_variant PASSED   [ 92%]
backend/tests/test_scheduling.py::test_caption_snapshot PASSED           [ 93%]
backend/tests/test_scheduling.py::test_get_scheduled_job PASSED          [ 95%]
backend/tests/test_scheduling.py::test_get_missing_job PASSED            [ 96%]
backend/tests/test_scheduling.py::test_edit_removes_scheduling_authorization PASSED [ 98%]
backend/tests/test_scheduling.py::test_equivalent_timezones_same_job PASSED [100%]

=============================== warnings summary ===============================
.venv/lib/python3.14/site-packages/fastapi/testclient.py:1
  /Users/aayushkumarsingh/flyrank-capstone-social-studio/.venv/lib/python3.14/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 64 passed, 1 warning in 1.08s =========================
```

## Phase 5 — Durable Scheduling Evidence

### Automated Verification

Status: PENDING

Expected previous tests: 64
Expected new worker tests: 25
Expected total tests: 89

Record actual test execution results.

### Acceptance Probe 4

Status: PENDING

Approved variant ID:
Scheduled job ID:
Scheduled timestamp:
Published timestamp or observed completion time:
External Mastodon post ID:
Live Mastodon URL:

Record evidence that the worker automatically
published the approved scheduled variant.

### Acceptance Probe 5 — Mock Recovery

Status: PENDING

Scheduled job ID:
Original external ID:
Recovered external ID:
Original idempotency key:
Interrupted attempt:
Successful recovery attempt:
Number of matching mock posts:

### Acceptance Probe 5 — Real Recovery

Status: PENDING

Scheduled job ID:
Original Mastodon post ID:
Recovered Mastodon post ID:
Live URL:
Original idempotency key:
Final job status:
Number of matching real posts:

### Retry Verification

Status: PENDING

Record rate-limit, retry backoff and retry-limit
automated test results.

### Job Cancellation

Status: PENDING

Record the cancellation API response.

### Known Limitations

Real external idempotency has a bounded retention
window.

Uncertain outcomes may require manual reconciliation.


### Phase 5 Actual Automated Test Output

```text
============================= test session starts ==============================
platform darwin -- Python 3.14.6, pytest-9.2.0, pluggy-1.7.0 -- /Users/aayushkumarsingh/flyrank-capstone-social-studio/.venv/bin/python3
cachedir: .pytest_cache
rootdir: /Users/aayushkumarsingh/flyrank-capstone-social-studio
configfile: pytest.ini
testpaths: backend/tests
plugins: anyio-4.16.0, asyncio-1.5.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 89 items

backend/tests/test_content.py::test_health PASSED                        [  1%]
backend/tests/test_content.py::test_markdown_ingestion PASSED            [  2%]
backend/tests/test_content.py::test_missing_source PASSED                [  3%]
backend/tests/test_content.py::test_multiple_sources_rejected PASSED     [  4%]
backend/tests/test_content.py::test_private_url_blocked PASSED           [  5%]
backend/tests/test_content.py::test_campaign_missing_post PASSED         [  6%]
backend/tests/test_content.py::test_character_limit PASSED               [  7%]
backend/tests/test_content.py::test_hashtag_limit PASSED                 [  8%]
backend/tests/test_content.py::test_professional_tone PASSED             [ 10%]
backend/tests/test_content.py::test_valid_caption PASSED                 [ 11%]
backend/tests/test_content.py::test_generation PASSED                    [ 12%]
backend/tests/test_content.py::test_campaign_generation PASSED           [ 13%]
backend/tests/test_content.py::test_duplicate_generation PASSED          [ 14%]
backend/tests/test_content.py::test_invalid_edit_blocked PASSED          [ 15%]
backend/tests/test_content.py::test_valid_edit PASSED                    [ 16%]
backend/tests/test_publishers.py::test_mastodon_factory PASSED           [ 17%]
backend/tests/test_publishers.py::test_mock_x_factory PASSED             [ 19%]
backend/tests/test_publishers.py::test_mock_linkedin_factory PASSED      [ 20%]
backend/tests/test_publishers.py::test_configuration_switch PASSED       [ 21%]
backend/tests/test_publishers.py::test_unknown_adapter PASSED            [ 22%]
backend/tests/test_publishers.py::test_missing_mastodon_token PASSED     [ 23%]
backend/tests/test_publishers.py::test_insecure_mastodon_url PASSED      [ 24%]
backend/tests/test_publishers.py::test_mastodon_success PASSED           [ 25%]
backend/tests/test_publishers.py::test_mastodon_idempotency_header PASSED [ 26%]
backend/tests/test_publishers.py::test_mastodon_authentication_error PASSED [ 28%]
backend/tests/test_publishers.py::test_mastodon_permission_error PASSED  [ 29%]
backend/tests/test_publishers.py::test_mastodon_invalid_content PASSED   [ 30%]
backend/tests/test_publishers.py::test_mastodon_rate_limit PASSED        [ 31%]
backend/tests/test_publishers.py::test_mastodon_rate_limit_fallback PASSED [ 32%]
backend/tests/test_publishers.py::test_mastodon_server_error PASSED      [ 33%]
backend/tests/test_publishers.py::test_mastodon_read_timeout PASSED      [ 34%]
backend/tests/test_publishers.py::test_mastodon_connection_error PASSED  [ 35%]
backend/tests/test_publishers.py::test_mastodon_invalid_success_response PASSED [ 37%]
backend/tests/test_publishers.py::test_mock_x_persistence PASSED         [ 38%]
backend/tests/test_publishers.py::test_mock_linkedin_persistence PASSED  [ 39%]
backend/tests/test_publishers.py::test_mock_duplicate_prevention PASSED  [ 40%]
backend/tests/test_publishers.py::test_mock_idempotency_conflict PASSED  [ 41%]
backend/tests/test_publishers.py::test_mock_empty_caption PASSED         [ 42%]
backend/tests/test_publishers.py::test_publishers_endpoint PASSED        [ 43%]
backend/tests/test_publishers.py::test_missing_mock_post PASSED          [ 44%]
backend/tests/test_review.py::test_review_queue PASSED                   [ 46%]
backend/tests/test_review.py::test_approve_variant PASSED                [ 47%]
backend/tests/test_review.py::test_reject_variant PASSED                 [ 48%]
backend/tests/test_review.py::test_approve_missing_variant PASSED        [ 49%]
backend/tests/test_review.py::test_reject_missing_variant PASSED         [ 50%]
backend/tests/test_review.py::test_duplicate_approval PASSED             [ 51%]
backend/tests/test_review.py::test_rejected_variant_requires_edit PASSED [ 52%]
backend/tests/test_review.py::test_edit_rejected_variant PASSED          [ 53%]
backend/tests/test_review.py::test_edit_approved_variant_resets_status PASSED [ 55%]
backend/tests/test_review.py::test_approved_variant_removed_from_queue PASSED [ 56%]
backend/tests/test_review.py::test_scheduled_variant_cannot_be_edited PASSED [ 57%]
backend/tests/test_review.py::test_scheduled_variant_cannot_be_rejected PASSED [ 58%]
backend/tests/test_scheduling.py::test_unapproved_variant_cannot_be_scheduled PASSED [ 59%]
backend/tests/test_scheduling.py::test_rejected_variant_cannot_be_scheduled PASSED [ 60%]
backend/tests/test_scheduling.py::test_approved_variant_can_be_scheduled PASSED [ 61%]
backend/tests/test_scheduling.py::test_duplicate_scheduling_returns_same_job PASSED [ 62%]
backend/tests/test_scheduling.py::test_schedule_in_past_is_blocked PASSED [ 64%]
backend/tests/test_scheduling.py::test_schedule_without_timezone_is_blocked PASSED [ 65%]
backend/tests/test_scheduling.py::test_schedule_missing_variant PASSED   [ 66%]
backend/tests/test_scheduling.py::test_caption_snapshot PASSED           [ 67%]
backend/tests/test_scheduling.py::test_get_scheduled_job PASSED          [ 68%]
backend/tests/test_scheduling.py::test_get_missing_job PASSED            [ 69%]
backend/tests/test_scheduling.py::test_edit_removes_scheduling_authorization PASSED [ 70%]
backend/tests/test_scheduling.py::test_equivalent_timezones_same_job PASSED [ 71%]
backend/tests/test_worker.py::test_future_job_not_claimed PASSED         [ 73%]
backend/tests/test_worker.py::test_due_job_claimed PASSED                [ 74%]
backend/tests/test_worker.py::test_claim_creates_attempt PASSED          [ 75%]
backend/tests/test_worker.py::test_active_job_not_claimed_twice PASSED   [ 76%]
backend/tests/test_worker.py::test_successful_publication PASSED         [ 77%]
backend/tests/test_worker.py::test_variant_marked_published PASSED       [ 78%]
backend/tests/test_worker.py::test_success_attempt_history PASSED        [ 79%]
backend/tests/test_worker.py::test_permanent_failure PASSED              [ 80%]
backend/tests/test_worker.py::test_retryable_failure PASSED              [ 82%]
backend/tests/test_worker.py::test_retry_not_claimed_early PASSED        [ 83%]
backend/tests/test_worker.py::test_rate_limit_respected PASSED           [ 84%]
backend/tests/test_worker.py::test_retry_limit PASSED                    [ 85%]
backend/tests/test_worker.py::test_expired_lease_recovered PASSED        [ 86%]
backend/tests/test_worker.py::test_recovery_preserves_key PASSED         [ 87%]
backend/tests/test_worker.py::test_interrupted_attempt_recorded PASSED   [ 88%]
backend/tests/test_worker.py::test_stale_worker_cannot_finalize PASSED   [ 89%]
backend/tests/test_worker.py::test_real_recovery_window_expires PASSED   [ 91%]
backend/tests/test_worker.py::test_uncertain_error_retried PASSED        [ 92%]
backend/tests/test_worker.py::test_unapproved_job_not_published PASSED   [ 93%]
backend/tests/test_worker.py::test_mock_crash_recovery_no_duplicate PASSED [ 94%]
backend/tests/test_worker.py::test_worker_process_once PASSED            [ 95%]
backend/tests/test_worker.py::test_exponential_backoff PASSED            [ 96%]
backend/tests/test_worker.py::test_history_endpoint PASSED               [ 97%]
backend/tests/test_worker.py::test_missing_job_history PASSED            [ 98%]
backend/tests/test_worker.py::test_cancel_pending_job PASSED             [100%]

=============================== warnings summary ===============================
.venv/lib/python3.14/site-packages/fastapi/testclient.py:1
  /Users/aayushkumarsingh/flyrank-capstone-social-studio/.venv/lib/python3.14/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 89 passed, 1 warning in 1.54s =========================
```

## Phase 6: Frontend Testing Evidence

### Frontend Automated Tests

Full log: [Frontend tests](docs/evidence/phase6-frontend-tests.txt)

```text
 [32m✓[39m src/tests/components.test.tsx[2m > [22mVariantCard[2m > [22mdisplays backend validation errors[32m 11[2mms[22m[39m
 [32m✓[39m src/tests/components.test.tsx[2m > [22mVariantCard[2m > [22mdisplays a scheduling link for approved variants[32m 5[2mms[22m[39m
 [32m✓[39m src/tests/components.test.tsx[2m > [22mVariantCard[2m > [22mhides scheduling links for draft variants[32m 2[2mms[22m[39m
 [32m✓[39m src/tests/components.test.tsx[2m > [22mVariantCard[2m > [22mhides scheduling links after unsaved edits[32m 26[2mms[22m[39m
 [32m✓[39m src/tests/components.test.tsx[2m > [22mVariantCard[2m > [22mrequires editing before approving rejected variants[32m 3[2mms[22m[39m
 [32m✓[39m src/tests/components.test.tsx[2m > [22mVariantCard[2m > [22mprevents editing published variants[32m 2[2mms[22m[39m

[2m Test Files [22m [1m[32m4 passed[39m[22m[90m (4)[39m
[2m      Tests [22m [1m[32m65 passed[39m[22m[90m (65)[39m
[2m   Start at [22m 23:31:00
[2m   Duration [22m 1.25s[2m (environment 62%, setup 16%, tests 11%, import 7%, transform 3%)[22m

```

### Backend Regression Tests

Full log: [Backend tests](docs/evidence/phase6-backend-tests.txt)

```text

=============================== warnings summary ===============================
.venv/lib/python3.14/site-packages/fastapi/testclient.py:1
  /Users/aayushkumarsingh/flyrank-capstone-social-studio/.venv/lib/python3.14/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 89 passed, 1 warning in 1.50s =========================
```

### Frontend Code Quality

Lint output: [ESLint](docs/evidence/phase6-lint.txt)

Build output: [Production build](docs/evidence/phase6-build.txt)

---

# Final Capstone Acceptance Report

## Acceptance Probe 1 — Valid Variant Generation

Result: PASS

A campaign generated platform-specific variants for
Mastodon, mock X and mock LinkedIn.

The generated captions passed the configured platform
validation rules.

Reproduction script:

scripts/acceptance_basic.py

## Acceptance Probe 2 — Invalid Variant Rejection

Result: PASS

An X caption exceeding its configured character limit
was submitted through the editing endpoint.

The backend returned HTTP 422 with a named length rule.

The original valid draft remained unchanged.

## Acceptance Probe 3 — Approval Enforcement

Result: PASS

Scheduling an unapproved variant was rejected with
a client error.

This verifies that human approval is enforced by
backend business logic rather than only by the UI.

## Acceptance Probe 4 — Real Scheduled Publishing

Result: PASS

An approved Mastodon variant was scheduled and
published through the background worker.

A real publication identifier and live URL were
recorded.

Evidence:

- docs/evidence/phase7/probe-4-job.json
- docs/evidence/phase7/probe-4-attempts.json
- docs/evidence/phase7/probe-4-live-url.txt

An earlier attempt encountered Docker network
connectivity failures. Those failures were preserved
as part of the development evidence.

## Acceptance Probe 5 — Worker Crash Recovery

Result: PASS

The worker was deliberately interrupted after a
successful provider publication but before completing
the local success transaction.

After restart and lease recovery, the original
idempotency identifier was reused.

Successful recovery job: 5

Final job status: published

Retry count: 1

Attempt results:

1. interrupted
2. success

External publication identifier:

117772315097963631

Live publication:

https://mastodon.social/@socialstudio_aayush/117772315097963631

The recovered publication retained the original
provider publication identifier.

No duplicate publication was observed in the
controlled recovery demonstration.

Evidence:

- docs/evidence/phase7/probe-5-before-crash.json
- docs/evidence/phase7/probe-5-after-crash.json
- docs/evidence/phase7/probe-5-job.json
- docs/evidence/phase7/probe-5-attempts.json

An earlier recovery experiment exceeded the safe
recovery window and was marked uncertain.

That job was retained without blind republication.

## Acceptance Probe 6 — Configuration-Based Switching

Result: PASS

The Mastodon publisher was switched from real
publishing to a database-backed mock adapter through
configuration.

The approval, scheduling and publishing workflow
continued without changing application business logic.

The resulting mock publication was available through:

http://127.0.0.1:8080/api/mock-posts/1

Evidence:

- docs/evidence/phase7/probe-6-publishers-before.json
- docs/evidence/phase7/probe-6-publishers-after.json
- docs/evidence/phase7/probe-6-job.json
- docs/evidence/phase7/probe-6-attempts.json
- docs/evidence/phase7/probe-6-mock-publication.json
- scripts/verify-probe-6.py

The initial pre-publication snapshot was captured
later than intended. The functional verification
was adjusted to recognize this evidence limitation.

No historical evidence was fabricated or altered
to claim that an earlier pending snapshot existed.

## Final Security and Regression Verification

Supporting reports are stored in:

docs/evidence/final/

These reports include the actual backend and frontend
test results, linting, production build, secret scanning,
dependency auditing, static security analysis and
Docker security verification.

The reports should be consulted for exact test counts
and security findings.

## Evidence Integrity

Acceptance evidence is retained as actual application
responses and verification outputs.

Non-secret idempotency identifiers are preserved to
demonstrate duplicate-prevention behavior.

Private API credentials and environment files are
excluded from the public repository.

