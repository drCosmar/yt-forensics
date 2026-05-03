from __future__ import annotations

import json
from typing import Any, Dict, List


COMMENT_CREATE_HINTS = ("/youtubei/v1/comment/create", "comment/create")
COMMENT_FETCH_HINTS = ("/youtubei/v1/next", "comment", "thread")



def classify_endpoint(url: str, method: str) -> str:
    u = (url or "").lower()
    m = (method or "").upper()
    if m == "POST" and any(h in u for h in COMMENT_CREATE_HINTS):
        return "comment_create"
    if any(h in u for h in COMMENT_FETCH_HINTS):
        return "comment_fetch"
    return "other"



def extract_comment_id(text: str) -> str | None:
    if not text:
        return None
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        return None

    stack = [obj]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            for k, v in cur.items():
                lk = k.lower()
                if lk in ("commentid", "comment_id", "id") and isinstance(v, str) and len(v) > 5:
                    return v
                stack.append(v)
        elif isinstance(cur, list):
            stack.extend(cur)
    return None


def derive_fields(event: Dict[str, Any]) -> Dict[str, Any]:
    endpoint_type = classify_endpoint(event["request"]["url"], event["request"]["method"])
    comment_id = extract_comment_id(event["response"].get("body", "")) or extract_comment_id(event["request"].get("body", ""))
    video_id = None
    return {
        "endpoint_type": endpoint_type,
        "comment_id": comment_id,
        "video_id": video_id,
    }


def detect_suppression(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    findings = []
    for i, e in enumerate(events):
        if e["derived"]["endpoint_type"] != "comment_create":
            continue
        if e["response"].get("status") != 200:
            continue
        cid = e["derived"].get("comment_id")
        if not cid:
            continue

        fetch_events = 0
        seen = False
        last_checked = e["timestamp_utc"]
        for f in events[i + 1 :]:
            if f["derived"]["endpoint_type"] == "comment_fetch":
                fetch_events += 1
                last_checked = f["timestamp_utc"]
                body = f["response"].get("body", "") or ""
                if cid in body:
                    seen = True
                    break

        if fetch_events > 0 and not seen:
            findings.append(
                {
                    "type": "suppression_suspected",
                    "comment_id": cid,
                    "created_at": e["timestamp_utc"],
                    "last_checked": last_checked,
                    "evidence": {
                        "creation_event": e["event_id"],
                        "fetch_events_checked": fetch_events,
                    },
                }
            )
    return {"findings": findings}
