---
name: update-resume
description: Update resume artifacts with source verification. Use when the user asks to update a resume, add a project to a resume, turn recent shipped work into bullets, or revise resume claims.
---

# Update Resume

Use this skill to prevent hallucinated resume claims.

## Workflow

1. Gather context from `career/state.md`, the target resume file, and recent `logs/daily/` entries unless the user names the exact change.
2. For every factual claim, verify there is direct evidence in this session or in a durable workspace file.
3. Drop unsupported claims entirely; do not write them with an "unverified" label.
4. Generate a file-level diff with old and new text before editing.
5. Apply only after explicit user approval.
6. Update the relevant career state and changelog after edits land.

## Claim Rules

- Write what shipped, not what was merely planned.
- Prefer concrete artifacts, tests, deployments, rows, routes, or commits.
- Avoid vague "architected" claims unless the architecture decision is documented.
- Match the density and style of the existing resume.
- Course repo commits must not include AI co-author signatures.

## Lightweight Mode

If the user asks for a small exact wording change, skip broad discovery. Verification still applies when the wording includes a factual project or technology claim.
