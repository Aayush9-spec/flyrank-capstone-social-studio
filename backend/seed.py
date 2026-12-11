from sqlalchemy import select

from app.database import SessionLocal

from app.models.entities import (
    Post,
    Campaign,
    Variant,
    VariantStatus
)

from app.services.generation import generate_all_variants


def seed():
    with SessionLocal() as db:

        title = "Reliable Backend Engineering"

        post = db.scalar(
            select(Post).where(
                Post.title == title
            )
        )

        if post is None:
            post = Post(
                title=title,
                content=(
                    "Idempotency prevents duplicate posts. "
                    "Durable scheduling ensures reliable "
                    "background jobs. Constraint validation "
                    "improves content quality."
                )
            )

            db.add(post)
            db.flush()

        campaign = db.scalar(
            select(Campaign).where(
                Campaign.post_id == post.id
            )
        )

        if campaign is None:
            campaign = Campaign(
                post_id=post.id
            )

            db.add(campaign)
            db.flush()

        existing = db.scalars(
            select(Variant).where(
                Variant.campaign_id == campaign.id
            )
        ).all()

        existing_platforms = {
            variant.platform for variant in existing
        }

        for item in generate_all_variants(post):
            if item["platform"] not in existing_platforms:
                db.add(
                    Variant(
                        campaign_id=campaign.id,
                        platform=item["platform"],
                        caption=item["caption"],
                        status=VariantStatus.DRAFT
                    )
                )

        db.commit()

        print(f"Post ID: {post.id}")
        print(f"Campaign ID: {campaign.id}")
        print("Sample data is ready.")


if __name__ == "__main__":
    seed()
