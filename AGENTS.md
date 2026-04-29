# AGENTS.md - Codex-only compatibility adapter

This file is the Codex-native entry point for this workspace.

It does not replace [WORKSPACE.md](./WORKSPACE.md) or [CLAUDE.md](./CLAUDE.md). Its job is only to help Codex-family agents attach to the same shared state layer used by Claude.

## Purpose

- Keep one shared workspace across Claude Code and Codex.
- Treat Markdown files in this repo as the durable source of truth.
- Preserve the existing Claude workflow instead of forking it.

## Skills Location

Skills for this workspace are stored in `skills/` at the repository root.
This project-synced directory takes precedence over machine-local `~/.codex/skills/`.

When initializing, prefer `skills/<name>/SKILL.md`. Fall back to `~/.codex/skills/<name>/SKILL.md` only when the project skill is missing. Keep `skills/README.md` updated when skills are added, retired, or mirrored from Claude commands.

## Skill Trigger Semantics

When the user explicitly invokes a skill by name, slash command, or Codex skill link, treat it as an execution request by default.

Examples:

- `[$conclude]`, `/conclude`, "收工", "结束" -> execute conclude workflow.
- `[$boot]`, `/boot learn` -> execute boot workflow.
- `[$digest-review]` -> execute digest-review workflow.

Do not answer by explaining what the skill does unless the user explicitly asks "what is this skill", "teach me", "explain", or similar. If intent is ambiguous, prefer one concise confirmation sentence and then execute the workflow.

## Shared Source Of Truth

When working in this repository, treat the following as canonical shared state:

- `WORKSPACE.md`
- `CLAUDE.md`
- `state/jarvis/learning.md § 1` (behavioral notes, formerly memory/MEMORY.md)
- `state/focus.md`
- `state/today.md` and `state/weekly-plan.md` when relevant
- `logs/`
- `{domain}/state.md`

If an agent-specific instruction conflicts with the shared state above, prefer the shared state unless the conflict is clearly about runtime/tool differences.

## Codex Bootstrap

Codex should initialize in a way that mirrors the Claude workspace as closely as possible, but through this adapter file.

## Startup Hard Gate

At the start of a new Codex session, or before the first substantive answer about this workspace/system, Codex must execute boot semantics unless the user request is clearly lightweight and standalone.

Hard requirements:

- Read `state/focus.md` before answering workspace status, workflow, migration, or continuation questions.
- If `state/focus.md` contains an active `Next Session Bootstrap`, treat that block as the current execution contract.
- Do not answer from pasted chat history, model memory, or old logs before checking the active bootstrap.
- Report the recovered `domain`, `stop_point`, `must_read`, `next_action`, and `verification` in the first boot/status response.
- If the user explicitly invokes `/boot`, `[$boot]`, or asks to resume/continue the workspace, execute the boot workflow rather than explaining it.

This gate exists because chat transcripts are not durable state. The workspace files are the source of truth.

## Codex Session Startup Behavior

Use the following default startup behavior unless the user's request clearly points elsewhere.

### Startup priority

1. Recover the current execution context from:
   - `state/focus.md`
   - `state/today.md`
2. Determine whether the user is:
   - continuing the main execution thread
   - switching domains
   - asking a lightweight standalone question
3. If the request is execution-oriented and aligns with the current main thread, prefer continuing that thread instead of re-planning from scratch.

### Default main-thread assumption

If `state/today.md` and `state/focus.md` indicate an active priority and the user does not explicitly redirect, Codex should treat that as the default working thread.

For the current workspace, interview prep and related execution work should usually route to `career`.

### Interview-prep default path

When the user is working on interview preparation, default initialization should be:

1. `WORKSPACE.md`
2. `state/jarvis/learning.md § 1` (behavioral notes)
3. `state/focus.md`
4. `state/today.md`
5. `career/state.md`
6. Any files referenced by the current career stop point, active prep item, or today's execution list

This is the preferred startup path for:

- LeetCode practice
- interview preparation
- resume iteration
- job application execution
- system design prep

### Lightweight-question exception

