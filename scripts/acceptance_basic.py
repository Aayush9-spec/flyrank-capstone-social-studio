import json
import os
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE_URL = os.getenv(
    "STUDIO_API_URL",
    "http://127.0.0.1:8080/api",
)


def request(path, method="GET", data=None):
    body = (
        json.dumps(data).encode()
        if data is not None
        else None
    )

    req = Request(
        BASE_URL + path,
        data=body,
        method=method,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urlopen(req, timeout=30) as response:
            return response.status, json.load(response)

    except HTTPError as error:
        return error.code, json.load(error)


def main():
    stamp = datetime.now(timezone.utc).isoformat()

    status, post = request(
        "/posts",
        "POST",
        {
            "title": f"Acceptance Probe {stamp}",
            "content": (
                "Reliable software systems combine human "
                "review, durable scheduling and safe retries. "
                "Idempotency prevents duplicate publications."
            ),
        },
    )

    assert status == 201, post

    status, campaign = request(
        "/campaigns",
        "POST",
        {"post_id": post["id"]},
    )

    assert status == 201, campaign

    status, variants = request(
        f"/campaigns/{campaign['id']}/generate",
        "POST",
    )

    assert status == 200, variants

    expected = {
        "mastodon",
        "mock_x",
        "mock_linkedin",
    }

    assert {v["platform"] for v in variants} == expected

    for variant in variants:
        status, result = request(
            "/validate",
            "POST",
            {
                "platform": variant["platform"],
                "caption": variant["caption"],
            },
        )

        assert status == 200, result
        assert result["valid"], result

        print(
            "Validated:",
            variant["platform"],
            result["character_count"],
            "characters",
        )

    print("PROBE 1 PASS")

    x_variant = next(
        v for v in variants
        if v["platform"] == "mock_x"
    )

    status, result = request(
        f"/variants/{x_variant['id']}",
        "PATCH",
        {"caption": "A" * 281},
    )

    print("Invalid caption HTTP status:", status)
    print(json.dumps(result, indent=2))

    assert status == 422, result
    assert "Length rule" in str(result), result

    status, unchanged = request(
        f"/variants/{x_variant['id']}"
    )

    assert status == 200
    assert unchanged["caption"] == x_variant["caption"]
    assert unchanged["status"] == "draft"

    print("PROBE 2 PASS")

    scheduled_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=2)
    ).isoformat()

    status, result = request(
        "/schedule",
        "POST",
        {
            "variant_id": x_variant["id"],
            "scheduled_at": scheduled_at,
        },
    )

    print("Unapproved schedule HTTP status:", status)
    print(json.dumps(result, indent=2))

    assert 400 <= status < 500, result
    assert "approved" in str(result).lower(), result

    print("PROBE 3 PASS")

    print("Campaign ID:", campaign["id"])
    print("Variant ID:", x_variant["id"])
    print("ALL BASIC ACCEPTANCE PROBES PASSED")


if __name__ == "__main__":
    main()
