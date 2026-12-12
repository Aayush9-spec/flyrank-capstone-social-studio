# Gitleaks Security Audit

## Initial Scan

- Git history findings: 9
- Tracked file findings: 9
- Detection rule: generic-api-key

## Investigation

All nine historical findings were reviewed.

The findings corresponded to SHA-256 publishing
idempotency identifiers stored in acceptance evidence.

These identifiers are used for duplicate prevention
and are not authentication credentials.

## Remediation

A narrowly scoped Gitleaks allowlist was introduced.

The allowlist is restricted to the reviewed evidence
files, generic-api-key rule and idempotency_key fields.

Default secret detection rules remain enabled.

No historical acceptance evidence was modified.

## Final Verification

- Git history scan: No leaks found
- Tracked file scan: No leaks found
- Synthetic credential detection: Successful

## Supporting Reports

- gitleaks-history.txt
- gitleaks-files.txt

## Environment Protection

Private environment files are excluded from Git.

The root environment file and its backup have
restricted file permissions.

Additional local Python virtual environments are
excluded from Git and Docker build contexts.
