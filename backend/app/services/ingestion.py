
import asyncio
import ipaddress
import re
import socket

from urllib.parse import urlsplit

import httpx

from bs4 import BeautifulSoup

from app.models.entities import Post
from app.schemas.content import PostCreate


MAX_DOWNLOAD_BYTES = 2_000_000


class IngestionError(Exception):
    pass


async def validate_public_url(url: str):
    parsed = urlsplit(url)

    if parsed.scheme not in ("http", "https"):
        raise IngestionError(
            "Only HTTP and HTTPS URLs are allowed."
        )

    if parsed.username or parsed.password:
        raise IngestionError(
            "URL credentials are not allowed."
        )

    if not parsed.hostname:
        raise IngestionError("Invalid URL.")

    if parsed.port not in (None, 80, 443):
        raise IngestionError(
            "Only standard web ports are allowed."
        )

    try:
        addresses = await asyncio.wait_for(
            asyncio.get_running_loop().getaddrinfo(
                parsed.hostname,
                parsed.port or (
                    443 if parsed.scheme == "https" else 80
                ),
                type=socket.SOCK_STREAM
            ),
            timeout=5
        )
    except (OSError, TimeoutError) as exc:
        raise IngestionError(
            "Could not resolve the website."
        ) from exc

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise IngestionError(
                "Private and local network URLs are blocked."
            )


async def extract_blog(url: str):
    await validate_public_url(url)

    try:
        async with httpx.AsyncClient(
            timeout=10,
            follow_redirects=False,
            trust_env=False
        ) as client:

            async with client.stream(
                "GET",
                url,
                headers={
                    "User-Agent": "SocialMediaStudio/1.0"
                }
            ) as response:

                if 300 <= response.status_code < 400:
                    raise IngestionError(
                        "Redirects are blocked. Use the final URL."
                    )

                response.raise_for_status()

                content_type = response.headers.get(
                    "content-type", ""
                )

                if "text/html" not in content_type.lower():
                    raise IngestionError(
                        "The URL must return an HTML page."
                    )

                body = bytearray()

                async for chunk in response.aiter_bytes():
                    body.extend(chunk)

                    if len(body) > MAX_DOWNLOAD_BYTES:
                        raise IngestionError(
                            "The webpage exceeds the download limit."
                        )

    except httpx.HTTPError as exc:
        raise IngestionError(
            "Unable to retrieve the blog post."
        ) from exc

    soup = BeautifulSoup(bytes(body), "html.parser")

    for element in soup.select(
        "script, style, nav, footer, header, "
        "aside, noscript, iframe, form"
    ):
        element.decompose()

    heading = soup.find("h1") or soup.find("title")

    title = (
        heading.get_text(" ", strip=True)
        if heading
        else "Imported blog post"
    )

    article = (
        soup.find("article")
        or soup.find("main")
        or soup.body
        or soup
    )

    content = article.get_text("\n", strip=True)

    content = re.sub(
        r"\n{3,}",
        "\n\n",
        content
    )

    if len(content.strip()) < 20:
        raise IngestionError(
            "Not enough article content was extracted."
        )

    return title[:300], content[:100000]


async def ingest_post(data: PostCreate) -> Post:

    if data.url:
        title, content = await extract_blog(
            str(data.url)
        )

        return Post(
            title=data.title or title,
            content=content,
            source_url=str(data.url)
        )

    content = data.content.strip()

    first_line = content.splitlines()[0]

    title = (
        data.title
        or first_line.lstrip("# ").strip()
        or "Untitled post"
    )

    return Post(
        title=title[:300],
        content=content,
        source_url=None
    )
