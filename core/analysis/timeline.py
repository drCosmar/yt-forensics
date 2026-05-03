from __future__ import annotations

from typing import Any, Dict, List



def render_timeline(events: List[Dict[str, Any]]) -> str:
    lines = []
    for e in events:
        ts = e["timestamp_utc"].split("T")[-1].replace("Z", "")
        endpoint = e["derived"].get("endpoint_type", "other")
        status = e["response"].get("status")
        cid = e["derived"].get("comment_id")
        extra = f" comment_id={cid}" if cid else ""
        lines.append(f"[{ts}] {endpoint} -> HTTP {status}{extra}")
    return "\n".join(lines)
