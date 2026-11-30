import unittest

from changelog.parser import parse

SAMPLE = """# Changelog

## [Unreleased]
- Something new

## [1.1.0] - 2026-11-20
### Added
- Badge
### Fixed
- Retry
"""


class ParserTest(unittest.TestCase):
    def test_versions_in_order(self):
        self.assertEqual([r.version for r in parse(SAMPLE)], ["Unreleased", "1.1.0"])

    def test_date_is_optional(self):
        releases = parse(SAMPLE)
        self.assertIsNone(releases[0].date)
        self.assertEqual(releases[1].date, "2026-11-20")

    def test_sections_and_default_bucket(self):
        releases = parse(SAMPLE)
        self.assertEqual(releases[0].sections, {"Changes": ["Something new"]})
        self.assertEqual(releases[1].sections, {"Added": ["Badge"], "Fixed": ["Retry"]})

    def test_star_bullets(self):
        releases = parse("## [1.0.0] - 2026-11-01\n* one\n- two\n")
        self.assertEqual(releases[0].sections, {"Changes": ["one", "two"]})

    def test_empty_input(self):
        self.assertEqual(parse(""), [])


if __name__ == "__main__":
    unittest.main()
