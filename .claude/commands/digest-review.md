---
description: "个性化信息消化：读取 raw digest + workspace context，输出候选行动，不默认写长期记忆"
---

# /digest-review — 信息 Pipeline 第二层（LLM 加工）

## Contract

Raw collectors may run on their own. This skill is the stateful review layer and is manual by default.

Core boundary:
- `processed: true` on raw files only means a machine has converted raw material into a digest artifact.
- It does not mean Tianjun reviewed, accepted, registered, or internalized the content.
- Long-term writes require explicit user confirmation or `/sources-evolve`.

## State Machine

| State | Meaning | Allowed next step |
|---|---|---|
| `raw_collected` | Raw feed/video/newsletter material exists. | LLM review |
| `ai_screened` | LLM produced candidate digest output. | User accept / skip |
| `user_accepted` | User explicitly wants to keep or act on the item. | Register / execute / archive |
| `registered` | Source or decision is written to a durable registry/state file. | Future boot/use |
| `internalized` | User can state what it is, why it matters, and where it will be used. | Consumed/archive |

Active digest files stay in `learn/outputs/notes/digest/`. After user review, move them to `learn/outputs/notes/digest/archive/`. Do not add a `user_reviewed` field.

## Read First

- `state/jarvis/alignment.md § 5` — information curation constitution
- `state/jarvis/learning.md` — behavior corrections and learn-domain filters
- `state/focus.md` — current P1 and stop point
- `learn/state.md` — learn domain status
- `outputs/sources-registry.md` — current source registry
- Relevant files under `learn/outputs/daily-digest/` and `learn/outputs/notes/digest/`

## Input Selection

Default mode:
- Review unarchived digest files in `learn/outputs/notes/digest/`.
- If no digest file exists for the requested date, read the matching raw file in `learn/outputs/daily-digest/`.

Replay mode:
- If the user asks to re-run a date, ignore raw `processed: true` and review that date again.
- Label the output as replay so later agents know the old review was superseded.

## Filter

Use a binary filter. There is no middle bucket.

`candidate` requires both:
- Research-direction overlap: harness engineering, AI infra, backend infra, system design, prompt/system engineering, agent memory/eval/observability/gateway.
- Substantive new signal: new repo, new architecture pattern, new source, or useful analysis. Version bumps and already-registered repeats do not qualify.

`skip`:
- Consumer product news, generic CLI churn, unrelated niche repos, personal trivia, duplicated releases, or anything with no clear apply path.

## Output Shape

Default output is Top 5 candidates per review session. Extra matching items are counted in a short overflow line, not expanded.

For each candidate, output exactly these fields:

```markdown
### [Name]
- source: [where it came from and source layer]
- core: [what it is, in 1-2 sentences]
- apply: [where it connects to this workspace or current research direction]
- action: [one concrete next action, or "none now" if it is only a source candidate]
```

For skipped items, output only a compact count and up to three representative reasons.

## Registry Gate

This skill may propose source candidates, but it does not write to `outputs/sources-registry.md` by default.

Write is allowed only when:
- the user explicitly says to write/register/add it, or
- `/sources-evolve` promotes the source after its own review.

When proposing source changes, use:

```markdown
## Source Candidates
| Name | URL | Proposed section | Why | Status |
|---|---|---|---|---|
| ... | ... | Candidate | ... | needs approval |
```

## Digest File Write

If producing a digest artifact, write or update:

`learn/outputs/notes/digest/YYYY-MM-DD-digest.md`

Required frontmatter:

```yaml
---
digest_state: ai_screened
review_mode: normal # or replay
source_raw: learn/outputs/daily-digest/YYYY-MM-DD.md
review_date: YYYY-MM-DD
---
```

Do not mark this as internalized. Internalization is proven only by the user's three-sentence output or by follow-up execution.

## Rules

- Say when the review is replaying an already processed date.
- Keep user-facing output dense and human: no decorative borders, no robot self-check boilerplate.
- "Learn X" is not an action. "Use X to improve Y" is an action.
- Every candidate must preserve the full trace: original source -> extracted core -> concrete relevance -> next action.
- If visualization or compression is requested, change layout only; do not drop source/core/apply/action.
