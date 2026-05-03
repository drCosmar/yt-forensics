from __future__ import annotations

import hashlib
import json
from typing import Any, Dict



def _stable_json(data: Dict[str, Any]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)



def compute_event_hash(timestamp_utc: str, request: Dict[str, Any], response: Dict[str, Any], derived: Dict[str, Any], prev_hash: str) -> str:
    payload = {
        "timestamp_utc": timestamp_utc,
        "request": request,
        "response": response,
        "derived": derived,
        "prev_hash": prev_hash,
    }
    digest = hashlib.sha256(_stable_json(payload).encode("utf-8")).hexdigest()
    return digest
