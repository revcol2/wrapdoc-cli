import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from wrapdoc.cli import main

SAMPLE = "A long paragraph that should be rewrapped by the command line tool.\n"


class CliTest(unittest.TestCase):
    def run_cli(self, argv):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_prints_wrapped_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text(SAMPLE, encoding="utf-8")
            code, out, _ = self.run_cli([str(path), "--width", "30"])
        self.assertEqual(code, 0)
        self.assertTrue(all(len(line) <= 30 for line in out.splitlines()))

    def test_check_mode_reports_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text(SAMPLE, encoding="utf-8")
            code, out, _ = self.run_cli([str(path), "--width", "30", "--check"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")

    def test_check_mode_passes_on_wrapped_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text("short line\n", encoding="utf-8")
            code, _, _ = self.run_cli([str(path), "--check"])
        self.assertEqual(code, 0)

    def test_in_place_rewrites_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text(SAMPLE, encoding="utf-8")
            code, _, _ = self.run_cli([str(path), "--width", "30", "--in-place"])
            rewritten = path.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertTrue(all(len(line) <= 30 for line in rewritten.splitlines()))

    def test_bad_width_exits_two(self):
        code, _, err = self.run_cli(["notes.md", "--width", "5"])
        self.assertEqual(code, 2)
        self.assertIn("width must be between", err)

    def test_stats_go_to_stderr(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text(SAMPLE, encoding="utf-8")
            code, _, err = self.run_cli([str(path), "--width", "30", "--stats"])
        self.assertEqual(code, 0)
        self.assertIn("1 paragraphs", err)
