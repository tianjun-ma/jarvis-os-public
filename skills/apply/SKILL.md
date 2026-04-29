---
name: apply
description: Gate file edits with an approval brief before writing, and mirror Claude-style change requests into Codex-native edits. Use when the user asks to modify files, review a proposed change, mirror workflow changes, or needs the show-brief-first approval flow.
---

# Apply

Use this skill to make Codex follow a visible approval gate before any write.

## Workflow

1. Identify the files, intent, and impact.
2. Present an approval brief with TL;DR first.
3. Stop and wait for explicit confirmation.
4. Apply the smallest safe edit.
5. If a source file came from `outputs/drafts/`, archive it after the write.

## Approval brief

- Show the actual change before writing.
- Group related file edits in one brief.
- For workspace or system docs, make the reason and user impact explicit.

## Write rules

- Do not auto-execute after the brief.
- Keep multi-file changes in one batch when possible.
- For archival moves, copy to `archive/drafts/YYYY-MM/` and remove the source.

## Mirror use

- Use this skill to keep Claude and Codex aligned on the same shared state.
- When the user says to mirror a Claude-side change, update the Codex-side skill or doc in the same pass.
