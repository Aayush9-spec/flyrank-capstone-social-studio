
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
