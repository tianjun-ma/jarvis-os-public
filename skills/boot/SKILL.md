---
name: boot
description: Initialize Codex sessions from shared workspace state, route work to the active domain, and produce the concise status report. Use when starting or resuming a session, deciding whether to continue the main thread, reading focus/today/domain state, or checking checkpoints.
---

# Boot

Use this skill to start a Codex session in the shared workspace without relying on slash commands.

## Execution Lock

When the user invokes `[$boot]`, `/boot`, `/boot system`, `/boot learn`, "启动", "接续", "恢复", "继续", or asks what the current Jarvis/system state is, execute the boot workflow. Do not explain what boot does unless the user explicitly asks for an explanation.

If `state/focus.md` contains `Next Session Bootstrap`, use it as the first-class continuation contract and report:

- `domain`
- `stop_point`
- `must_read`
- `next_action`
- `verification`

Do not answer from pasted chat history or model memory before checking the active bootstrap.

## Workflow

1. Read `WORKSPACE.md`, `AGENTS.md`, `skills/README.md`, `state/jarvis/README.md`, `state/jarvis/learning.md` section 1, `state/jarvis/alignment.md`, `state/jarvis/alignment.md` section 6, `state/focus.md`, and `state/today.md`.
2. Infer the mode from the user request and `state/focus.md` P1.
3. If the request is execution-oriented, read the target domain `state.md` and any startup files listed there.
4. If a checkpoint is mentioned, read the matching file under `outputs/session-snapshots/` before continuing.
5. Check `state/focus.md`, the domain state file, and recent daily logs for a `Next Session Bootstrap` block. If present, prefer it over vague stop-point prose.
6. Produce a compact initialization report and then continue the active thread.

## Mode hints

- `career`: job search, resume, interviews, LeetCode
- `coursework`: class work, homework, exams
- `learn`: tools, frameworks, project-driven learning
- `system`: workflow maintenance, shared state, skills
- `free`: lightweight questions with no state dependency

## Report shape

Keep the report short and concrete.

```text
[Boot Complete]
User: Tianjun
Mode: ...
P1: ...
Stop point: ...
Next Session Bootstrap: found/missing/incomplete
Loaded files: ...
Pending review: ...
```

## Guardrails

- Prefer continuing the active thread over replanning.
- Load only the files needed for the current mode.
- Do not over-explain setup.
