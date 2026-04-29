#!/usr/bin/env python3
"""Verify the active Next Session Bootstrap block in state/focus.md."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REQUIRED_FIELDS = {
    "command",
    "domain",
    "must_read",
    "stop_point",
    "next_action",
    "verification",
}


def clean_path(value: str) -> str:
    value = value.strip().strip("`").strip()
    return value.replace("/", "\\") if "\\" in str(Path.cwd()) else value


def parse_bootstrap(text: str) -> tuple[list[str], dict[str, object]]:
    headings = [m.start() for m in re.finditer(r"(?m)^## Next Session Bootstrap\s*$", text)]
    if len(headings) != 1:
        return [f"expected exactly 1 active bootstrap block, found {len(headings)}"], {}

    start = headings[0]
    next_heading = re.search(r"(?m)^##\s+", text[start + 1 :])
    end = start + 1 + next_heading.start() if next_heading else len(text)
    block = text[start:end]

    data: dict[str, object] = {}
    current_list: str | None = None
    for raw_line in block.splitlines()[1:]:
        line = raw_line.rstrip()
        field = re.match(r"^- ([a-z_]+):\s*(.*)$", line)
        if field:
            key, value = field.group(1), field.group(2).strip()
            if key == "must_read":
                data[key] = []
                current_list = key
            else:
                data[key] = value
                current_list = None
            continue

        item = re.match(r"^\s+-\s+(.+)$", line)
        if item and current_list:
            data.setdefault(current_list, [])
            assert isinstance(data[current_list], list)
            data[current_list].append(clean_path(item.group(1)))

    errors: list[str] = []
    missing = sorted(REQUIRED_FIELDS - set(data))
    if missing:
        errors.append("missing fields: " + ", ".join(missing))

    for key in sorted(REQUIRED_FIELDS - {"must_read"}):
        if key in data and not str(data[key]).strip():
            errors.append(f"empty field: {key}")

    if "must_read" in data and not data["must_read"]:
        errors.append("must_read is empty")

    return errors, data


def check_daily_log_bootstrap(root: Path) -> tuple[str, str]:
    """Check whether the most recent daily log contains a Next Session Bootstrap block.

    Returns a (status, message) tuple where status is one of:
      "PASS" — latest log contains the bootstrap block
      "WARN" — latest log exists but lacks the bootstrap block (/conclude may have been skipped)
      "FAIL" — logs/daily/ directory is missing or contains no .md files
    """
    daily_dir = root / "logs" / "daily"
    if not daily_dir.is_dir():
        return "FAIL", f"daily log directory not found: {daily_dir}"

    # Sort lexicographically — YYYY-MM-DD filenames sort correctly by date
    log_files = sorted(daily_dir.glob("*.md"))
    if not log_files:
        return "FAIL", "no .md files found in logs/daily/"

    latest = log_files[-1]
    text = latest.read_text(encoding="utf-8-sig")

    if "Next Session Bootstrap" in text:
        return "PASS", f"latest log {latest.name} contains Next Session Bootstrap block"
    else:
        return "WARN", (
            f"latest log {latest.name} does NOT contain Next Session Bootstrap block "
            "(did /conclude forget to write it?)"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="workspace root")
    parser.add_argument("--focus", default="state/focus.md", help="focus file path")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    focus = root / args.focus
    if not focus.exists():
        print(f"FAIL verify_bootstrap: missing focus file: {focus}")
        return 1

    text = focus.read_text(encoding="utf-8-sig")
    errors, data = parse_bootstrap(text)

    for rel in data.get("must_read", []):
        rel_path = str(rel).strip()
        if not rel_path:
            continue
        candidate = (root / rel_path).resolve()
        if not candidate.exists():
            errors.append(f"must_read missing: {rel_path}")

    if errors:
        print("FAIL verify_bootstrap")
        for error in errors:
            print(f"- {error}")
        focus_rc = 1
    else:
        print("PASS verify_bootstrap")
        print(f"- command: {data['command']}")
        print(f"- domain: {data['domain']}")
        print(f"- must_read: {len(data['must_read'])} files")
        focus_rc = 0

    # Check whether the latest daily log contains a Next Session Bootstrap block.
    # WARN (not FAIL) because the block is recommended but not strictly required.
    log_status, log_msg = check_daily_log_bootstrap(root)
    print(f"{log_status} verify_bootstrap_daily_log")
    print(f"- {log_msg}")

    # Return non-zero only on hard failures; WARN does not fail the overall check.
    return focus_rc


if __name__ == "__main__":
    sys.exit(main())
