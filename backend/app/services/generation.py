
import re

from app.models.entities import Post, Platform

from app.services.validation import (
    PROFILES,
    validate_caption
)


class GenerationError(Exception):
    pass


def clean_content(content: str) -> str:

    content = re.sub(
        r"!\[[^\]]*\]\([^)]*\)",
        "",
        content
    )

    content = re.sub(
        r"\[([^\]]+)\]\([^)]*\)",
        r"\1",
        content
    )

    content = re.sub(
        r"(?m)^#{1,6}\s+",
        "",
        content
    )

    content = re.sub(
        r"[`*_]",
        "",
        content
    )

    return re.sub(r"\s+", " ", content).strip()


def truncate_text(text: str, limit: int) -> str:

    if limit <= 0:
        return ""

    if len(text) <= limit:
        return text

    shortened = text[:max(0, limit - 1)]

    if " " in shortened:
        shortened = shortened.rsplit(" ", 1)[0]

    return shortened.rstrip() + "…"


def generate_caption(
    post: Post,
    platform: Platform
) -> str:

    profile = PROFILES[platform]

    title = clean_content(post.title)
    content = clean_content(post.content)

    # Avoid repeating the article title.
    if content.startswith(title):
        content = content[len(title):].strip(" :-")

    if not content:
        content = title

    title = truncate_text(title, 80)

    if platform == Platform.MASTODON:
        prefix = f"New article: {title}\n\n"
        suffix = "\n\nWhat are your thoughts? #Blog"

    elif platform == Platform.X:
        prefix = f"{title}: "
        suffix = "\n\n#Blog"

    elif platform == Platform.LINKEDIN:
        prefix = (
            f"Article spotlight: {title}\n\n"
            "Key insights:\n"
        )
        suffix = (
            "\n\nWhat is your perspective on this topic?"
            "\n\n#Learning #Insights"
        )

    else:
        raise GenerationError(
            "Unsupported platform."
        )

    available_length = (
        profile.max_length
        - len(prefix)
        - len(suffix)
    )

    summary = truncate_text(
        content,
        available_length
    )

    caption = prefix + summary + suffix

    result = validate_caption(
        platform,
        caption
    )

    if not result["valid"]:
        raise GenerationError(
            "; ".join(result["errors"])
        )

    return caption


def generate_all_variants(post: Post):

    return [
        {
            "platform": platform,
            "caption": generate_caption(
                post,
                platform
            )
        }
        for platform in Platform
    ]
