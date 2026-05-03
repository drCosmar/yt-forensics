from __future__ import annotations

from typing import Any, Dict, Iterable, Iterator

from core.integrity.hasher import compute_event_hash

GENESIS_PREV_HASH = "0" * 64


def apply_hash_chain(events: Iterable[Dict[str, Any]]) -> Iterator[Dict[str, Any]]:
    prev_hash = GENESIS_PREV_HASH
    for event in events:
        event_hash = compute_event_hash(
            timestamp_utc=event["timestamp_utc"],
            request=event["request"],
            response=event["response"],
            derived=event["derived"],
            prev_hash=prev_hash,
        )
        event.setdefault("integrity", {})
        event["integrity"]["prev_hash"] = prev_hash
        event["integrity"]["event_hash"] = event_hash
        prev_hash = event_hash
        yield event
