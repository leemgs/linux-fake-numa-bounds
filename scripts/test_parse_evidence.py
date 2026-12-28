#!/usr/bin/env python3
"""Regression tests for scripts/parse_evidence.py (python3 -m unittest discover -s scripts)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse_evidence as pe  # noqa: E402

IMAGE = "numa-64bit-success-node-4.jpg"


class RecordedScreenshotHash(unittest.TestCase):
    def test_committed_transcript_has_hash(self):
        h = pe.recorded_screenshot_hash(IMAGE, pe.OUT / "screenshot_transcripts.md")
        self.assertIsNotNone(h)
        self.assertEqual(len(h), 64)

    def test_hash_is_taken_from_matching_section_only(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.md"
            p.write_text(
                "## 1. `other.jpg`\n\n- SHA-256: `" + "a" * 64 + "`\n\n"
                "## 2. `" + IMAGE + "`\n\n- SHA-256: `" + "b" * 64 + "`\n",
                encoding="utf-8",
            )
            self.assertEqual(pe.recorded_screenshot_hash(IMAGE, p), "b" * 64)
            self.assertIsNone(pe.recorded_screenshot_hash("missing.jpg", p))

    def test_missing_transcript(self):
        self.assertIsNone(pe.recorded_screenshot_hash(IMAGE, Path("/nonexistent/t.md")))

    def test_hash_kept_without_original_image(self):
        pe.SCREENSHOT_64BIT_TRANSCRIPTION["source_image_sha256"] = None
        pe.add_screenshot_hash()
        self.assertIsNotNone(pe.SCREENSHOT_64BIT_TRANSCRIPTION["source_image_sha256"])


if __name__ == "__main__":
    unittest.main()
