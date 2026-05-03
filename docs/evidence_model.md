# Evidence Model

## Raw evidence separation
Raw input files are treated as immutable source evidence. The pipeline writes derived JSONL outputs separately.

## Canonical event hashing
Each canonical event stores:
- `prev_hash`: previous event hash in sequence (or genesis hash)
- `event_hash`: SHA-256 over timestamp, request, response, derived fields, and `prev_hash`

## Tamper evidence
Any mutation of historical event data changes downstream hash values, making post-hoc edits detectable during verification.

## Append-only storage
JSONL outputs are written by appending lines; no in-place rewrites of prior entries are performed by the tool.
