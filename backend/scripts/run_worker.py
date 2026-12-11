import argparse
import asyncio
import logging

from app.workers.publisher_worker import (
    run_worker
)


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Social Media Studio "
            "persistent publishing worker"
        )
    )

    parser.add_argument(
        "--demo-crash-after-publish",
        action="store_true"
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s "
            "%(levelname)s "
            "%(message)s"
        )
    )

    if args.demo_crash_after_publish:

        print(
            "WARNING: Controlled crash "
            "demonstration mode."
        )

        confirmation = input(
            "Type CRASH to continue: "
        )

        if confirmation != "CRASH":
            raise SystemExit(
                "Demonstration cancelled."
            )

    try:

        asyncio.run(
            run_worker(
                crash_after_publish=(
                    args.demo_crash_after_publish
                )
            )
        )

    except KeyboardInterrupt:

        print(
            "\nPublishing worker stopped."
        )


if __name__ == "__main__":
    main()
