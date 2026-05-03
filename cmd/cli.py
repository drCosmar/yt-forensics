from __future__ import annotations

import argparse
import json

from core.analysis.suppression import derive_fields, detect_suppression
from core.analysis.timeline import render_timeline
from core.ingest.har_parser import parse_har
from core.ingest.mitm_parser import parse_mitm_jsonl
from core.integrity.chain import apply_hash_chain
from core.normalize.canonical_event import new_event_id
from core.storage.jsonl_store import append_jsonl, read_jsonl


def cmd_ingest(args: argparse.Namespace) -> None:
    if args.kind == "har":
        events = list(parse_har(args.input))
    else:
        events = list(parse_mitm_jsonl(args.input))
    append_jsonl(args.out, events)
    print(f"ingested {len(events)} events -> {args.out}")


def cmd_normalize(args: argparse.Namespace) -> None:
    raw_events = list(read_jsonl(args.input))
    normalized = []
    for idx, e in enumerate(raw_events, start=1):
        event = {
            "event_id": new_event_id(),
            "timestamp_utc": e["timestamp_utc"],
            "source": e["source"],
            "sequence": idx,
            "request": e["request"],
            "response": e["response"],
            "derived": derive_fields(e),
            "integrity": {},
        }
        normalized.append(event)
    chained = list(apply_hash_chain(normalized))
    append_jsonl(args.out, chained)
    print(f"normalized {len(chained)} events -> {args.out}")


def cmd_analyze(args: argparse.Namespace) -> None:
    events = list(read_jsonl(args.input))
    report = detect_suppression(events)
    with open(args.report, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"report written -> {args.report}")


def cmd_timeline(args: argparse.Namespace) -> None:
    events = list(read_jsonl(args.input))
    print(render_timeline(events))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="yt-forensics")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest")
    ingest_sub = ingest.add_subparsers(dest="kind", required=True)
    for kind in ("har", "mitm"):
        p = ingest_sub.add_parser(kind)
        p.add_argument("input")
        p.add_argument("--out", required=True)
        p.set_defaults(func=cmd_ingest)

    n = sub.add_parser("normalize")
    n.add_argument("input")
    n.add_argument("--out", required=True)
    n.set_defaults(func=cmd_normalize)

    a = sub.add_parser("analyze")
    a.add_argument("input")
    a.add_argument("--report", required=True)
    a.set_defaults(func=cmd_analyze)

    t = sub.add_parser("timeline")
    t.add_argument("input")
    t.set_defaults(func=cmd_timeline)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
