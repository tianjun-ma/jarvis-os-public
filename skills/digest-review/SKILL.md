---
name: digest-review
description: Review incoming digest notes into candidate actions without automatically writing long-term memory. Use when the user wants to process external reading, replay a digest date, or triage AI/backend/harness information.
---

# Digest Review

Use this skill as the Codex-native mirror of `.claude/commands/digest-review.md`.

## State Boundary

- `processed: true` on raw files means machine processed, not user internalized.
- Active digest artifacts live in `learn/outputs/notes/digest/`.
- User-reviewed digest artifacts move to `learn/outputs/notes/digest/archive/`.
- Do not add a `user_reviewed` field.

## Read First

- `state/jarvis/alignment.md` section 5
- `state/jarvis/learning.md`
- `state/focus.md`
- `learn/state.md`
- `outputs/sources-registry.md`
- The requested daily digest or note digest file

## Flow

1. If the user asks to replay a date, ignore raw `processed: true` and state that this is a replay.
2. Use a binary filter: `candidate` or `skip`.
3. Output at most Top 5 candidates per review session.
4. For each candidate, provide `source`, `core`, `apply`, and `action`.
5. Summarize skipped items by count and representative reasons only.
6. Propose source candidates, but do not write `outputs/sources-registry.md` unless the user explicitly approves or `/sources-evolve` promotes them.

## Candidate Criteria

A candidate must satisfy both:
- It overlaps with harness engineering, AI infra, backend infra, system design, prompt/system engineering, agent memory/eval/observability/gateway.
- It contains a substantive new signal, not just a version bump or already-registered repeat.

## Guardrails

- AI screens; Tianjun decides what enters durable state.
- "Learn X" is not an action. "Use X to improve Y" is an action.
- Preserve trace: original source -> extracted core -> concrete relevance -> next action.
- Keep output dense and human; avoid decorative self-check boilerplate.
