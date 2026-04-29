# ADR 002 — Why Jarvis Stays File-First (Not OpenClaw/Hermes)

**Status**: Accepted  
**Date**: 2026-04-29

## Context

During Jarvis OS architecture review (April 2026), three external systems were evaluated as potential replacements or foundations:

- **OpenClaw** — local-first personal AI gateway with `doctor`, `skills`, `sessions`, `sandbox` commands
- **Hermes Agent** — self-hosted open-source agent runtime
- **Claude Managed Agents** — hosted session/harness/sandbox model

All three offer features Jarvis currently lacks: runtime health checks, skill visibility, session logs, sandbox modes.

The question: should Jarvis adopt one of these as its foundation, or extract lessons without adopting the system?

## Decision

**Jarvis stays Markdown/file-first. Do not replace it with OpenClaw, Hermes, or Managed Agents.**

Reasons:

1. **File-based state is portable and durable.** Google Drive sync works across Claude, Codex, GPT, and any future LLM. A runtime-specific system creates lock-in.

2. **The gap is interfaces, not memory.** Jarvis's file system already solves most memory needs. The actual pain points are runtime visibility (what can the agent do?), skill health, and verification — not the absence of a memory subsystem.

3. **Wholesale adoption creates operational complexity.** OpenClaw requires a running gateway process, Docker optionally, separate workspace. Jarvis's zero-infrastructure model (git clone + run) is a feature.

4. **The right approach is targeted absorption.** OpenClaw's `doctor` / `skills check` / `sandbox modes` are interface patterns worth copying into Jarvis's verifier layer — without adopting OpenClaw's architecture.

## What Jarvis Absorbs from Each System

| System | Absorbed pattern | Jarvis implementation |
|--------|-----------------|----------------------|
| OpenClaw `doctor` | Unified runtime health check | `jarvis_doctor.py` (planned) |
| OpenClaw `skills check` | Skill YAML validation | `verify_skills.py` (built) |
| OpenClaw sandbox modes | Capability declaration per agent | AGENTS.md capability block (planned) |
| Managed Agents | Session/harness/sandbox split | Mental model for jarvis doctor sections |

## Consequences

- **Positive**: Zero added infrastructure; works with existing CC + Codex setup
- **Positive**: File-based state remains the single source of truth across agents
- **Negative**: Runtime enforcement requires building custom verifiers instead of using existing tools
- **Negative**: Some OpenClaw features (live session logs, multi-channel gateway) are not replicated
