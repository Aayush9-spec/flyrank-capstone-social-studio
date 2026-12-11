from datetime import datetime, timedelta, timezone

from test_content import client, create_sample_campaign


def create_variant(client):
    campaign_id = create_sample_campaign(client)

    response = client.post(
        f"/api/campaigns/{campaign_id}/generate"
    )

    assert response.status_code == 200

    return next(
        variant
        for variant in response.json()
        if variant["platform"] == "mock_x"
    )


def test_review_queue(client):
    variant = create_variant(client)

    response = client.get("/api/review/queue")

    assert response.status_code == 200
    assert any(
        item["id"] == variant["id"]
        for item in response.json()
    )


def test_approve_variant(client):
    variant = create_variant(client)

    response = client.post(
        f"/api/variants/{variant['id']}/approve"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "approved"


def test_reject_variant(client):
    variant = create_variant(client)

    response = client.post(
        f"/api/variants/{variant['id']}/reject"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "rejected"


def test_approve_missing_variant(client):
    response = client.post(
        "/api/variants/999/approve"
    )

    assert response.status_code == 404


def test_reject_missing_variant(client):
    response = client.post(
        "/api/variants/999/reject"
    )

    assert response.status_code == 404


def test_duplicate_approval(client):
    variant = create_variant(client)

    endpoint = (
        f"/api/variants/{variant['id']}/approve"
    )

    first = client.post(endpoint)
    second = client.post(endpoint)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


def test_rejected_variant_requires_edit(client):
    variant = create_variant(client)
    variant_id = variant["id"]

    response = client.post(
        f"/api/variants/{variant_id}/reject"
    )

    assert response.status_code == 200

    response = client.post(
        f"/api/variants/{variant_id}/approve"
    )

    assert response.status_code == 409


def test_edit_rejected_variant(client):
    variant = create_variant(client)
    variant_id = variant["id"]

    response = client.post(
        f"/api/variants/{variant_id}/reject"
    )

    assert response.status_code == 200

    response = client.patch(
        f"/api/variants/{variant_id}",
        json={
            "caption": "Updated backend article. #Tech"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "draft"


def test_edit_approved_variant_resets_status(client):
    variant = create_variant(client)
    variant_id = variant["id"]

    response = client.post(
        f"/api/variants/{variant_id}/approve"
    )

    assert response.status_code == 200

    response = client.patch(
        f"/api/variants/{variant_id}",
        json={
            "caption": "Updated backend content. #Tech"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "draft"


def test_approved_variant_removed_from_queue(client):
    variant = create_variant(client)

    response = client.post(
        f"/api/variants/{variant['id']}/approve"
    )

    assert response.status_code == 200

    response = client.get("/api/review/queue")

    assert response.status_code == 200
    assert all(
        item["id"] != variant["id"]
        for item in response.json()
    )


def test_scheduled_variant_cannot_be_edited(client):
    variant = create_variant(client)
    variant_id = variant["id"]

    response = client.post(
        f"/api/variants/{variant_id}/approve"
    )

    assert response.status_code == 200

    scheduled_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    ).isoformat()

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant_id,
            "scheduled_at": scheduled_at
        }
    )

    assert response.status_code == 201

    response = client.patch(
        f"/api/variants/{variant_id}",
        json={
            "caption": "New caption. #Tech"
        }
    )

    assert response.status_code == 409


def test_scheduled_variant_cannot_be_rejected(client):
    variant = create_variant(client)
    variant_id = variant["id"]

    response = client.post(
        f"/api/variants/{variant_id}/approve"
    )

    assert response.status_code == 200

    scheduled_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    ).isoformat()

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant_id,
            "scheduled_at": scheduled_at
        }
    )

    assert response.status_code == 201

    response = client.post(
        f"/api/variants/{variant_id}/reject"
    )

    assert response.status_code == 409
