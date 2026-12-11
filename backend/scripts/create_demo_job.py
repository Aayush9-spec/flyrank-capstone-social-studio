import argparse
from datetime import (
    datetime,
    timedelta,
    timezone
)

import httpx


def main():

    parser = argparse.ArgumentParser(
        description="Create an approved demo job."
    )

    parser.add_argument(
        "--platform",
        choices=[
            "mastodon",
            "mock_x",
            "mock_linkedin"
        ],
        default="mock_x"
    )

    parser.add_argument(
        "--delay",
        type=int,
        default=120
    )

    parser.add_argument(
        "--label",
        default="Scheduled publishing demonstration"
    )

    args = parser.parse_args()

    if args.delay < 10:
        raise SystemExit(
            "Delay must be at least 10 seconds."
        )

    with httpx.Client(
        base_url="http://127.0.0.1:8000",
        timeout=15
    ) as client:

        def post(path, payload=None):

            response = client.post(
                path,
                json=payload
            )

            response.raise_for_status()

            return response.json()

        source = post(
            "/api/posts",
            {
                "title": args.label,
                "content": (
                    "Educational Social Media Studio "
                    "capstone demonstration of durable "
                    "scheduling, human approval and "
                    "reliable publishing."
                )
            }
        )

        campaign = post(
            "/api/campaigns",
            {
                "post_id": source["id"]
            }
        )

        variants = post(
            f"/api/campaigns/{campaign['id']}/generate"
        )

        variant = next(
            item
            for item in variants
            if item["platform"] == args.platform
        )

        print("Platform:", args.platform)
        print("Variant ID:", variant["id"])
        print("Caption:", variant["caption"])

        confirmation = input(
            "Type APPROVE to approve and schedule: "
        )

        if confirmation != "APPROVE":
            raise SystemExit(
                "Scheduling cancelled."
            )

        post(
            f"/api/variants/{variant['id']}/approve"
        )

        scheduled_at = (
            datetime.now(timezone.utc)
            + timedelta(seconds=args.delay)
        ).isoformat()

        job = post(
            "/api/schedule",
            {
                "variant_id": variant["id"],
                "scheduled_at": scheduled_at
            }
        )

        print("\nScheduled job created.")
        print("Job ID:", job["id"])
        print("Adapter:", job["adapter_name"])
        print("Scheduled at:", job["scheduled_at"])
        print("Status:", job["status"])
        print("Idempotency key:", job["idempotency_key"])


if __name__ == "__main__":
    main()
