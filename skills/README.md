# Project Skills Inventory

> Canonical Codex skill layer for this workspace. These skills are synced with the project so a Codex-family agent can attach to Jarvis OS without relying on machine-local `~/.codex/skills/`.

## Loading Rule

- Prefer `skills/<name>/SKILL.md` in this project.
- Fall back to `~/.codex/skills/<name>/SKILL.md` only when a project skill is missing.
- Treat `.claude/commands/*.md` as Claude-native command definitions and mirror them by intent, not by runtime syntax.
- Do not fork shared state. Durable state remains in `WORKSPACE.md`, `state/`, `state/jarvis/`, `logs/`, and domain `state.md` files.

## Active Skills

| Skill | Source | Status |
|---|---|---|
| algo-prep | Codex local | Active |
| apply | Codex local | Active |
| autorun | Codex local | Active |
| boot | Codex local | Active |
| checkpoint | Codex local | Legacy alias for `/handoff any`; retained for backward compatibility |
| handoff | Codex local | Active; canonical cross-agent transfer — modes: to-claude / to-gpt / any |
| conclude | Codex local | Active |
| diagnose | Codex local | Active |
| digest-review | Codex local | Active; must follow the state-machine contract in `.claude/commands/digest-review.md` |
| jd | Codex local | Active |
| job-apply | Codex local | Active |
| job-search | Codex local | Active |
| log | Codex local | Active |
| note | Codex local | Active |
| pace | Codex local | Active |
| pilot | Codex local | Active |
| plan | Codex local | Active |
| queue | Codex local | Active |
| recenter | Mirrored from Claude command | Active |
| resume | Codex local | Active |
| retro | Codex local | Active |
| scan | Codex local | Active |
| sem-cal | Codex local | Active |
| skill-design | Codex local | Active |
| solve | Codex local | Active |
| sources-evolve | Codex local | Active |
| spiral | Mirrored from Claude command | Active |
| sync | Codex local | Active |
| sys-update | Codex local | Active |
| teach | Codex local | Active |
| term-scan | Mirrored from Claude command | Active |
| think | Codex local | Active |
| tldr | Codex local | Active |
| update-resume | Mirrored from Claude command | Active |
| visualize | Codex local | Active |

## Excluded Or Retired

| Name | Reason |
|---|---|
| `.system` | Codex bundled system skills; not project-owned. |
| gws-docs-slides | Retired in the workspace after governance audit; use direct `gws` CLI when needed. |
| gws-schema | Retired in the workspace after governance audit. |
| gws-sheets | Retired in the workspace after governance audit. |
| save | Deprecated by `/conclude`; do not migrate as active. |
| memorize | Deprecated since 2026-03-18; historical deprecation reference only. |

## Migration Notes

- Migrated on 2026-04-28 as part of Jarvis OS industrialization.
- This inventory is the first stop when a future agent asks "where is the skill?".
- If a skill is added, retired, or renamed, update this file, `WORKSPACE.md`, and `logs/changelog.md` in the same session.
