from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, Iterator



def parse_mitm_jsonl(path: str) -> Iterator[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            ts_raw = row.get("timestamp") or row.get("startedDateTime")
            if ts_raw:
                ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
            else:
                ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

            req = row.get("request", {})
            resp = row.get("response", {})
            yield {
                "timestamp_utc": ts,
                "source": "proxy",
                "sequence": idx,
                "request": {
                    "method": req.get("method", ""),
                    "url": req.get("url", ""),
                    "headers": req.get("headers", {}),
                    "body": req.get("body", ""),
                },
                "response": {
                    "status": resp.get("status", 0),
                    "headers": resp.get("headers", {}),
                    "body": resp.get("body", ""),
                },
            }
