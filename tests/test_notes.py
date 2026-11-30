import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from changelog.cli import main, release_notes
from changelog.parser import parse

SAMPLE = "## [1.1.0] - 2026-11-20\n### Added\n- Badge\n### Fixed\n- Retry\n\n## [Unreleased]\n- Soon\n"


class NotesTest(unittest.TestCase):
    def test_renders_sections(self):
        self.assertEqual(
            release_notes(parse(SAMPLE), "1.1.0"),
            "# 1.1.0 (2026-11-20)\n\n## Added\n- Badge\n\n## Fixed\n- Retry",
        )

    def test_unreleased_has_no_date(self):
        self.assertEqual(
            release_notes(parse(SAMPLE), "Unreleased"), "# Unreleased\n\n## Changes\n- Soon"
        )

    def test_unknown_version(self):
        self.assertIsNone(release_notes(parse(SAMPLE), "9.9.9"))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "C.md"
            f.write_text(SAMPLE)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(["notes", "1.1.0", str(f)]), 0)
                self.assertEqual(main(["notes", "0.0.1", str(f)]), 1)


if __name__ == "__main__":
    unittest.main()
