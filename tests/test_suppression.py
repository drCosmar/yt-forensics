import unittest

from core.analysis.suppression import detect_suppression
from core.integrity.chain import apply_hash_chain


class SuppressionTests(unittest.TestCase):
    def test_detect_accepted_missing(self):
        events = [
            {
                "event_id": "a",
                "timestamp_utc": "2026-01-01T00:00:01Z",
                "request": {"method": "POST", "url": "https://www.youtube.com/youtubei/v1/comment/create", "body": ""},
                "response": {"status": 200, "body": '{"commentId":"CID12345"}'},
                "derived": {"endpoint_type": "comment_create", "comment_id": "CID12345"},
            },
            {
                "event_id": "b",
                "timestamp_utc": "2026-01-01T00:00:15Z",
                "request": {"method": "POST", "url": "https://www.youtube.com/youtubei/v1/next", "body": ""},
                "response": {"status": 200, "body": "{}"},
                "derived": {"endpoint_type": "comment_fetch", "comment_id": None},
            },
        ]
        out = detect_suppression(events)
        self.assertEqual(len(out["findings"]), 1)

    def test_hash_chain_populates_fields(self):
        events = [{"timestamp_utc": "2026-01-01T00:00:00Z", "request": {}, "response": {}, "derived": {}}]
        chained = list(apply_hash_chain(events))
        self.assertIn("event_hash", chained[0]["integrity"])
        self.assertIn("prev_hash", chained[0]["integrity"])


if __name__ == "__main__":
    unittest.main()
