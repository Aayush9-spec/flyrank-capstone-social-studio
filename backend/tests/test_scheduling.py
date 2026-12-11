from datetime import datetime, timedelta, timezone

from test_content import client
from test_review import create_variant


def future_time():
    return (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    ).isoformat()


def approve(client, variant_id):
    response = client.post(
        f"/api/variants/{variant_id}/approve"
    )

    assert response.status_code == 200


def test_unapproved_variant_cannot_be_scheduled(client):
    variant = create_variant(client)

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": future_time()
        }
    )

    assert response.status_code == 409
    assert "Only approved variants" in (
        response.json()["detail"]
    )

    jobs = client.get("/api/jobs").json()

    assert jobs == []


def test_rejected_variant_cannot_be_scheduled(client):
    variant = create_variant(client)

    response = client.post(
        f"/api/variants/{variant['id']}/reject"
    )

    assert response.status_code == 200

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": future_time()
        }
    )

    assert response.status_code == 409


def test_approved_variant_can_be_scheduled(client):
    variant = create_variant(client)

    approve(client, variant["id"])

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": future_time()
        }
    )

    assert response.status_code == 201

    job = response.json()

    assert job["variant_id"] == variant["id"]
    assert job["status"] == "pending"
    assert job["adapter_name"] == "mock_x"
    assert job["retry_count"] == 0
    assert len(job["idempotency_key"]) == 64


def test_duplicate_scheduling_returns_same_job(client):
    variant = create_variant(client)

    approve(client, variant["id"])

    payload = {
        "variant_id": variant["id"],
        "scheduled_at": future_time()
    }

    first = client.post(
        "/api/schedule",
        json=payload
    )

    second = client.post(
        "/api/schedule",
        json=payload
    )

    assert first.status_code == 201
    assert second.status_code == 201

    assert first.json()["id"] == second.json()["id"]

    assert (
        first.json()["idempotency_key"]
        == second.json()["idempotency_key"]
    )

    jobs = client.get("/api/jobs").json()

    assert len(jobs) == 1


def test_schedule_in_past_is_blocked(client):
    variant = create_variant(client)

    approve(client, variant["id"])

    past_time = (
        datetime.now(timezone.utc)
        - timedelta(minutes=10)
    ).isoformat()

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": past_time
        }
    )

    assert response.status_code == 422


def test_schedule_without_timezone_is_blocked(client):
    variant = create_variant(client)

    approve(client, variant["id"])

    naive_time = (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    ).replace(tzinfo=None).isoformat()

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": naive_time
        }
    )

    assert response.status_code == 422


def test_schedule_missing_variant(client):
    response = client.post(
        "/api/schedule",
        json={
            "variant_id": 999,
            "scheduled_at": future_time()
        }
    )

    assert response.status_code == 404


def test_caption_snapshot(client):
    variant = create_variant(client)

    approve(client, variant["id"])

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": future_time()
        }
    )

    assert response.status_code == 201

    assert (
        response.json()["caption_snapshot"]
        == variant["caption"]
    )


def test_get_scheduled_job(client):
    variant = create_variant(client)

    approve(client, variant["id"])

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": future_time()
        }
    )

    assert response.status_code == 201

    job_id = response.json()["id"]

    response = client.get(
        f"/api/jobs/{job_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == job_id


def test_get_missing_job(client):
    response = client.get("/api/jobs/999")

    assert response.status_code == 404


def test_edit_removes_scheduling_authorization(client):
    variant = create_variant(client)
    variant_id = variant["id"]

    approve(client, variant_id)

    response = client.patch(
        f"/api/variants/{variant_id}",
        json={
            "caption": "Edited article. #Tech"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "draft"

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant_id,
            "scheduled_at": future_time()
        }
    )

    assert response.status_code == 409


def test_equivalent_timezones_same_job(client):
    variant = create_variant(client)

    approve(client, variant["id"])

    utc_time = (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    )

    ist = timezone(
        timedelta(hours=5, minutes=30)
    )

    first = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": utc_time.isoformat()
        }
    )

    second = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": (
                utc_time.astimezone(ist).isoformat()
            )
        }
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] == second.json()["id"]
