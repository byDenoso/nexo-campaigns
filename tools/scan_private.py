#!/usr/bin/env python3
"""Fail if a campaign folder holds local paths, private links, credentials or internal markers.

Usage: python tools/scan_private.py campaigns/<name>
"""
import pathlib
import re
import sys

PATTERNS = {
    "local path": r"(?:[A-Z]:\\\\?[A-Za-z_]|/mnt/|/home/[a-z]|/Users/|/tmp/)",
    "private link": r"(?:drive|docs)\.google\.com|spreadsheets/d/",
    "credential": r"(?:api[_-]?key|secret|passw(?:or)?d|bearer)\s*[:=]|sk-[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{20,}",
    "internal marker": r"\bcmsg_[A-Za-z0-9]+|\bsession_[A-Za-z0-9]{8,}",
}
TEXT = {".py", ".md", ".txt", ".json", ".csv", ".cff", ".log", ".sha256", ".yml", ".yaml", ".toml", ".cfg", ""}


def main(root: str) -> int:
    hits = 0
    for path in sorted(pathlib.Path(root).rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT or path.stat().st_size > 5_000_000:
            continue
        for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            for label, pattern in PATTERNS.items():
                if re.search(pattern, line, re.IGNORECASE if label == "credential" else 0):
                    print(f"{path}:{number}: {label}: {line.strip()[:120]}")
                    hits += 1
    print(f"{hits} finding(s) in {root}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "campaigns"))
