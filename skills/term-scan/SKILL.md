---
name: term-scan
description: Diagnose missing prerequisite terms before teaching or tool-learning explanations. Use inside teach or spiral when the next explanation contains several unfamiliar concepts, symbols, APIs, or analogies.
---

# Term Scan

Use this skill as a lightweight prerequisite check. It is embedded inside teaching or spiral work; it is not a standalone learning plan.

## Workflow

1. Extract knowledge units from the next explanation.
2. Split them into analogy references and content terms.
3. Ask the user for a compact Y / unsure / N check when three or more terms may be unfamiliar.
4. For unknown analogy references, replace the analogy instead of teaching the analogy itself.
5. For unknown content terms, classify each as weak or strong dependency.
6. Inline weak dependencies in one sentence.
7. For blocking strong dependencies, run a mini teaching block: definition, local importance, example, common confusion, one-sentence check.

## Guardrails

- Do not turn a term scan into a full lesson unless the user asks.
- Do not repeat terms already established in the current session.
- Suppress automatic triggering after two consecutive scans to avoid overload.
- User override wins: if the user says a term is worth deep learning, promote it.
