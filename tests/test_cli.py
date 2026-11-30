import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from changelog.cli import main, problems
from changelog.parser import parse


class ProblemsTest(unittest.TestCase):
    def test_clean_changelog(self):
        text = "## [Unreleased]\n- x\n\n## [1.0.0] - 2026-11-01\n- y\n"
        self.assertEqual(problems(parse(text)), [])

    def test_flags_missing_date_and_bad_version(self):
        text = "## [1.0.0]\n- a\n\n## [v2] - 2026-01-01\n- b\n\n## [3.0.0] - 2026-01-01\n- c\n"
        issues = problems(parse(text))
        self.assertIn("1.0.0: missing release date", issues)
        self.assertIn("v2: not a MAJOR.MINOR.PATCH version", issues)
        self.assertEqual(len(issues), 2)

    def test_flags_duplicates_and_empty(self):
        text = "## [1.0.0] - 2026-11-01\n\n## [1.0.0] - 2026-11-02\n- a\n"
        issues = problems(parse(text))
        self.assertIn("1.0.0: duplicate version", issues)
        self.assertIn("1.0.0: no entries", issues)

    def test_no_releases(self):
        self.assertEqual(problems([]), ["no releases found"])


class MainTest(unittest.TestCase):
    def _run(self, text):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "C.md"
            f.write_text(text)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return main(["check", str(f)])

    def test_exit_codes(self):
        self.assertEqual(self._run("## [1.0.0] - 2026-11-01\n- a\n"), 0)
        self.assertEqual(self._run("## [1.0.0]\n- a\n"), 1)


if __name__ == "__main__":
    unittest.main()
