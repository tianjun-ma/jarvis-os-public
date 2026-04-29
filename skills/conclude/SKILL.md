---
name: conclude
description: Close a Codex session cleanly, update logs, and leave a next stop point. Use when the user asks to wrap up, save progress, or finish the session.
---

# Session Conclude

Mirror .claude/commands/conclude.md for Codex.

## Execution Lock

If the user explicitly triggers `[$conclude]`, `/conclude`, "收工", "结束", "今天先到这里", "保存进度", or asks to wrap up, execute the conclude workflow. Do not explain what conclude means unless the user explicitly asks for an explanation.

## Read first
- state/focus.md
- logs/daily/
- logs/changelog.md
- state/jarvis/learning.md

## Flow
1. Follow the mirrored Claude workflow in Codex-native form.
2. Use the listed shared-state files before making decisions.
3. Keep output concise, concrete, and aligned with the shared workspace.

## Action
Summarize done/pending, audit changes, append logs, update focus, and write a `Next Session Bootstrap` block.

## Next Session Bootstrap

Every conclude must leave a machine-readable continuation block in the domain state, `state/focus.md`, and the daily log.

```markdown
## Next Session Bootstrap
- command: `/boot [domain]`
- domain: [career/coursework/learn/system/free]
- must_read:
  - [file 1]
  - [file 2]
- stop_point: [one precise sentence]
- next_action: [first concrete action]
- verification: [how the next agent knows it resumed correctly]
```

If any field is missing, the conclude is incomplete.

## Verifier Requirement

For sessions that modify system workflow, skills, routing, or logs, run or explicitly mark these checks as unverified before final wrap-up:

```powershell
python system/tools/jarvis/verify_bootstrap.py
python system/tools/jarvis/verify_routes.py
python system/tools/jarvis/verify_log_event.py
```

If they are not run, the final conclude must include `[Unverified] Jarvis checker tools not run`.
