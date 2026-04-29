#!/usr/bin/env python3
"""Verify the latest changelog event has enough evidence for handoff."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


CHANGE_MARKERS = ("**新建**", "**新增**", "**修改**", "**删除**", "**归档**")
REASON_MARKERS = ("**原因**", "**触发事件**", "**Source**")
VERIFY_MARKERS = ("**验证**", "**Status**", "**剩余验证**", "PASS", "WARN", "FAIL")


def latest_event(text: str) -> tuple[str | None, str]:
    headings = list(re.finditer(r"(?m)^##\s+\d{4}-\d{2}-\d{2}-#\S+.*$", text))
    if not headings:
        return None, ""
    first = headings[0]
    second_start = headings[1].start() if len(headings) > 1 else len(text)
    return first.group(0), text[first.start() : second_start]


def _ensure_utf8_stdout() -> None:
    """Reconfigure stdout to UTF-8 so Chinese changelog headings don't crash on Windows cp1252."""
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Python 3.7+
        elif hasattr(sys.stdout, "buffer"):
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    except Exception:
        pass  # best-effort; if it fails, continue with default encoding


def main() -> int:
    _ensure_utf8_stdout()
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="workspace root")
    parser.add_argument("--changelog", default="logs/changelog.md", help="changelog path")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    changelog = root / args.changelog
    if not changelog.exists():
        print(f"FAIL verify_log_event: missing changelog: {changelog}")
        return 1

    text = changelog.read_text(encoding="utf-8-sig", errors="ignore")
    heading, event = latest_event(text)
    errors: list[str] = []

    if not heading:
        errors.append("no dated changelog heading found")
    if not any(marker in event for marker in CHANGE_MARKERS):
        errors.append("latest event missing change marker")
    if not re.search(r"`[^`]+\.[A-Za-z0-9]+`", event):
        errors.append("latest event missing backticked file path")
    if not any(marker in event for marker in REASON_MARKERS):
        errors.append("latest event missing reason/source marker")
    if not any(marker in event for marker in VERIFY_MARKERS):
        errors.append("latest event missing verification/status marker")

    if errors:
        print("FAIL verify_log_event")
        if heading:
            print(f"- latest: {heading}")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS verify_log_event")
    print(f"- latest: {heading}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
