#!/usr/bin/env bash

set -u

JOB_ID="${1:?Provide a job ID}"
API="http://127.0.0.1:8080/api"
EVIDENCE="docs/evidence/phase7"

mkdir -p "$EVIDENCE"

echo "Checking scheduled jobs..."

JOBS=$(curl -fsS "$API/jobs") || exit 1

printf '%s\n' "$JOBS" | python -c '
import json
import sys

jobs = json.load(sys.stdin)
job_id = int(sys.argv[1])

active = [
    job for job in jobs
    if job["status"] in (
        "pending", "processing", "retrying"
    )
]

assert len(active) == 1, "Expected exactly one active job."
assert active[0]["id"] == job_id
assert active[0]["status"] == "pending"
assert active[0]["adapter_name"] == "mastodon"

print("Preflight checks passed.")
' "$JOB_ID" || exit 1

docker compose stop worker || exit 1

echo "Starting controlled crash demonstration..."

DOCKER_PUBLISHER_ADAPTER=mastodon \
docker compose run --rm --no-deps worker \
    python backend/scripts/run_worker.py \
    --demo-crash-after-publish

EXIT_CODE=$?

echo "Crash-demo exit code: $EXIT_CODE"

if [ "$EXIT_CODE" -ne 91 ]; then
    echo "Unexpected exit code. Inspect job before retrying."
    exit 1
fi

echo "Capturing interrupted job state..."

curl --max-time 5 -fsS "$API/jobs/$JOB_ID" \
    | python -m json.tool \
    > "$EVIDENCE/probe-5-after-crash.json"

echo "Restarting normal worker immediately..."

DOCKER_PUBLISHER_ADAPTER=mastodon \
docker compose up -d --no-deps \
    --force-recreate worker || exit 1

echo "Normal worker restarted."
echo "Waiting for execution lease recovery..."

for ((i=0; i<36; i++)); do
    JOB_JSON=$(curl --max-time 5 -fsS "$API/jobs/$JOB_ID") || exit 1

    STATUS=$(printf '%s\n' "$JOB_JSON" | python -c '
import json, sys
print(json.load(sys.stdin)["status"])
')

    echo "$(date '+%H:%M:%S') Job #$JOB_ID: $STATUS"

    if [ "$STATUS" = "published" ]; then
        printf '%s\n' "$JOB_JSON" \
            | python -m json.tool \
            > "$EVIDENCE/probe-5-job.json"

        curl -fsS "$API/jobs/$JOB_ID/attempts" \
            | python -m json.tool \
            > "$EVIDENCE/probe-5-attempts.json"

        echo "Recovery completed successfully."
        exit 0
    fi

    if [[ "$STATUS" =~ ^(uncertain|failed|cancelled)$ ]]; then
        echo "Recovery did not complete. Do not republish."
        exit 1
    fi

    sleep 5
done

echo "Recovery polling timed out. Inspect worker logs."
exit 1
