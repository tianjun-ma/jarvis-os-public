#!/usr/bin/env python3
"""Lightweight routing reachability checks for Jarvis OS."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path


CORE_FILES = [
    "WORKSPACE.md",
    "AGENTS.md",
    "skills/README.md",
    "state/focus.md",
    "career/state.md",
    "coursework/state.md",
    "learn/state.md",
    "system/state.md",
]

ARTIFACT_DIRS = [
    "system/outputs/drafts",
    "learn/outputs/drafts",
    "outputs/session-snapshots",
]

REFERENCE_FILES = [
    "WORKSPACE.md",
    "AGENTS.md",
    "state/focus.md",
    "career/state.md",
    "coursework/state.md",
    "learn/state.md",
    "system/state.md",
    "logs/changelog.md",
]


def read_reference_corpus(root: Path) -> str:
    parts: list[str] = []
    for rel in REFERENCE_FILES:
        path = root / rel
        if path.exists():
            parts.append(path.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(parts)


def is_referenced(path: Path, root: Path, corpus: str) -> bool:
    rel = path.relative_to(root).as_posix()
    return rel in corpus or path.name in corpus


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="workspace root")
    parser.add_argument("--all", action="store_true", help="check all artifacts, including historical backlog")
    parser.add_argument("--days", type=int, default=7, help="recent artifact window for default mode")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    for rel in CORE_FILES:
        if not (root / rel).exists():
            errors.append(f"missing core file: {rel}")

    workspace = (root / "WORKSPACE.md").read_text(encoding="utf-8", errors="ignore") if (root / "WORKSPACE.md").exists() else ""
    for rel in ["AGENTS.md", "skills/README.md", "state/focus.md", "career/state.md", "coursework/state.md", "learn/state.md", "system/state.md"]:
        if rel not in workspace:
            warnings.append(f"WORKSPACE.md does not explicitly mention {rel}")

    corpus = read_reference_corpus(root)
    cutoff = datetime.now().timestamp() - timedelta(days=args.days).total_seconds()

    for rel_dir in ARTIFACT_DIRS:
        directory = root / rel_dir
        if not directory.exists():
            continue
        for path in directory.glob("*.md"):
            if not args.all and path.stat().st_mtime < cutoff:
                continue
            if not is_referenced(path, root, corpus):
                errors.append(f"unreachable artifact: {path.relative_to(root).as_posix()}")

    if errors:
        print("FAIL verify_routes")
        for error in errors:
            print(f"- {error}")
        for warning in warnings:
            print(f"- WARN: {warning}")
        return 1

    print("PASS verify_routes")
    print(f"- core files: {len(CORE_FILES)} present")
    mode = "all artifacts" if args.all else f"recent artifacts ({args.days}d)"
    print(f"- artifact mode: {mode}")
    for warning in warnings:
        print(f"- WARN: {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
