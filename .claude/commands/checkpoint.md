# /checkpoint — Legacy Alias for /handoff any

> ⚠️ **This file is a legacy alias. Do not run the old checkpoint flow.**
> `/checkpoint` = `/handoff any`. Redirect immediately to `.claude/commands/handoff.md`.

**Trigger words:** `/checkpoint`, "存档一下", "切对话", "我要换个对话窗口", "session快照"

## Execution

When any trigger word fires, execute `/handoff any` exactly as defined in `.claude/commands/handoff.md`.

- Do NOT generate the old 7-section checkpoint format.
- Do NOT reference the old snapshot template.
- Output file goes to `outputs/session-snapshots/YYYY-MM-DD-handoff-any-[topic].md`.

Old checkpoint files in `outputs/session-snapshots/` remain valid and can be read by `/boot`.
