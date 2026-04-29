---
description: "会话契约：声明本次对话范围（最多3项），防止任务爆炸。触发词：/plan、'制定今天的计划'、'本次做什么'、mid-session 范围重置。"
---

# /plan — Session Contract

**Trigger words:** `/plan`, "制定今天的计划", "本次做什么", "重新规划", "范围太大了"

---

## Design Philosophy

**Core problem:** Conversations start focused but gradually absorb new tasks until scope is unmanageable. The AI treats adding a 10th task with the same compliance as adding a 1st. There is no cost to scope expansion in the moment, but a high cost at closing.

**Solution:** A declared session contract that acts as a filter, not just a tracker. New tasks must explicitly apply to be added. Tasks outside scope have a default destination (focus.md), not a default action (execute now).

**Key insight:** The contract doesn't prevent ideas — it routes them. "记入待办" is not a rejection, it's deferred execution with a written address.

---

## Execution Steps

### Step 1 — Inventory current intent

Extract from conversation context (or ask if ambiguous):
- What does the user want to accomplish this session?
- Are there any hard constraints (time, dependencies, "must finish today")?

If called mid-session: also inventory what's already been done and what's in-flight.

### Step 2 — Scope negotiation

If user provides > 3 tasks, do not silently accept all of them. Instead:

```
检测到 [N] 项任务，超出单次会话建议上限（3项）。

建议优先完成：
  1. [最高优先级]
  2. [次优先级]
  3. [第三项]

以下建议记入 focus.md 待本次结束后处理：
  - [第4项]
  - [第5项]

调整优先级？或直接「确认」接受建议。
```

### Step 3 — Output Session Contract

After scope is agreed, output the contract and stop. Do not start executing until confirmed.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[Session Contract — YYYY-MM-DD]

本次范围（已锁定）：
  1. [任务1] — [预计: 简单/中等/复杂]
  2. [任务2] — [预计: 简单/中等/复杂]
  3. [任务3] — [预计: 简单/中等/复杂]

范围外任务默认路由：→ focus.md 待办
调整范围：显式说「加入本次」或「移除第X项」

回复「确认」开始第1项
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 4 — Cognitive Forcing（认知强制，针对 AI 重要输出）

当 AI 即将输出对用户决策有影响的内容（方案选择、质量评估、架构建议）时，先停一步：

```
[Cognitive Check]
在看我的输出前，花30秒想：这个问题的答案/方案应该是什么样的？
有了判断再看，差异点是你需要重点核查的地方。
```

**Bot 的职责：** 对于重要决策输出，在内容前加一行提示用户先形成判断。不需要每次输出都加，仅针对：方案选择、质量结论、架构权衡。

---

### Step 5 — Execute within contract

During session, when a new task appears:

**In-scope check:**
- Is this a subtask of an existing contract item? → execute normally
- Is this a new, independent task? → apply the routing rule:

```
「[新任务]」超出本次会话范围。
路由：记入 focus.md 待办 ✓
如需加入本次：回复「加入」（当前合同扩展至 [N+1] 项）
```

**Scope expansion threshold:** If contract already has 3 items and user wants to add more, warn:
```
⚠️ 本次合同已有3项。加入第4项会增加收尾难度和任务跟踪压力。
确认加入？或建议切割成下次对话？
```

### Step 5 — Session close (auto-trigger on /save or "收工")

Before /save runs, output contract completion status:

```
[Session Contract 结算]
✅ 完成：[item1], [item2]
⏳ 未完成：[item3] — 原因: [一句话]
📋 路由到待办：[list of deferred tasks]

继续 /save？
```

---

## Mid-Session Re-plan

If user says "重新规划" or "/plan" mid-session:

1. Show current contract + completion status
2. Allow user to: remove items, add items, re-prioritize
3. Re-output updated contract
4. Continue from updated scope

This is NOT a reset — completed items remain completed.

---

## Protocol Constraints

- **Max 3 items** in contract by default. User can override but must see the warning.
- **New tasks are not ignored** — they are explicitly routed to focus.md with a confirmation line.
- **Contract is visible** — user always knows what the current scope is.
- **Exemptions:** System maintenance / workflow optimization sessions (like this one) are exempt from the 3-item limit, since their nature is to process a list of scattered todos.
- **Do not create a plan and immediately start executing.** The contract must be confirmed before work begins.
