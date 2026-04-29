---
description: "Skill 创建五步审批协议：搜索→必要性→设计草稿→审批→注册。任何新建 skill 前必须走此协议，禁止跳过。触发词：/skill-design、'我想创建一个skill'、'新建skill'。"
---

# /skill-design — Skill Creation Vetting Protocol

**Trigger words:** `/skill-design`, "我想创建一个skill", "新建skill", "建一个命令", "需要一个新的协议"

---

## ⚠️ Behavioral Anchor — Read Before Executing

**The very first visible output you produce after /skill-design triggers must be the `[/skill-design — Vetted Draft]` box from Step 3 Output.**

Steps 1-3 are a silent internal loop. Run them in your head, then write the consolidated result. You do NOT output anything until you have completed all of Step 3 including Devil's Advocate.

**Self-catch — if you find yourself doing any of these, STOP and restart:**
- Outputting search results: "I found the following similar skills..."
- Showing a raw draft: "Here's my initial design, let me self-question..."
- Asking for permission between steps: "Should I continue to Step 2?"
- Asking the user to prompt the next sub-step

Any of the above = protocol violation. Restart from the beginning of the internal loop.

---

## Design Philosophy

Skills accumulate. Without a gate, every session that encounters friction spawns a new skill to handle it. After enough sessions, the skill library becomes bloated with overlapping, redundant, or single-use commands that nobody triggers correctly.

The gate serves three purposes:
1. **Prevent duplication** — existing skills may already cover the need, or can be extended
2. **Ensure quality** — a skill designed under time pressure is often worse than a deliberate one
3. **Create a paper trail** — why each skill was created, so future-you can evaluate whether to keep it

**This protocol applies to ALL new skills, including ones created by the Bot itself.**

---

## Execution Model

**Steps 1–3 run internally in one pass. No intermediate output. No waiting for user confirmation.**

Bot searches, evaluates, drafts, self-questions, and debates internally — then surfaces ONE vetted result. The user reviews the final product, not the process.

If the above is not clear: your entire internal process produces zero visible output. The Vetted Draft box IS the output.

Only two user-facing checkpoints exist:
- **Step 4** — Approval (the /apply gate)
- **Step 5** — Registration confirmation

---

## The Five Steps

### Steps 1–3 — Internal Loop（内部执行，不输出）

#### Step 1 — Search（内部）

Run both searches silently. Store results for Step 3 summary.

**Internal search:**
- Scan `.claude/commands/` for similar functionality
- Check trigger words: do any existing skills share natural trigger vocabulary with the proposed skill? (e.g. proposing `/deploy` when `/push-deploy` exists → collision risk)

**External search (WebSearch) — ⚠️ 必须调用 WebSearch tool，不可用对话记忆代替：**
- `[skill purpose] Claude Code skill`
- `[skill purpose] site:github.com claude commands`
- Check skillsmp.com and skills.sh

**Self-catch：** 写"外部参考"字段之前，确认 WebSearch tool 已被调用。
若发现自己在用上下文记忆填写外部参考 → STOP，先调用 WebSearch。

**Internal decision:**
- If existing skill fully covers the need → propose extending it. Surface in Step 3 output as blocking recommendation.
- If partial overlap → note which parts to differentiate.
- If nothing found → proceed.

#### Step 2 — Necessity Evaluation（内部）

Answer three questions silently. Store verdict for Step 3 summary.

| 问题 | 评估标准 |
|------|---------|
| 频率 | 这个场景多久出现一次？（每天 / 每周 / 偶尔 / 一次性） |
| 替代 | 没有这个 skill，用户需要多少额外步骤？（真实摩擦点？） |
| 范围 | 特定情境 vs 通用模式？能否改写成 CLAUDE.md 规则代替？ |

**Internal decision:**
- If frequency is one-time or alternative is trivial → recommend abandoning. Surface in Step 3 output.
- If this could be a CLAUDE.md rule instead of a skill → flag it.

