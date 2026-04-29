# ADR 001 — Why Hooks for Enforcement, Not Skills

**Status**: Accepted  
**Date**: 2026-04-29

## Context

Jarvis OS has two enforcement mechanisms for agent behavior:
- **Skills** (`skills/*/SKILL.md`) — structured prompts with optional `allowed-tools` field
- **Hooks** (`.claude/settings.json` + scripts) — deterministic code that fires on tool events

Early versions of Jarvis put all rules in CLAUDE.md and skills. Rules drifted. The system required repeated manual recalibration.

The question: for rules that *must* hold (routing, search-first, schema validation), which mechanism provides reliable enforcement?

## Decision

**Use hooks for any rule that can be expressed as a tool-boundary check.**  
**Use skills for model-layer rules that benefit from structured context loading.**

Skills are not chosen for enforcement because:
- The `description` trigger mechanism is model-layer — the model decides when to activate a skill
- The instruction body is model-layer — subject to attention dilution in long sessions
- Only the `allowed-tools` YAML field is truly agent-layer; everything else is a prompt

Hooks are chosen for enforcement because:
- PreToolUse hooks fire before permission checks — `exit 2` blocks unconditionally
- PostToolUse hooks provide feedback that flows directly into agent context
- Hook execution is outside the LLM's reasoning chain — the agent cannot "decide" to skip it

## Consequences

- **Positive**: Rules that belong to the agent layer become mechanically reliable
- **Positive**: Model-layer skill content improves without conflating concerns
- **Negative**: Hook scripts require maintenance; they are code, not prose
- **Negative**: Hooks only enforce at tool boundaries — generation-time rules (style, tone) remain model-layer and require different strategies (see `docs/concepts/agent-vs-model-layer.md`)

## Current Hook Inventory

| Hook | Event | Enforces |
|------|-------|----------|
| `check_routing.py` | PreToolUse (Write) | New files must be reachable from boot entry |
| `verify_bootstrap.py` (called manually) | SessionStart (planned) | Bootstrap block must exist in focus.md |
