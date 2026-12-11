import argparse
import asyncio
import hashlib

from app.database import SessionLocal

from app.models.entities import (
    Variant,
    VariantStatus
)

from app.adapters.factory import (
    get_configured_publisher
)

from app.adapters.errors import PublisherError

from app.services.validation import validate_caption


async def main():

    parser = argparse.ArgumentParser(
        description="Controlled publisher smoke test"
    )

    parser.add_argument(
        "--variant-id",
        type=int,
        required=True
    )

    parser.add_argument(
        "--confirm",
        action="store_true"
    )

    args = parser.parse_args()

    if not args.confirm:
        raise SystemExit(
            "Publishing requires --confirm."
        )

    with SessionLocal() as db:

        variant = db.get(
            Variant,
            args.variant_id
        )

        if variant is None:
            raise SystemExit("Variant not found.")

        if variant.status != VariantStatus.APPROVED:
            raise SystemExit(
                "Only approved variants may be published."
            )

        result = validate_caption(
            variant.platform,
            variant.caption
        )

        if not result["valid"]:
            raise SystemExit(
                f"Validation failed: {result['errors']}"
            )

        platform = variant.platform.value
        caption = variant.caption
        variant_id = variant.id

    publisher = get_configured_publisher(platform)

    raw_key = (
        f"phase4-smoke:{variant_id}:"
        f"{type(publisher).__name__}:{caption}"
    )

    key = hashlib.sha256(
        raw_key.encode("utf-8")
    ).hexdigest()

    print("Platform:", platform)
    print("Adapter:", type(publisher).__name__)
    print("Caption:", caption)
    print("Idempotency key:", key)

    confirmation = input(
        "Type PUBLISH to continue: "
    )

    if confirmation != "PUBLISH":
        raise SystemExit("Publishing cancelled.")

    try:
        result = await publisher.publish(
            text=caption,
            target=platform,
            idempotency_key=key
        )

    except PublisherError as exc:
        print("Publishing error:", type(exc).__name__)
        print("Message:", str(exc))
        raise SystemExit(1)

    print("Publishing successful.")
    print("External ID:", result.external_id)
    print("Live URL:", result.live_url)


if __name__ == "__main__":
    asyncio.run(main())
