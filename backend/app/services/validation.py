
import re

from dataclasses import dataclass

from app.models.entities import Platform


@dataclass(frozen=True)
class ConstraintProfile:
    max_length: int
    max_hashtags: int
    tone: str


PROFILES = {
    Platform.MASTODON: ConstraintProfile(
        max_length=500,
        max_hashtags=5,
        tone="conversational"
    ),

    Platform.X: ConstraintProfile(
        max_length=280,
        max_hashtags=2,
        tone="concise"
    ),

    Platform.LINKEDIN: ConstraintProfile(
        max_length=1500,
        max_hashtags=3,
        tone="professional"
    )
}


HASHTAG_PATTERN = r"(?<!\w)#[\w]+"


def validate_caption(
    platform: Platform,
    caption: str
) -> dict:

    profile = PROFILES[platform]
    errors = []

    character_count = len(caption)

    hashtags = re.findall(
        HASHTAG_PATTERN,
        caption
    )

    hashtag_count = len(hashtags)

    if not caption.strip():
        errors.append("Caption cannot be empty.")

    if character_count > profile.max_length:
        errors.append(
            f"Length rule violated: maximum "
            f"{profile.max_length} characters; "
            f"received {character_count}."
        )

    if hashtag_count > profile.max_hashtags:
        errors.append(
            f"Hashtag rule violated: maximum "
            f"{profile.max_hashtags}; "
            f"received {hashtag_count}."
        )

    # Deterministic tone rules

    if re.search(r"[!?]{3,}", caption):
        errors.append(
            "Tone rule violated: excessive punctuation."
        )

    if platform == Platform.X:

        paragraphs = [
            p for p in caption.split("\n\n")
            if p.strip()
        ]

        if len(paragraphs) > 2:
            errors.append(
                "Concise tone rule violated: "
                "use at most two paragraphs."
            )

    if platform == Platform.MASTODON:

        if re.search(
            r"\b(buy now|act now|limited offer)\b",
            caption,
            re.IGNORECASE
        ):
            errors.append(
                "Conversational tone rule violated: "
                "aggressive sales language."
            )

    if platform == Platform.LINKEDIN:

        if re.search(
            r"\b(lol|lmao|bruh|wtf|omg)\b",
            caption,
            re.IGNORECASE
        ):
            errors.append(
                "Professional tone rule violated: "
                "informal slang is not permitted."
            )

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "character_count": character_count,
        "hashtag_count": hashtag_count
    }
