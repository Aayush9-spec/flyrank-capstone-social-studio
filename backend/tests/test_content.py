import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

from app.models.entities import Post, Platform

from app.services.generation import generate_all_variants
from app.services.validation import validate_caption


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)

    def override_get_db():
        db = TestingSession()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def create_sample_campaign(client):
    response = client.post(
        "/api/posts",
        json={
            "title": "Backend Engineering",
            "content": (
                "Idempotency prevents duplicate records. "
                "Durable scheduling improves reliability."
            )
        }
    )

    assert response.status_code == 201

    post_id = response.json()["id"]

    response = client.post(
        "/api/campaigns",
        json={"post_id": post_id}
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_markdown_ingestion(client):
    response = client.post(
        "/api/posts",
        json={
            "content": (
                "# Backend Engineering\n\n"
                "Reliable systems use persistent storage."
            )
        }
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Backend Engineering"


def test_missing_source(client):
    response = client.post(
        "/api/posts",
        json={}
    )

    assert response.status_code == 422


def test_multiple_sources_rejected(client):
    response = client.post(
        "/api/posts",
        json={
            "content": "This is a valid sample article.",
            "url": "https://example.com"
        }
    )

    assert response.status_code == 422


def test_private_url_blocked(client):
    response = client.post(
        "/api/posts",
        json={
            "url": "http://127.0.0.1"
        }
    )

    assert response.status_code == 422


def test_campaign_missing_post(client):
    response = client.post(
        "/api/campaigns",
        json={"post_id": 999}
    )

    assert response.status_code == 404


def test_character_limit():
    result = validate_caption(
        Platform.X,
        "a" * 281
    )

    assert result["valid"] is False
    assert "Length rule" in result["errors"][0]


def test_hashtag_limit():
    result = validate_caption(
        Platform.X,
        "New article #AI #Tech #Python"
    )

    assert result["valid"] is False


def test_professional_tone():
    result = validate_caption(
        Platform.LINKEDIN,
        "OMG this is amazing lol"
    )

    assert result["valid"] is False


def test_valid_caption():
    result = validate_caption(
        Platform.X,
        "Reliable backend engineering. #Tech"
    )

    assert result["valid"] is True


def test_generation():
    post = Post(
        title="Backend Engineering",
        content=(
            "Reliable systems prevent duplicates "
            "and recover safely after failures."
        )
    )

    variants = generate_all_variants(post)

    assert len(variants) == 3

    assert len({
        item["caption"]
        for item in variants
    }) == 3

    for item in variants:
        result = validate_caption(
            item["platform"],
            item["caption"]
        )

        assert result["valid"] is True


def test_campaign_generation(client):
    campaign_id = create_sample_campaign(client)

    response = client.post(
        f"/api/campaigns/{campaign_id}/generate"
    )

    assert response.status_code == 200

    variants = response.json()

    assert len(variants) == 3

    assert {
        v["platform"] for v in variants
    } == {
        "mastodon",
        "mock_x",
        "mock_linkedin"
    }

    assert all(
        v["status"] == "draft"
        for v in variants
    )


def test_duplicate_generation(client):
    campaign_id = create_sample_campaign(client)

    endpoint = (
        f"/api/campaigns/{campaign_id}/generate"
    )

    first = client.post(endpoint)
    second = client.post(endpoint)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


def test_invalid_edit_blocked(client):
    campaign_id = create_sample_campaign(client)

    variants = client.post(
        f"/api/campaigns/{campaign_id}/generate"
    ).json()

    variant = next(
        v for v in variants
        if v["platform"] == "mock_x"
    )

    endpoint = f"/api/variants/{variant['id']}"

    response = client.patch(
        endpoint,
        json={"caption": "a" * 281}
    )

    assert response.status_code == 422
    assert "Length rule" in response.json()["detail"][0]

    stored = client.get(endpoint).json()

    assert stored["caption"] == variant["caption"]


def test_valid_edit(client):
    campaign_id = create_sample_campaign(client)

    variants = client.post(
        f"/api/campaigns/{campaign_id}/generate"
    ).json()

    variant = variants[0]

    response = client.patch(
        f"/api/variants/{variant['id']}",
        json={
            "caption": "Reliable systems matter. #Tech"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "draft"

    assert response.json()["caption"] == (
        "Reliable systems matter. #Tech"
    )