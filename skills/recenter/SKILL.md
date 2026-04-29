---
name: recenter
description: Recenter output quality when the user flags drift, verbosity, weak grounding, or tool-choice confusion. Use when the user says recenter, reset, you drifted, protocol drift, or asks for a quality self-check.
---

# Recenter

Use this skill as a short attention reset, not a root-cause repair.

## Workflow

1. Re-read `CLAUDE.md` and the current workspace instructions instead of relying on memory.
2. Check the last 1-3 assistant outputs against these dimensions: factuality, consistency, completeness, necessity, verifiability, source transparency, pacing, and plan announcement.
3. Cite concrete evidence for any drift: the exact claim, missing tool call, missing file read, or output pattern.
4. State at most two concrete adjustments for the next reply.
5. Continue the user's main thread with the adjusted behavior.

## Guardrails

- Keep the recenter report under 25 lines.
- Do not use decorative borders or robotic self-check labels unless the user asks.
- Do not claim the underlying protocol is fixed; this skill only restores immediate attention.
- If the drift reveals a durable workflow bug, route the fix to `diagnose` or `sys-update`.
