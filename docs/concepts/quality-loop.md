# Concept: Quality Loop (Evaluator-Optimizer Pattern)

> Source: Anthropic "Building Effective Agents" § Evaluator-Optimizer, CC Hooks PostToolUse

## The Pattern

An agent runs a task, a validator checks the output, and if the output fails validation, the error description flows back into the agent's context — triggering automatic self-correction without human intervention.

```
Agent runs task
  → PostToolUse hook validates output against schema
      PASS → continue
      FAIL → return additionalContext: "field X missing, expected format Y"
           → agent receives feedback, revises output, re-runs
```

This is Anthropic's **Evaluator-Optimizer** workflow applied at the hook level.

## Why This Matters for Jarvis

The digest pipeline is the canonical example of what happens *without* a quality loop:

1. User defines output format (4 fields, ≤5 candidates)
2. `/digest-review` runs and produces output in wrong format
3. User notices and recalibrates
4. Repeat indefinitely

With a quality loop:

1. User defines `DigestSchema` (Pydantic model with required fields)
2. PostToolUse hook validates every `/digest-review` output
3. On schema mismatch → `additionalContext` with specific errors → agent self-corrects
4. User sees only schema-valid output

## Implementation Sketch

```python
# PostToolUse hook for digest-review
from pydantic import BaseModel, ValidationError
from typing import Literal

class DigestEntry(BaseModel):
    source: str           # 来源
    core_content: str     # 核心内容
    apply_to_system: str  # Apply 到你系统
    action_item: str      # 行动项

class DigestOutput(BaseModel):
    verdict: Literal["candidate", "skip"]
    entries: list[DigestEntry]
    candidate_count: int  # must be ≤ 5

def validate_digest(output_text: str) -> list[str]:
    # parse + validate; return list of error strings
    ...
```

If `errors` is non-empty, the hook returns:
```json
{ "additionalContext": "Digest output invalid: missing 'apply_to_system' in entry 2. Re-run with correct format." }
```

## Key Properties

- **Non-blocking by default** — PostToolUse cannot stop execution, only inject feedback
- **Self-healing** — model sees specific error, corrects, re-runs
- **No human in the loop** — format compliance becomes automatic
- **Auditable** — all validation errors can be logged

## Broader Applications in Jarvis

| Output type | Schema to enforce |
|---|---|
| `/digest-review` | 4 required fields, ≤5 candidates |
| `/conclude` daily log | Next Session Bootstrap block present |
| `/handoff` | Required sections: target, must_read, current_state, verification |
| `/checkpoint` | Required fields: topic, stop_point, next_action |
