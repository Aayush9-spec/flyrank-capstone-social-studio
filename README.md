
# Social Media Studio

FlyRank Internship — Backend AI Engineering Capstone

## Overview

Social Media Studio converts a single blog post into
platform-specific social media content with human
approval, durable scheduling and idempotent publishing.

## Planned Features

- Blog URL and Markdown ingestion
- Platform-specific content generation
- Constraint validation
- Human review and approval
- Real Mastodon publishing
- Mock X and LinkedIn adapters
- Durable scheduling
- Publish history and retry tracking

## Technology Stack

- Python and FastAPI
- React and Tailwind CSS
- SQLite and SQLAlchemy
- APScheduler
- Mastodon API
- Pytest

## Current Development Status

Phase 1: Project initialization and system design.

## Architecture

See [DESIGN.md](DESIGN.md).

## Local Setup

Create and activate a Python virtual environment.

Install dependencies:

    pip install -r backend/requirements.txt

Start the API:

    python -m uvicorn app.main:app --app-dir backend --reload

API documentation: http://localhost:8000/docs

## Limitations

The project is under active development.
Publishing and scheduling are not implemented yet.

## License

MIT
