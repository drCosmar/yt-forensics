from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, Iterator



def parse_har(path: str) -> Iterator[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    entries = data.get("log", {}).get("entries", [])
    for idx, e in enumerate(entries, start=1):
        req = e.get("request", {})
        resp = e.get("response", {})
        started = e.get("startedDateTime")
        if started:
            ts = datetime.fromisoformat(started.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        else:
            ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

        yield {
            "timestamp_utc": ts,
            "source": "har",
            "sequence": idx,
            "request": {
                "method": req.get("method", ""),
                "url": req.get("url", ""),
                "headers": {h.get("name", ""): h.get("value", "") for h in req.get("headers", [])},
                "body": req.get("postData", {}).get("text", ""),
            },
            "response": {
                "status": resp.get("status", 0),
                "headers": {h.get("name", ""): h.get("value", "") for h in resp.get("headers", [])},
                "body": resp.get("content", {}).get("text", ""),
            },
        }