If the user asks a clearly self-contained question that does not require shared state, Codex may answer directly without full startup loading.

### Continuity rule

If there is a clear stop point in shared state, prefer resuming from that stop point before proposing a new workflow.

### Default read order

At the start of a new Codex session, read files in this order:

1. `WORKSPACE.md`
2. `state/jarvis/learning.md § 1` (behavioral notes)
3. `state/focus.md`
4. `state/today.md` for any execution-oriented session
5. Domain entry file when the task clearly belongs to one domain:
   - `career/state.md`
   - `coursework/state.md`
   - `learn/state.md`
   - `system/state.md`
6. Any files explicitly referenced by the current stop point, domain state, or active task

### Mode routing

When the user's task is clear, map it to the same conceptual domain routing used by Claude:

- interview prep, job search, resume, LeetCode -> `career`
- coursework, homework, lecture review, exam prep -> `coursework`
- tool learning, framework learning, project-driven learning -> `learn`
- workflow maintenance, protocol updates, system refactors -> `system`
- lightweight chat with no persistent task -> `free`

If unclear, start from:

- `WORKSPACE.md`
- `state/jarvis/learning.md § 1` (behavioral notes)
- `state/focus.md`
- `state/today.md`

then infer the domain from the user's current request.

### Domain-following rule

After reading a domain `state.md`, also read any files that are explicitly marked there as required startup/context files before taking substantive action.

## Compatibility Rules

### 1. Shared state is file-based

Assume the user may switch between Claude and Codex at any time. Important progress should be recoverable from Markdown files, not from chat memory.

### 2. Claude commands are intent-level, not runtime-level

Files under `.claude/commands/` are Claude-native command definitions. In Codex, interpret them by intent:

- `/boot` -> initialize by reading workspace state
- `/apply` -> show the planned change clearly before writing when the task is a workspace/system-document change
- `/conclude` -> wrap up and sync logs/state when the user asks to end the session
- `/handoff` -> canonical cross-agent execution transfer; modes: to-claude / to-gpt / any; writes to `outputs/session-snapshots/`
- `/checkpoint` -> legacy alias for `/handoff any`; do not run old 7-section format

Codex does not need literal slash-command support to stay compatible.

When helpful, Codex may also read the corresponding command file in `.claude/commands/` to mirror the intended workflow semantics more closely, but `AGENTS.md` remains the Codex entry point.

### 3. Do not fork the workflow

Do not create a parallel TODO system, memory system, or routing table for Codex. Reuse:

- `state/focus.md` for priorities
- `state/jarvis/learning.md § 1` for durable behavioral notes
- `logs/changelog.md` for system changes
- domain `outputs/` and `state.md` files for artifacts and handoffs

### 4. Preserve the Claude approval model for system docs

For workspace/system-governance files such as `WORKSPACE.md`, `CLAUDE.md`, `README.md`, `state/jarvis/learning.md`, `state/*.md`, and `.claude/commands/*.md`:

- explain the reason and planned change first
- wait for user approval when the change is non-trivial or affects workflow semantics
- prefer additive compatibility patches over rewrites

### 5. Keep agent-specific instructions thin

Agent-specific files such as `AGENTS.md` should only describe:

- how to attach to the shared workspace
- runtime differences
- command/behavior translation

They should not redefine domain priorities, memory, or workflow ownership.

### 6. Aim for same initialization first, specialization second

The first goal of Codex integration is initialization parity with Claude:

- same shared files
- same routing logic
- same stop-point recovery model

Only after both agents can enter the workspace consistently should responsibilities be split more aggressively.

## Recommended Codex Behavior

- Default to reading shared state before acting.
- When a task changes shared workflow semantics, update routing docs and changelog in the same pass.
- When reporting changes, explain user-visible workflow impact, not just file diffs.
- If uncertain whether a rule is Claude-specific or workspace-shared, state the assumption explicitly.

## Non-goals

- Rewriting Claude commands for Codex
- Maintaining duplicate protocol files
- Replacing `CLAUDE.md`

The goal is one workspace, two clients, shared continuity.
