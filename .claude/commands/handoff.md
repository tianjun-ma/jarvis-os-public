# /handoff — Cross-Agent Execution Transfer

> Canonical replacement for /checkpoint. Transfers execution ownership between Claude Code and GPT/Codex without requiring the user to re-explain context.
>
> Legacy alias: `/checkpoint` → `/handoff any`

**Trigger words:** `/handoff`, `/handoff to-claude`, `/handoff to-gpt`, `/handoff any`, "交给gpt", "交给claude", "切换agent", "/checkpoint"

---

## Modes

| Mode | When to use |
|---|---|
| `to-claude` | Handing off to Claude Code — emphasise hooks, /apply gate, .claude/commands |
| `to-gpt` | Handing off to GPT/Codex — emphasise AGENTS.md, skills/, no hook runtime |
| `any` | Model-neutral handoff (same as old /checkpoint behaviour) |

Default when no mode given: infer from conversation context; if unclear → `any`.

---

## Output File

```
outputs/session-snapshots/YYYY-MM-DD-handoff-to-[target]-[topic].md
```

Same directory as /checkpoint snapshots — full backward compatibility.

---

## Execution Steps

### Step 1 — Read current state

```
state/focus.md          → active stop point + P1 todos
{domain}/state.md       → domain-specific continuation
logs/daily/[today].md   → today's session events
```

### Step 2 — Collect session delta

From current conversation context, synthesise (do not copy-paste):
- What was accomplished this session
- What is in-progress or blocked
- What files were touched (with route status)
- Any protocol patches or temporary decisions made

### Step 3 — Write handoff file

```markdown
# Jarvis Handoff — [topic]

> Created: YYYY-MM-DD | From: [Claude/GPT] | To: [Claude/GPT/Any]

## Target
- from: [Claude Code / GPT-Codex]
- to: [Claude Code / GPT-Codex / Any]
- domain: [career / learn / system / coursework / free]
- objective: [one sentence — what the next agent must accomplish]

## Boot Command
/boot [domain]
按 state/focus.md 的 Next Session Bootstrap 恢复，不要重新规划。

## Must Read (ordered)
1. state/focus.md § Next Session Bootstrap
2. {domain}/state.md
3. [any session-specific files needed]

## Current State
- done: [bulleted list]
- in_progress: [bulleted list]
- blocked: [item + reason]
- next_action: [exact first step the receiving agent should take]

## Files Touched This Session
| file | action | route status |
|---|---|---|
| ... | created/modified/read | reachable from [entry point] |

## Target-Agent Adapter

### If receiving agent is Claude Code
- Entry: CLAUDE.md + .claude/commands/
- Respect hooks: check_routing.py fires on Write; /apply gate requires "执行" before writing shared state
- Use subagents via Agent tool with model: "sonnet" default
- Changelog entry required for any system file change

### If receiving agent is GPT / Codex
- Entry: AGENTS.md + skills/README.md
- Project skills/ takes precedence over ~/.codex/skills/
- No hook enforcement — rely on AGENTS.md compatibility rules
- Use state/focus.md as source of truth, not chat memory
- Do not fork shared state: write to existing domain outputs/, not new files

## Constraints
- must: [list]
- do not: [list]
- approval needed for: [shared state files, CLAUDE.md, AGENTS.md, WORKSPACE.md]

## Verification
Receiving agent proves successful resume by:
1. Stating the active stop_point without user re-explaining
2. Stating the next_action
3. Confirming which must_read files were loaded
```

### Step 4 — Update state/focus.md

Add or update the `Next Session Bootstrap` block with:
- command, domain, must_read, stop_point, next_action, verification

### Step 5 — Confirm to user

Output a 3-line summary:
```
Handoff written: [file path]
Target: [to-claude/to-gpt/any]
Next agent entry: /boot [domain] + read [file path]
```

---

## Difference from /checkpoint

| | /checkpoint (legacy) | /handoff |
|---|---|---|
| Model-awareness | No | Yes — adapter section per target |
| Mode | Single | to-claude / to-gpt / any |
| Bootstrap update | Optional | Step 4 required |
| Canonical | ❌ (deprecated) | ✅ |

`/checkpoint` is now a legacy alias. New sessions should use `/handoff`.
