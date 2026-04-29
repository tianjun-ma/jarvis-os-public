#!/usr/bin/env python3
"""
PreToolUse hook: enforce boot-routing reachability for new file writes.

Fires on Write tool calls. Blocks if the target path is not reachable from
any auto-read boot entry point via BFS (depth ≤ 3) through 📂 初始化必读 /
📥 Pending / 上下文初始化读取顺序 / WORKSPACE.md sections.

Edit on existing files is always allowed (file already written = assumed routed).
Exempt paths bypass the check entirely (see EXEMPT_* constants below).
"""
import json
import sys
import re
from pathlib import Path

ROOT = Path.cwd()
MAX_DEPTH = 3

# Paths that are auto-managed by owning skills — no routing required
EXEMPT_PREFIXES = (
    "logs/daily/",
    "logs/changelog.md",
    "outputs/drafts/",
    "outputs/session-snapshots/",
    "outputs/think-extraction/",
    "career/outputs/drafts/",
    "career/outputs/research/lc-pattern-coverage-log.md",
    "coursework/outputs/drafts/",
    "learn/outputs/drafts/",
    "system/outputs/drafts/",
    "archive/",
    ".claude/plans/",
    ".claude/hooks/",
    ".claude/commands/",
    ".claude/settings",
    "state/today.md",
    "state/note-queue.md",
    "skills/",          # All project skills registered via skills/README.md (boot pointer)
    "AGENTS.md",        # Codex entry point — project root
    "HANDOFF_GPT_",     # Handoff coordination files — project root
    "docs/",            # Public-facing documentation — not in agent boot path
    "scripts/",         # Publish tooling — git export automation
)
EXEMPT_SUFFIXES = (".bak", ".tmp", ".log", ".lock")
EXEMPT_REGEX = re.compile(r"(^|/)(tmp_|\.git/|\.Rhistory$|teach-log\.md$|scheduled_tasks\.lock$|launch\.json$)")

# Boot auto-read entry points (all modes combined — conservative superset)
ENTRY_POINTS = [
    "CLAUDE.md",
    "WORKSPACE.md",
    "state/focus.md",
    "career/state.md",
    "career/CLAUDE.md",
    "coursework/state.md",
    "coursework/CLAUDE.md",
    "learn/state.md",
    "learn/CLAUDE.md",
    "system/state.md",
    "system/CLAUDE.md",
    "state/jarvis/alignment.md",
    "state/jarvis/learning.md",
]


def normalize(p) -> str:
    return str(p).replace("\\", "/")


def is_exempt(rel: str) -> bool:
    if rel.startswith(EXEMPT_PREFIXES):
        return True
    if rel.endswith(EXEMPT_SUFFIXES):
        return True
    if EXEMPT_REGEX.search(rel):
        return True
    return False


def domain_of(rel: str):
    for d in ("career", "coursework", "learn", "system"):
        if rel.startswith(d + "/"):
            return d
    return None


def reachable(target: str):
    """BFS from entry points. Returns (reachable: bool, chain: list[str])."""
    target_norm = normalize(target)
    visited = set()
    # queue items: (current_file_rel, chain_so_far)
    queue = [(ep, [ep]) for ep in ENTRY_POINTS if (ROOT / ep).exists()]

    for _depth in range(MAX_DEPTH + 1):
        if not queue:
            break
        next_queue = []
        for current, chain in queue:
            if current in visited:
                continue
            visited.add(current)
            try:
                content = (ROOT / current).read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            # Check if target path appears EXPLICITLY anywhere in this file
            # Only exact substring match — directory-level mentions do NOT count as routing
            content_norm = content.replace("\\", "/")
            if target_norm in content_norm:
                return True, chain + [target_norm]
            # Extract *.md references for next BFS level
            for match in re.finditer(r"`([\w\-./]+\.md)`|\"([\w\-./]+\.md)\"|'([\w\-./]+\.md)'", content):
                ref = next(g for g in match.groups() if g)
                ref_norm = normalize(ref)
                if ref_norm not in visited and (ROOT / ref_norm).exists():
                    next_queue.append((ref_norm, chain + [ref_norm]))
        queue = next_queue

    return False, []


def propose_route(rel: str) -> str:
    d = domain_of(rel)
    if d:
        return (
            f"`{d}/state.md` § 📂 初始化必读  (for files boot should always load)\n"
            f"  or `{d}/state.md` § 📥 Pending Review  (for one-time digest files)\n"
            f"  or `state/focus.md` 停点 📂 上下文  (for session-specific context)"
        )
    return "`WORKSPACE.md` routing table  or  `state/focus.md` 📂 上下文 line"


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    tool_name = payload.get("tool_name", "")
    if tool_name not in ("Write", "Edit"):
        sys.exit(0)

    fp = payload.get("tool_input", {}).get("file_path", "")
    if not fp:
        sys.exit(0)

    abs_path = Path(fp)
    if not abs_path.is_absolute():
        abs_path = ROOT / abs_path

    # Edit on existing file: always allow (was presumably routed at creation)
    if tool_name == "Edit" and abs_path.exists():
        sys.exit(0)

    try:
        rel = normalize(abs_path.relative_to(ROOT))
    except ValueError:
        sys.exit(0)  # outside workspace root — not our concern

    if is_exempt(rel):
        sys.exit(0)

    ok, chain = reachable(rel)
    if ok:
        sys.exit(0)

    proposed = propose_route(rel)
    sys.stderr.write(
        f"\n[Routing Hook] BLOCKED — '{rel}' not reachable from any /boot entry point.\n"
        f"  A fresh session given a domain keyword would NOT find this file.\n"
        f"\n"
        f"  Proposed routing insert point:\n"
        f"  {proposed}\n"
        f"\n"
        f"  Fix: include a routing pointer line in the SAME /apply diff before retrying Write.\n"
        f"  One-shot scratch? Add path prefix to EXEMPT_PREFIXES in .claude/hooks/check_routing.py\n"
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
