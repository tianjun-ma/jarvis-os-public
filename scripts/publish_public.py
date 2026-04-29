#!/usr/bin/env python3
"""Export public-safe subset of Jarvis OS to a target directory.

Reads scripts/public_manifest.txt for include list.
Sanitizes CLAUDE.md (replaces personal info section with template).
Does NOT push — run `git -C <target> add -A && git commit && git push` separately.

Usage:
    python scripts/publish_public.py --target ../jarvis-os-public [--dry-run]
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import shutil
import sys
from pathlib import Path


def read_manifest(manifest_path: Path) -> list[str]:
    lines = manifest_path.read_text(encoding="utf-8").splitlines()
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]


def expand_patterns(root: Path, patterns: list[str]) -> list[Path]:
    """Expand glob patterns and directory markers into concrete file paths."""
    files: list[Path] = []
    for pattern in patterns:
        if pattern.endswith("/"):
            dir_path = root / pattern.rstrip("/")
            if dir_path.is_dir():
                for f in sorted(dir_path.rglob("*")):
                    if f.is_file() and not f.name.endswith((".bak", ".tmp", ".pyc")):
                        files.append(f)
        elif "*" in pattern:
            for f in sorted(root.glob(pattern)):
                if f.is_file() and not f.name.endswith((".bak", ".tmp", ".pyc")):
                    files.append(f)
        else:
            candidate = root / pattern
            if candidate.is_file():
                files.append(candidate)
    return files


def sanitize_claude_md(text: str) -> str:
    """Replace the personal identity section with a public template."""
    pattern = (
        r"(## § 身份与焦点\n\n)"
        r"(>.*?\n)*"
        r"(.*?\n)*?"
        r"(?=## § 核心哲学)"
    )
    template = (
        "## § 身份与焦点\n\n"
        "> 个人画像详见 `config/profile.md`（private 文件，不进 public repo）。\n"
        "> Public repo 用户：复制 `config/profile.md.example` 填写自己的信息。\n\n"
        "→ **身份 + 当前阶段**：`config/profile.md § 身份`\n"
        "→ **P1 焦点 + 优先级**：`state/focus.md § 三大领域优先级`\n\n"
        "**优先级声明：**\n"
        "待办统一走 `state/focus.md`，不走 `TASKS.md`（已归档）。\n"
        "Bot 不应自动创建或写入 productivity skill 的 TASKS.md / dashboard.html 等文件。\n\n"
    )
    result = re.sub(pattern, template, text, flags=re.DOTALL)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Export Jarvis OS public subset")
    parser.add_argument("--root", default=".", help="workspace root")
    parser.add_argument("--target", required=True, help="target directory for public repo")
    parser.add_argument("--dry-run", action="store_true", help="list files without copying")
    parser.add_argument("--manifest", default="scripts/public_manifest.txt")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    target = Path(args.target).resolve()
    manifest = root / args.manifest

    if not manifest.exists():
        print(f"ERROR: manifest not found: {manifest}")
        return 1

    patterns = read_manifest(manifest)
    files = expand_patterns(root, patterns)

    if not files:
        print("WARNING: no files matched manifest patterns")
        return 1

    print(f"{'[DRY RUN] ' if args.dry_run else ''}Publishing {len(files)} files to {target}")

    for src in files:
        rel = src.relative_to(root)
        dst = target / rel

        if args.dry_run:
            print(f"  {rel}")
            continue

        dst.parent.mkdir(parents=True, exist_ok=True)

        if rel.name == "CLAUDE.md" and rel.parent == Path("."):
            text = src.read_text(encoding="utf-8-sig")
            sanitized = sanitize_claude_md(text)
            dst.write_text(sanitized, encoding="utf-8")
            print(f"  {rel} (sanitized)")
        else:
            shutil.copy2(src, dst)
            print(f"  {rel}")

    if not args.dry_run:
        print(f"\nDone. Run 'cd {target} && git add -A && git commit -m \"sync\" && git push' to publish.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
