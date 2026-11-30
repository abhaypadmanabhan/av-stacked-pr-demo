"""Parse a Keep-a-Changelog style CHANGELOG.md into structured releases."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_RELEASE = re.compile(r"^## \[(?P<version>[^\]]+)\](?: - (?P<date>\d{4}-\d{2}-\d{2}))?\s*$")
_SECTION = re.compile(r"^### (?P<name>.+?)\s*$")
_ITEM = re.compile(r"^[-*] (?P<text>.+?)\s*$")


@dataclass
class Release:
    version: str
    date: str | None
    # section name -> bullet items; items before any "###" go under "Changes"
    sections: dict[str, list[str]] = field(default_factory=dict)


def parse(text: str) -> list[Release]:
    releases: list[Release] = []
    current: Release | None = None
    section = "Changes"
    for line in text.splitlines():
        if m := _RELEASE.match(line):
            current = Release(m["version"], m["date"])
            releases.append(current)
            section = "Changes"
        elif current and (m := _SECTION.match(line)):
            section = m["name"]
        elif current and (m := _ITEM.match(line)):
            current.sections.setdefault(section, []).append(m["text"])
    return releases
