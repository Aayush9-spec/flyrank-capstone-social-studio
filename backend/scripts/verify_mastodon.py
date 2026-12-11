import asyncio

import httpx

from app.config import settings
from app.adapters.factory import get_publisher


async def main():

    publisher = get_publisher("mastodon")

    headers = {
        "Authorization": (
            f"Bearer {publisher.access_token}"
        )
    }

    try:
        async with httpx.AsyncClient(
            timeout=publisher.timeout,
            follow_redirects=False,
            trust_env=False
        ) as client:

            response = await client.get(
                f"{publisher.base_url}"
                "/api/v1/accounts/verify_credentials",
                headers=headers
            )

    except httpx.RequestError:
        raise SystemExit(
            "Could not connect to Mastodon."
        )

    if response.status_code != 200:
        raise SystemExit(
            f"Verification failed: HTTP "
            f"{response.status_code}"
        )

    account = response.json()

    print("Mastodon connection successful.")
    print("Account ID:", account.get("id"))
    print("Username:", account.get("username"))
    print("Profile:", account.get("url"))


if __name__ == "__main__":
    asyncio.run(main())
