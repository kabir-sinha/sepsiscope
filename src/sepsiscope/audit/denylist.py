"""Optional local denylist of personal values (never committed, never read in CI).

``.privacy-denylist.local`` at the repository root: one value per line, ``#`` starts a
comment. A line ``re: <regex>`` is a pattern instead of a literal value (case-insensitive
search; lockfiles are exempt from patterns). It is gitignored, so CI only ever applies the
generic rules in ``rules.py``.
A line ``allow-author-name: <name>`` is not a denied value: it names the one commit
author/committer name that may contain denylist values (commit metadata only, ADR 0031).
Keeping it in this local file keeps the name out of every tracked file.

ADR 0025 adds one visible attribution on the demo: the exact text "Built by " followed by
the first word of that allowed name, in ``ATTRIBUTION_FILE`` only. The text is built at run
time from the local file, so it is never written into the rules themselves.
"""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

DENYLIST_FILE = ".privacy-denylist.local"
ALLOW_AUTHOR_PREFIX = "allow-author-name:"
PATTERN_PREFIX = "re:"
ALLOWED_EMAIL = "222482936+kabir-sinha@users.noreply.github.com"
# The GitHub handle is part of the allowed noreply address and the repository URL, so it
# is removed from the text before matching; it is not a denylist hit by itself.
HANDLE = ALLOWED_EMAIL.split("+", 1)[1].split("@", 1)[0]

# ADR 0025: the one file, and the fixed prefix, of the allowed demo attribution.
ATTRIBUTION_FILE = "web/src/App.tsx"
ATTRIBUTION_PREFIX = "Built by "

# Line shapes that carried a name before 2026-11-15; accepted only in older history blobs.
COPYRIGHT_RE = re.compile(r"^© \d{4} [^.]+\. All rights reserved\.$")
AUTHOR_RE = re.compile(r'^\s*\{ name = "[^"]+", email = "' + re.escape(ALLOWED_EMAIL) + r'" \}$')


def _entries(root: Path) -> list[str]:
    path = root / DENYLIST_FILE
    if not path.is_file():
        return []
    entries = [line.split("#", 1)[0].strip() for line in path.read_text("utf-8").splitlines()]
    return [e for e in entries if e]


def is_pattern(entry: str) -> bool:
    """True for a ``re:`` pattern entry, False for a literal value."""
    return entry.startswith(PATTERN_PREFIX)


def _pattern(entry: str) -> re.Pattern[str]:
    return re.compile(entry[len(PATTERN_PREFIX) :].strip(), re.IGNORECASE)


def load_denylist(root: Path) -> tuple[str, ...]:
    """Entries from the local denylist, or an empty tuple when the file does not exist.

    A ``re:`` entry that is not a valid regular expression raises ``ValueError``, so a typo
    can never silently disable a check.
    """
    values = [e for e in _entries(root) if not e.lower().startswith(ALLOW_AUTHOR_PREFIX)]
    for number, entry in enumerate(values, start=1):
        if is_pattern(entry):
            try:
                _pattern(entry)
            except re.error as exc:
                raise ValueError(f"{DENYLIST_FILE}: entry {number} is not a valid regex") from exc
    return tuple(dict.fromkeys(values))


def label(value: str, values: tuple[str, ...]) -> str:
    """How a denylist hit is shown: patterns by number only, literal values masked."""
    if is_pattern(value):
        patterns = [v for v in values if is_pattern(v)]
        return f"local pattern #{patterns.index(value) + 1}"
    return " ".join(word[:1] + "****" for word in value.split()) or "****"


def load_allowed_author_names(root: Path) -> tuple[str, ...]:
    """Names from ``allow-author-name:`` lines (empty when there is no local file)."""
    names = [
        e[len(ALLOW_AUTHOR_PREFIX) :].strip()
        for e in _entries(root)
        if e.lower().startswith(ALLOW_AUTHOR_PREFIX)
    ]
    return tuple(dict.fromkeys(n for n in names if n))


def load_attribution(root: Path) -> tuple[str, ...]:
    """The allowed attribution text(s): prefix + first word of each allowed author name."""
    return tuple(f"{ATTRIBUTION_PREFIX}{n.split()[0]}" for n in load_allowed_author_names(root))


def strip_attribution(path: str, text: str, attribution: tuple[str, ...]) -> str:
    """Remove the exact attribution from ``text`` when ``path`` is the attribution file.

    Case-sensitive and exact: the attribution must not run into another word (so a surname
    right after it, or a longer word, is still checked), and any other file keeps it.
    """
    if not attribution or PurePosixPath(path).as_posix() != ATTRIBUTION_FILE:
        return text
    for allowed in attribution:
        text = re.sub(rf"(?<!\w){re.escape(allowed)}(?![\w-])(?![ \t]+\w)", " ", text)
    return text


def name_allowed_on(path: str, line: str) -> bool:
    """True for the old README copyright line and pyproject author line (history only)."""
    name = PurePosixPath(path).as_posix()
    if name == "README.md":
        return bool(COPYRIGHT_RE.match(line))
    if name == "pyproject.toml":
        return bool(AUTHOR_RE.match(line))
    return False


def denied_values(text: str, values: tuple[str, ...], patterns: bool = True) -> list[str]:
    """Denylist entries found in ``text``: literal values as whole words, ``re:`` entries as
    patterns (both case-insensitive). ``patterns=False`` skips the ``re:`` entries."""
    if not values:
        return []
    cleaned = re.sub(re.escape(HANDLE), " ", text, flags=re.IGNORECASE)
    found = []
    for value in values:
        if is_pattern(value):
            if patterns and _pattern(value).search(cleaned):
                found.append(value)
        elif re.search(rf"(?<!\w){re.escape(value)}(?!\w)", cleaned, flags=re.IGNORECASE):
            found.append(value)
    return found
