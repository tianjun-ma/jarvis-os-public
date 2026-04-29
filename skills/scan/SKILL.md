---
name: scan
description: Check workspace health, routing coverage, and skill registration. Use when you want a system-level audit of the workspace.
---

# Workspace Scan

Mirror .claude/commands/scan.md for Codex.

## Read first
- WORKSPACE.md
- state/focus.md
- state/jarvis/alignment.md

## Flow
1. Follow the mirrored Claude workflow in Codex-native form.
2. Use the listed shared-state files before making decisions.
3. Keep output concise, concrete, and aligned with the shared workspace.

## Action
Report coverage gaps, ghost files, and routing issues.

## Jarvis Checker Tools
For system-level scans, run these read-only checks and report PASS/WARN/FAIL:

```powershell
python system/tools/jarvis/verify_bootstrap.py
python system/tools/jarvis/verify_routes.py
python system/tools/jarvis/verify_log_event.py
```

If a checker is skipped, state it explicitly as unverified.
