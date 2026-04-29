#!/usr/bin/env python3
"""Verify that all project skills have valid SKILL.md definitions.

Checks every skills/*/SKILL.md for:
  - YAML frontmatter present (--- delimiters)
  - Required fields: name (lowercase, no spaces), description (non-empty)
  - Non-empty markdown body (actual instructions exist)
  - WARN if no trigger / execution-lock section found

Exit codes:
  0 — all skills PASS (warnings allowed)
  1 — at least one skill has a hard error
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REQUIRED_FIELDS = {"name", "description"}

# Patterns that indicate a trigger / execution-lock section exists
TRIGGER_PATTERNS = [
    r"(?i)##\s*Execution Lock",
    r"(?i)##\s*Trigger",
    r"(?i)触发词",
    r"(?i)\btrigger\b",
    r"(?i)激活",
    r"(?i)when.*user",
    r"(?i)use when",
]


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Return (fields, body) from a SKILL.md string.

    Fields are parsed from the YAML block between the first pair of --- lines.
    Body is the markdown content after the closing ---.
    If no frontmatter is found, returns ({}, full_text).
    """
    if not text.startswith("---"):
        return {}, text

    close = text.find("\n---", 3)
    if close == -1:
        return {}, text

    fm_text = text[3:close].strip()
    body = text[close + 4:].strip()

    fields: dict[str, str] = {}
    for line in fm_text.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()

    return fields, body


def check_skill(path: Path) -> tuple[list[str], list[str]]:
    """Inspect a single SKILL.md file.

    Returns (errors, warnings) where errors are hard failures and
    warnings are advisory notes.
    """
    errors: list[str] = []
    warnings: list[str] = []

    try:
        text = path.read_text(encoding="utf-8-sig")
    except Exception as exc:
        errors.append(f"cannot read: {exc}")
        return errors, warnings

    if not text.strip():
        errors.append("file is empty")
        return errors, warnings

    fields, body = parse_frontmatter(text)

    if not fields:
        errors.append("missing YAML frontmatter (no --- delimiters or no parseable fields)")
        return errors, warnings

    # Required field checks
    for field in sorted(REQUIRED_FIELDS):
        if field not in fields:
            errors.append(f"missing field: '{field}'")
        elif not fields[field].strip():
            errors.append(f"empty field: '{field}'")

    # Name format checks
    name_val = fields.get("name", "").strip()
    if name_val:
        if name_val != name_val.lower():
            errors.append(f"name not lowercase: '{name_val}'")
        if " " in name_val:
            errors.append(f"name contains spaces: '{name_val}'")

    # Body must exist
    if not body.strip():
        errors.append("empty markdown body (no instructions after frontmatter)")
        return errors, warnings

    # Advisory: trigger / execution-lock section
    has_trigger = any(re.search(p, body) for p in TRIGGER_PATTERNS)
    if not has_trigger:
        warnings.append("no trigger/execution-lock section detected")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify Jarvis skill definitions in skills/*/SKILL.md"
    )
    parser.add_argument("--root", default=".", help="workspace root (default: .)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    skills_dir = root / "skills"

    if not skills_dir.is_dir():
        print(f"FAIL verify_skills: skills/ directory not found at {skills_dir}")
        return 1

    skill_files = sorted(skills_dir.glob("*/SKILL.md"))

    if not skill_files:
        print("FAIL verify_skills: no SKILL.md files found in skills/")
        return 1

    all_errors: list[tuple[str, list[str]]] = []
    all_warnings: list[tuple[str, list[str]]] = []

    for skill_path in skill_files:
        skill_name = skill_path.parent.name
        errs, warns = check_skill(skill_path)
        if errs:
            all_errors.append((skill_name, errs))
        if warns:
            all_warnings.append((skill_name, warns))

    total = len(skill_files)
    n_err = len(all_errors)
    n_warn = len(all_warnings)

    if all_errors:
        print("FAIL verify_skills")
        for name, issues in all_errors:
            for issue in issues:
                print(f"- {name}: {issue}")
        if all_warnings:
            print("--- warnings (advisory) ---")
            for name, issues in all_warnings:
                for issue in issues:
                    print(f"- {name}: {issue}")
        print(f"- {total} skills checked, {n_err} with errors, {n_warn} with warnings")
        return 1

    print("PASS verify_skills")
    if all_warnings:
        print(f"- {total} skills checked, 0 errors, {n_warn} with warnings")
        for name, issues in all_warnings:
            for issue in issues:
                print(f"- {name}: {issue}")
    else:
        print(f"- {total} skills checked, 0 issues")

    return 0


if __name__ == "__main__":
    sys.exit(main())
