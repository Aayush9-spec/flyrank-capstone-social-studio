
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