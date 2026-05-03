# Methodology

## What is captured
- HTTP request and response metadata and bodies from provided HAR/mitm logs.
- Deterministic derived fields (endpoint classification and discovered IDs).
- Integrity fields (`prev_hash`, `event_hash`) for each canonical event.

## What is not captured
- No direct server-side moderation state.
- No browser rendering behavior beyond what is present in the input logs.
- No active network interception or automation.

## Limitations
- Conclusions are limited to observed client/server artifacts.
- Missing IDs may result from pagination, delayed propagation, or partial captures.
- Tool only processes supplied evidence files and cannot infer omitted traffic.
