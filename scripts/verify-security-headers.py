import os
from urllib.request import urlopen

BASE_URL = os.getenv(
    "STUDIO_BASE_URL",
    "http://127.0.0.1:8080",
).rstrip("/")

EXPECTED_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
}


def main():
    paths = [
        "/",
        "/index.html",
        "/api/health",
    ]

    passed = 0

    for path in paths:
        print("\nChecking:", path)

        with urlopen(
            BASE_URL + path,
            timeout=10,
        ) as response:

            if response.status != 200:
                raise RuntimeError(
                    f"Unexpected status: {response.status}"
                )

            for name, expected in EXPECTED_HEADERS.items():
                actual = response.headers.get(name)

                if actual != expected:
                    raise RuntimeError(
                        f"{path}: {name}: "
                        f"expected {expected}, "
                        f"received {actual}"
                    )

                print("PASS:", name, "=", actual)
                passed += 1

    print("\n" + "=" * 55)
    print(f"PASSED: {passed}/9 security header checks")
    print("ALL SECURITY HEADER CHECKS PASSED")
    print("=" * 55)


if __name__ == "__main__":
    main()
