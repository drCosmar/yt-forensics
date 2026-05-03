from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional
import uuid


@dataclass(frozen=True)
class CanonicalEvent:
    event_id: str
    timestamp_utc: str
    source: str
    sequence: int
    request: Dict[str, Any]
    response: Dict[str, Any]
    derived: Dict[str, Any]
    integrity: Dict[str, str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self.event_id,
            "timestamp_utc": self.timestamp_utc,
            "source": self.source,
            "sequence": self.sequence,
            "request": self.request,
            "response": self.response,
            "derived": self.derived,
            "integrity": self.integrity,
        }


def iso_utc(timestamp: Optional[str] = None) -> str:
    if timestamp:
        try:
            dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            dt = datetime.now(timezone.utc)
    else:
        dt = datetime.now(timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def new_event_id() -> str:
    return str(uuid.uuid4())
