---
description: "更新 resume-en.tex：从 career/state.md 和近期 daily logs 提取已完成项目，强制 source verification 防幻觉，生成 LaTeX diff 走 /apply 审批，可选同步 resume-zh.tex。触发词：/update-resume、更新简历、把X写进简历、简历加上X、resume更新。"
---

# /update-resume — Resume Update with Source Verification

**触发词：** `/update-resume`、"更新简历"、"把 X 写进简历"、"简历加上 X"、"resume 更新"

**不触发场景：**
- JD 匹配分析 → `/jd`
- 简历从零重写（用户明确说整体重写）
- 只改格式/排版不加内容 → 直接 `/apply`

---

## Design Philosophy

The only dangerous operation in resume editing is writing something that didn't happen. Every resume update therefore follows one rule: **no bullet enters the file without a traceable source in this session.** "I think this project did X" is not a source. A file path, a daily log line, or a Bash output is.

The second problem this skill solves is discovery: without a structured gather step, updates rely on the user remembering what changed since the last resume update. The gather step reads the canonical records so nothing ships or gets dropped by accident.

---

## Step 1 — Context Gather

Read these files to discover candidates since the last resume update:

```
Read: career/state.md          → last-updated timestamp + 域内待办 ✅ items
Read: career/resume/resume-en.tex → current content (understand what's already there)
Grep: logs/daily/ last 14 days   → lines containing "shipped / ✅ / All TC passed / commit / autograder"
```

Output a **candidate list** — one line per item, with source reference:

```
候选项：
  1. [CS425 MP3] Strict 2PL + Wound-Wait + 2PC, 8/8 tests pass
     来源：logs/daily/2026-04-27.md § "[23:00] CS425 MP3"
  2. [CS411 CP2] FULLTEXT search, Cloud Run deploy
     来源：logs/daily/2026-04-27.md § "[late-night-2]" + routes/ ls output
  ...
```

If the user directly told you what to add (e.g., "把 MP3 写进去"), skip the gather and go straight to Step 2 with those items.

---

## Step 2 — Verification Gate

For each candidate, run a **binary check** before writing a single word:

> "Does this session contain a Read/Grep/Bash result that directly supports this specific claim?"

| Evidence type | Counts as verified |
|---|---|
| Daily log line with "✅ / shipped / All TC passed" | ✅ |
| Actual source code file or routes listing | ✅ |
| Autograder/Gradescope submission record | ✅ |
| Git commit hash mentioned in log | ✅ |
| "I think / probably / should have" — anything vague | ❌ |
| Course name without completion record | ❌ |
| Technology name without evidence of actual use | ❌ |

**On failure:** Drop the item entirely — do not write it, do not mark it `[未验证]`. If the user specifically requested it, flag: `⚠️ [item] — 找不到本 session 的完成记录，建议先确认再加。`

**Pending items** (code done but not yet submitted/graded): write as normal bullet but add `% pending submission` as a comment in the diff — user decides whether to keep.

---

## Step 3 — Diff Generation

For each verified item, generate a LaTeX edit. Format exactly:

```
文件：career/resume/resume-en.tex

--- 修改 1: [描述] ---
OLD:
  <exact LaTeX old_string, including surrounding context for uniqueness>

NEW:
  <exact LaTeX new_string>

来源：[file:line or log entry]
```

Rules for writing good bullets:
- Lead with what was built, not what was learned
- Verb + concrete artifact + measurable scope (rows, nodes, tests, routes)
- No "designed" or "architected" without specifics — prefer "built", "shipped", "implemented", "deployed"
- One bullet = one cohesive system component or decision, not a list of technologies
- Match the density and style of existing bullets in resume-en.tex

---

## Step 4 — /apply Gate

Show all diffs at once. Wait for user to reply 「执行」before editing resume-en.tex.

Do not split into multiple rounds of confirmation — show all proposed changes together so the user can approve or adjust in one pass.

---

## Step 5 — Wrap-up

After edits land:

1. Ask: "要不要同步更新 `resume-zh.tex`？（回复"是"我来翻译对应 bullet）"
2. Update `career/state.md` — change the "上次更新" timestamp in the file header
3. Append to `logs/changelog.md`:
   ```
   [date]-#[N] | resume-en.tex: 更新 [N] 条 bullet ([items]) | /update-resume ✓
   ```

---

## Lightweight Mode

If the user says something like "就改一行" or specifies an exact change without needing discovery, skip Steps 1–2 and go directly to Step 3. The verification rule still applies — if the change involves a factual claim about a project or technology, ask for the source inline before writing.
