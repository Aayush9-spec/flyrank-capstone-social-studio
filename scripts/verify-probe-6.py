import json
from pathlib import Path

root = Path("docs/evidence/phase7")


def load(name):
    return json.loads((root / name).read_text())


publishers_before = load(
    "probe-6-publishers-before.json"
)

publishers_after = load(
    "probe-6-publishers-after.json"
)

before = load("probe-6-before-publish.json")
job = load("probe-6-job.json")
attempts = load("probe-6-attempts.json")

mock_before = load(
    "probe-6-mock-posts-before.json"
)

mock_after = load(
    "probe-6-mock-posts-after.json"
)

mock_post = load(
    "probe-6-mock-publication.json"
)

real_config = next(
    p for p in publishers_before
    if p["platform"] == "mastodon"
)

mock_config = next(
    p for p in publishers_after
    if p["platform"] == "mastodon"
)

assert real_config["adapter"] == "mastodon"
assert mock_config["adapter"] == "mock"

print("PASS: Real-to-mock adapter switch")

assert before["id"] == job["id"]
assert before["adapter_name"] == "mock"
assert before["status"] in ("pending", "processing", "published")

if before["status"] == "pending":
    print("PASS: Initial pending state verified")
else:
    print(
        "WARNING: Initial evidence captured with status:",
        before["status"]
    )
    print("Pending-state snapshot was not captured.")
assert job["status"] == "published"
assert job["adapter_name"] == "mock"
assert job["retry_count"] == 0

print("PASS: Scheduled mock publishing")

assert len(attempts) == 1
assert attempts[0]["job_id"] == job["id"]
assert attempts[0]["result"] == "success"
assert attempts[0]["error"] is None

print("PASS: One successful publishing attempt")

assert mock_post["platform"] == "mastodon"

assert (
    before["idempotency_key"]
    == job["idempotency_key"]
    == mock_post["idempotency_key"]
)

print("PASS: Idempotency key consistency")

assert mock_post["caption"] == job["caption_snapshot"]

print("PASS: Approved caption preserved")

assert job["external_id"] == (
    f"mastodon-{mock_post['id']}"
)

assert job["live_url"] == (
    f"/api/mock-posts/{mock_post['id']}"
)

print("PASS: Local mock publication reference")

before_ids = {p["id"] for p in mock_before}

assert mock_post["id"] not in before_ids

matching = [
    p for p in mock_after
    if p["idempotency_key"]
    == job["idempotency_key"]
]

assert len(matching) == 1

print("PASS: Exactly one new matching mock record")

before_commit = (
    root / "probe-6-before-commit.txt"
).read_text().strip()

after_commit = (
    root / "probe-6-after-commit.txt"
).read_text().strip()

assert before_commit == after_commit

before_diff = (
    root / "probe-6-before-code.diff"
).read_bytes()

after_diff = (
    root / "probe-6-after-code.diff"
).read_bytes()

assert before_diff == after_diff

print("PASS: Application code comparison unchanged")

print()
print("=" * 55)
print("PROBE 6 FUNCTIONAL CHECKS PASSED")
print("=" * 55)
print("Job ID:", job["id"])
print("Adapter:", job["adapter_name"])
print("Status:", job["status"])
print("External ID:", job["external_id"])
print("Mock URL:", job["live_url"])
print()
print("Manually confirm no external Mastodon post exists.")
