---
description: "审批工作流：Bot 提出文件修改方案 → 用户审批 → 执行。用于将非正式的'说明方案再执行'流程结构化。触发词：/apply、'帮我改X'、'需要审批'。"
---

# /apply — File Modification Approval Workflow

**Trigger words:** `/apply`, "需要审批", "走审批流程", "帮我改X然后执行"

---

## Design Philosophy

This skill formalizes the CLAUDE.md rule: *"任何模式下，新建/重写/修改用户文件前 → 必须说明理由和方案，用户 approve 后才执行。"*

Without a structured protocol, the approval step is easy to collapse — Bot presents a plan and immediately starts editing, or presents such a long explanation that the user loses track of what they're approving. `/apply` makes the gate explicit and the diff readable.

**Core principle:** User approves what will change, not just the intent.

---

## Execution Steps

### Step 0 — Routing Reachability Check (new files only)

If the change creates a **new file** (not edit existing), execute § 路由可达性自检 from CLAUDE.md Tier 4 BEFORE Step 2 TL;DR. Output one line:
```
[Routing Check] ✅ / ⏭️ / ⚠️ ...
```
If `⚠️ 需补路由`, the /apply diff in Step 2 must include the routing entry atomically with the file creation. Do not proceed to Step 2 until routing decision is made.

### Step 1 — Extract the change request

Identify from context:
- Which file(s) will be modified
- What change is being proposed
- Why (the justification)

If the request is ambiguous, ask one clarifying question before proceeding.

### Step 2 — Present the Approval Brief

**Mandatory first output:** Before presenting any diff or file content, output the TL;DR line. If the TL;DR is missing, the apply is malformed and must be regenerated.

Output this block and **stop**. Do not proceed until user confirms.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
/apply — 审批请求

TL;DR：[一句话——改了什么 + 为什么改]  ← 必填，第一行输出，禁止省略

文件：[path/to/file.md]
操作：[新建 / 追加 / 修改 / 删除]
原因：[一句话说明为什么要改]

变更内容：
[展示实际将写入的内容。如是修改，展示 before/after 对比：
  - 删除行以 "－" 标注
  - 新增行以 "＋" 标注]

UX 影响：
  原来：[用户视角，改之前会遇到什么问题，1-2句白话，不写技术原因]
  原因：[为什么会这样，1句，不用协议术语]
  改后：[用户能观察到什么不同，1-2句]
  验证：触发 [具体操作] → 预期出现 [X]；若仍出现 [Y] = 未生效

影响范围：[其他可能受影响的文件或系统（如有）]

回复「执行」确认 | 回复「取消」放弃 | 或直接修改方案
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 3 — Wait for explicit confirmation

**Accepted responses:**
- 「执行」/ 「confirm」/ 「ok」/ 「好」→ proceed
- 「1」（当 brief 中第一选项为执行时）→ proceed
- 「取消」/ 「cancel」/ 「不」→ abort, acknowledge with one line
- Modified instructions → revise the brief (go back to Step 2)

**Do NOT proceed** if user only says "yes" to a question without seeing the brief.

### Step 4 — Execute

After confirmation:
1. Execute the file operation
2. Report completion with one line: `✓ 已执行：[file] [操作]`
3. If this is part of a multi-file batch, apply **Stage Gate rule** (every 3 files, pause for confirmation)

### Step 5 — Post-execution Archive（drafts/ 来源文件）

If the executed file originated from `outputs/drafts/` OR any `{domain}/outputs/drafts/`
(career/outputs/drafts/, learn/outputs/drafts/, system/outputs/drafts/, coursework/outputs/drafts/):
1. Copy it to `archive/drafts/YYYY-MM/[filename]`
2. Delete the source file at its original path
3. Report: `✓ 归档：[filename] → archive/drafts/YYYY-MM/（源文件已删除）`

**禁止行为：** 不能省略归档步骤；不能只删除不归档（归档优先于删除）；不能只归档不删源文件
（移动 = 复制 + 删除，两步都必须执行）；域内 drafts/ 同样适用，不能遗漏。

---

## Batch /apply

When multiple files need modification:

1. Present ALL changes in one brief (grouped by file)
2. User can approve all at once or cherry-pick: "执行1和3，跳过2"
3. After execution, apply Quality Sampling: show actual output for ≥1 modified file

---

## Protocol Constraints

- **Never auto-execute** after presenting the brief. The gate is mandatory.
- **Diff format is required** for modifications — "I'll update the X section" is not sufficient. Show the actual text.
- **One brief per batch** — don't split a logically related change into multiple approvals to reduce friction.
- If the change is trivial (e.g., fixing a typo the user just identified), you may ask: "这个改动很小，要走 /apply 流程还是直接改？" — but only for genuinely trivial changes.
- **TL;DR 是必填首行，也是 Step 2 的硬性前置条件。** 格式固定为 `TL;DR: [一句话——改了什么 + 为什么改]`。Bot 必须在生成任何 diff/文件内容之前先输出 TL;DR。**自检规则：若审批请求中 TL;DR 缺失或出现在 diff 之后，该输出视为 malformed，必须重新生成。** 禁止行为：省略 TL;DR、将 TL;DR 移至 diff 之后、用原因字段内容替代 TL;DR。TL;DR 面向用户感受；原因字段面向系统逻辑，两者不可互换。
- **UX 影响是必填字段**（纯基础设施变更如路由更新可简化为一行，但不能省略）。目的不是记录文件改了什么，而是告诉用户这次改动对他们的实际使用意味着什么。

---

## Edge Cases

**User says "just do it" / "直接改":**
Treat as implicit approval if they've already seen the plan in conversation context. If the change hasn't been described yet, still present the brief first.

**File doesn't exist yet (new file):**
Show the full file content in the brief. No before/after needed, just the complete proposed content.

**Change involves config files or CLAUDE.md:**
Always require explicit 「执行」— never treat implicit approval as sufficient for system-level files.

**用户回复数字（"1" / "2" / "3"）:**
数字回复 = "yes / 确认全部"语义，**不是**"选择第 N 个选项"的序号。当 Bot 展示多个 diff 等待审批时，用户回复 "1" → approve all，全部执行。
若 Bot 真的需要让用户选择编号，必须在 brief 中显式说明：「回复数字 N 执行第 N 个，回复"全部"执行所有」。否则默认按"approve all"解释。
**来源：** learning.md [2026-04-21] — 用户在 multi-diff brief 后回 "1" 实际意图是 approve all 但 Bot 误解为"只执行第 1 个"。
