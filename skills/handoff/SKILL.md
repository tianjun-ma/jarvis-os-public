---
name: handoff
description: Transfer execution ownership to Claude Code or GPT/Codex. Use when switching agents mid-task, ending a session for another agent to continue, or creating a cross-agent resumption package. Modes: to-claude | to-gpt | any. Legacy alias for /checkpoint.
---

# Handoff

Codex-native mirror of `.claude/commands/handoff.md`.

## When to use
- Switching from GPT/Codex to Claude Code (or vice versa) mid-task
- Ending a session so another agent can continue without user re-explaining context
- Replacing old /checkpoint behaviour (`/handoff any` = /checkpoint)

## Modes
- `to-claude` — output tuned for Claude Code runtime (hooks, /apply gate, .claude/commands)
- `to-gpt` — output tuned for GPT/Codex runtime (AGENTS.md, skills/, no hook enforcement)
- `any` — model-neutral; same as legacy /checkpoint

## Read first
1. `state/focus.md` — active stop point and Next Session Bootstrap
2. `{domain}/state.md` — domain continuation
3. `logs/daily/[today].md` — today's events

## Output file
`outputs/session-snapshots/YYYY-MM-DD-handoff-to-[target]-[topic].md`

## Required sections in handoff file
1. Target (from / to / domain / objective)
2. Boot Command — `/boot [domain]` + "按 Next Session Bootstrap 恢复"
3. Must Read (ordered list)
4. Current State (done / in_progress / blocked / next_action)
5. Files Touched (file | action | route status)
6. Target-Agent Adapter (Claude section vs GPT/Codex section)
7. Constraints (must / do not / approval needed)
8. Verification — how receiving agent proves successful resume

## Target-Agent Adapter

When handoff targets GPT/Codex:
- Entry: AGENTS.md + skills/README.md
- Project `skills/` takes precedence over `~/.codex/skills/`
- No hook enforcement — follow AGENTS.md compatibility rules
- Source of truth: `state/focus.md`, not chat memory
- Do not fork shared state

When handoff targets Claude Code:
- Entry: CLAUDE.md + .claude/commands/
- Hooks active: check_routing.py on Write, /apply gate on shared state
- Changelog required for system file changes
- Subagents via Agent tool, model: "sonnet" default

## After writing handoff file
Update `state/focus.md` Next Session Bootstrap with:
command / domain / must_read / stop_point / next_action / verification

## Legacy compatibility
`/checkpoint` → `/handoff any`
Old snapshot files in `outputs/session-snapshots/` remain valid.