#### Step 3 — Design Draft + Self-Questioning + Devil's Advocate（内部）

Run in sequence internally:

1. **Write the draft** — full skill spec, no file created yet
2. **Self-questioning table** — challenge each assumption
3. **Devil's Advocate round** — take the strongest opposing position against your own design; identify the 1–2 points most likely to be wrong or missing; resolve or accept the tradeoff
4. **Frontmatter check** — make an explicit decision on:
   - `user-invocable: false` needed? (background-only skills)
   - `allowed-tools:` restriction needed? (skills with side effects)
   - Will SKILL.md exceed ~300 lines? If yes, flag for splitting into reference files.
5. **Only then** → produce the single consolidated output below

---

### Step 3 Output — Single Consolidated Result

```
────────────────────────────────────────────────
[/skill-design — Vetted Draft]

搜索：内部已有 [X | 无] | 外部参考 [Y | 无] | 触发词冲突 [有: Z | 无]
必要性：频率 [...] | 替代成本 [...] → 建议 [新建 | 并入 /X | 放弃: 原因]

（若建议并入或放弃 → 到此结束，除非用户明确说继续）

══════════════════════════════════════════════
名称：/[name]
Description（系统提示用）：[一句话，触发词明确]

触发词：[list]
不触发场景：[明确排除，防止误触发]

核心步骤：
  Step 1 — [动作]
  Step 2 — [动作]
  ...

关键约束：
  - [必须做的]
  - [禁止做的]

与现有 skills 的关系：[如何区分 /plan vs /retro vs 这个]

Frontmatter 决策：user-invocable [true/false] | allowed-tools [none/list] | size [~X lines, OK / flag: needs split]

自检：
  ✅ [assumption] → holds / adjusted: X
  ✅ [edge case] → handled by Y
  ⚠️ [risk] → trimmed to Z

Devil's Advocate：
  ❓ [最可能被驳倒的点1] → 应对：[...]
  ❓ [最可能被驳倒的点2] → 应对：[...]
══════════════════════════════════════════════

回复「执行」进入审批 | 或直接说明调整点
────────────────────────────────────────────────
```

---

### Step 4 — Approval（审批）

Walk the `/apply` protocol for the actual file creation:

```
/apply — 审批请求

文件：.claude/commands/[name].md
操作：新建
内容预览：[展示完整文件内容]

UX 影响：
  原来：[没有这个 skill 时，用户需要多步手动操作或无法完成]
  原因：[白话说明为什么缺这个 skill 会产生摩擦]
  改后：[触发词生效后，用户体验到什么不同]
  验证：输入 /[name] → 预期出现 [X]；若无响应或响应错误 = 未生效

回复「执行」确认创建
```

### Step 5 — Register（注册）

After file creation, immediately:

1. Check if WORKSPACE.md has a commands routing section → update if yes
2. Add entry to `logs/changelog.md`:
   ```
   YYYY-MM-DD-#N | skill: 新建 /[name] | 原因: [一句话] | 已过 skill-design ✓
   ```
3. Confirm: `✓ /[name] 已创建并注册`
4. → /tldr 摘要（格式见 tldr.md，auto-detect ux 模式）

---

## Exemptions

The following do NOT require skill-design:
- Updating/fixing an existing skill (use `/apply` directly)
- One-session throwaway prompts that won't be saved as files
- System-requested skills from `/memorize` or repair workflows (but still log in changelog)

---

## Protocol Constraints

- **Steps 1–3 are internal.** No intermediate output, no user confirmation between them. Bot runs the full loop and surfaces one vetted result.
- **Search is non-negotiable.** Even if you're "sure" nothing exists, Step 1 must run.
- **Devil's Advocate is non-negotiable.** Bot must identify and resolve the top 1–2 failure points before presenting.
- **Steps must be sequential.** Cannot jump from Step 1 to Step 4.
- **Bot-initiated skill creation** also requires this gate — Bot must propose, not execute.
- **Changelog entry is required** even for small skills. The paper trail is the point.
