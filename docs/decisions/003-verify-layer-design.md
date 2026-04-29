# ADR 003 — Verify Layer Design (Three Verifiers + jarvis doctor)

**Status**: Accepted (jarvis doctor wrapper planned)  
**Date**: 2026-04-29

## Context

Jarvis OS needs a way to answer: *"Is the current runtime state healthy enough to proceed?"*

This is the equivalent of a Kubernetes readiness probe — a pre-flight check before session work begins. Without it, agents may start work on a broken state (missing bootstrap, unrouted artifacts, malformed skills, corrupted changelog) and fail in opaque ways mid-session.

## Decision

**Implement a layered verification stack: individual verifiers + a unified `jarvis doctor` wrapper.**

Each verifier is a standalone Python script that checks one concern:

| Verifier | Checks | Exit Code |
|----------|--------|-----------|
| `verify_bootstrap.py` | focus.md has valid Next Session Bootstrap block; latest daily log contains it | 0 PASS / 1 FAIL |
| `verify_routes.py` | New artifacts in outputs/ are referenced by boot-reachable files | 0 PASS / 1 FAIL |
| `verify_log_event.py` | Latest changelog entry has required structural markers | 0 PASS / 1 FAIL |
| `verify_skills.py` | All skills/*/SKILL.md have valid YAML, name, description, body | 0 PASS / 1 FAIL |

**`jarvis_doctor.py`** (planned) wraps all four into a single invocation:

```
python system/tools/jarvis/jarvis_doctor.py

[jarvis doctor]
Context Health   PASS  — bootstrap complete, domain: system
Skill Health     PASS  — 36 skills, 0 errors
Artifact Health  PASS  — all recent outputs routed
Log Health       PASS  — changelog format valid
Schema Health    WARN  — digest schema checker not yet installed
```

## Design Principles

1. **Each verifier is independently runnable.** No shared state between scripts; each can be called in isolation or by a hook.

2. **FAIL exits with code 1; WARN exits with code 0.** Warnings are advisory — they surface degraded state without blocking work. Hard failures (missing bootstrap, unreadable skill file) block.

3. **Verifiers are read-only.** They never modify files; they only report. Modification happens via `/apply`-gated diffs.

4. **Pattern is learnable.** All verifiers follow the same structure: `argparse` → `check functions` → `main()` → PASS/FAIL/WARN output. Adding a new verifier is a 100-line addition.

## Consequences

- **Positive**: Single `python jarvis_doctor.py` command gives full health status
- **Positive**: Individual verifiers can be wired to hooks (SessionStart, PreToolUse) for automatic enforcement
- **Positive**: Pattern is simple enough to audit and extend
- **Negative**: Schema Health (digest validator) still planned; doctor is incomplete until built
- **Negative**: Verifiers are Python; environments without Python 3 require adaptation
