---
description: "note-queue 管理层：查看、逐条处理、优先排序、导出到 focus.md。捕捉走 /note。触发词：/queue、/queue review、/queue list、'看一下待办'、'清理待办'。"
---

# /queue — Todo Queue Manager

> 管理 `state/note-queue.md` 中的待办条目。捕捉走 /note，管理走 /queue。

---

## 触发词

`/queue`、`/queue review`、`/queue list`、"看一下待办"、"清理待办"

**不触发：** 捕捉新待办 → /note；立即执行任务 → 直接执行

---

## 子命令

### `/queue list` — 查看

列出所有 ⏳ + 🔄 条目，只读，不修改。

---

### `/queue review` — 批量处理

逐条输出待处理条目，询问处置方式：

- `take` → 标记为 🔄 处理中，输出完整条目内容
- `done` → 直接标记 ✅（已在别处处理）
- `defer` → 保持 ⏳，记录推迟原因（可选）
- `skip` → 保持 ⏳，跳过

每条处理完继续下一条，用户逐项回复。不自动执行任何任务，只管状态。

**Auto-routing 建议（每条 take 时附加）：**
读取条目原文，按以下信号表给出路由建议（仅建议，不自动写入）：

| 信号 | 路由建议 |
|------|---------|
| 含课程名（CS411/CS425/CS498）| `coursework/` subspace |
| 含 "resume"/"JD"/"apply"/ 公司名 | `career/` subspace |
| 含 "skill"/"protocol"/"CLAUDE.md" | focus.md P2（system maintenance）|
| 含 "spiral"/"harness"/"tool"/ 框架名 | `learn/` subspace |
| 含 #domain tag（/note 自动追加）| 对应域 subspace |
| 明确截止日期 ≤7 天 | focus.md P1 |
| 明确截止日期 ≤30 天 | focus.md P2 |
| 无截止日期、无域信号 | focus.md P3 |

输出格式（附在每条 take 后）：`→ 建议路由：[域/优先级] | 理由：[信号词]`

---

### `/queue take #N` — 取出开始处理

将 #N 状态改为 🔄 处理中，输出该条目完整内容（原话 + 来源）。
用户自行决定后续走 /plan 或 /sem-cal。
豁免 /apply（原子状态翻转）。

---

### `/queue done #N` — 关闭

将 #N 状态改为 `✅ [YYYY-MM-DD 处理]`。
不删除条目（保留历史）。豁免 /apply。
`/note done #N` 等价，两个入口均有效。

---

### `/queue export` — 导出到 focus.md

将所有 🔄 条目整理为 focus.md 待办格式，走 /apply 审批后写入。

---

### `/queue prioritize` — 优先级建议

分析所有 ⏳ 条目，按紧急度 + 复杂度输出 P1/P2/P3 分层建议。
只输出建议，不自动写入，等用户确认后再操作。

---

## /apply 豁免原则

以下操作豁免 /apply，直接执行：
- 原子状态翻转（⏳ → 🔄 → ✅），影响范围固定，原内容不被覆盖

`/queue take`、`/queue done` 均满足此条件。
`/queue export` 写 focus.md → 必须走 /apply。

---

## 状态机

```
⏳ 待处理 →（/queue take）→ 🔄 处理中 →（/queue done）→ ✅ 已处理
             ↘ /queue done（直接关闭）↗
```

---

## 与其他 Skills 的关系

| Skill | 关系 |
|-------|------|
| /note | 捕捉层（不变）；/queue 是管理层 |
| /autorun | Step 0 调用 /queue list 读取待处理条目 |
| /conclude | 收工时建议运行 /queue review 清理条目 |
