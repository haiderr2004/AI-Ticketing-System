"""Run from repository root: python3 -m unittest demo.test_replay"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from types import SimpleNamespace
import sys

from demo.review import make_rows, build, attach_model, HERE


class Replay(unittest.TestCase):
    def test_replay_is_current(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.html"
            build(make_rows(), path)
            self.assertEqual(path.read_bytes(), (HERE / "SupportOps.html").read_bytes())

    def test_evaluation(self):
        rows = make_rows()
        self.assertEqual(len(rows), 24)
        self.assertEqual(sum(r["before"] == r["expected"] for r in rows), 12)
        self.assertEqual([r["id"] for r in rows if not r["correct"]], [4113, 4120, 4123])

    def test_untrusted_text_is_inert(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.html"
            build([{"summary": "</script><b>test</b>"}], path)
            self.assertNotIn("</script><b>", path.read_text())

    def test_unavailable_is_not_counted_as_model(self):
        rows = make_rows()[:1]
        fake = SimpleNamespace(llm_client=True, run_triage=lambda *args: SimpleNamespace(reasoning="Local fallback"))
        with patch.dict(sys.modules, {"backend.services.llm_service": fake}):
            attach_model(rows)
        self.assertIsNone(rows[0]["model"])
