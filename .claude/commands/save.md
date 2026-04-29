---
description: "⚠️ DEPRECATED 2026-03-26 — replaced by /conclude. Do not use."
---

⚠️ This skill has been replaced by `/conclude`. Use /conclude instead.

Trigger words: 收工 / 结束 / 今天先到这里 / 帮我记录 → all now route to /conclude.

你正在执行 `/save` git-commit 协议。按以下顺序执行，所有文件修改前必须说明方案并等待用户 approve。

## 执行步骤

**Step 0 — Pre-flight 待办清扫（必须最先执行，不可跳过）**

**Step 0 前置：** 读取 `state/note-queue.md`，若有 ⏳ 条目，输出列表并询问：
转入 focus.md / 留在 note-queue / 当场处理？用户确认后再继续。

扫描本次对话中所有被 deferred/pending 的事项（关键词："之后做"/"quiz后"/"以后"/"暂缓"/"记一下但先不做"），输出如下表格：

```
| # | 事项 | 选项 |
|---|------|------|
| 1 | [事项描述] | A) 记入 note-queue（/note） B) 当场执行 |
| 2 | [事项描述] | A) 记入 note-queue（/note） B) 当场执行 |
```

用户对每项回复 A 或 B：
- **A → /note 记入 state/note-queue.md**，不留在上下文
- **B → 当场执行，完成后继续 Step 1**

⚠️ 不允许"列出后问一句'哪个先做'"——必须逐项强制二选一，不允许模糊收尾。
所有项处理完毕后，才进入 Step 1。

**Step 1** — 询问用户今天做了什么（若对话中已有充分记录则直接总结）

**Step 1.5 — 自检 → 批量 /apply 预览（所有写入一次审批）**

完成 Step 1 信息收集后，先生成 Step 2-7 所有拟写文件的内容草稿，然后执行自检。

**Agent Self-Questioning（/apply 前置自检，不可跳过）：**

| 维度 | 检查问题 | 常见陷阱 |
|------|---------|---------|
| 事实性 | Daily log 是否准确反映对话中实际发生的事，而非 Bot 的推断或 hallucination？ | 把"讨论过的选项"记为"已执行的决定" |
| 一致性 | focus.md 的停点更新是否匹配 session 的真实结果？（计划做 vs 已完成） | 把"讨论了但未开始"的任务标记为"进行中" |
| 完整性 | Step 0 收集的所有 deferred items 是否都已在草稿中体现？有无遗漏？ | Step 0 表格列了 3 项但草稿只处理了 2 项 |
| 必要性 | 日志是否适当简洁？（`## [时间段] — [主题]` + 要点，不是对话回顾） | Daily log 膨胀为逐轮对话摘要 |

**自检输出（一行）：**
```
[Self-Check] ✅ 4/4 通过 — 进入批量 /apply
```
发现任何维度不通过 → 先修正对应草稿，再次自检，通过后才进入 /apply。

**走批量 /apply：**
- 展示每个文件将写入的实际内容（不执行）
- 用户回复「执行」后，依次执行 Step 2-7
- 不分多次审批，减少摩擦；用户可指定"跳过第X项"

**Step 2** — 更新 `logs/daily/YYYY-MM-DD.md`（追加，不覆盖；文件不存在则新建）
- 格式：`## [时间段] — [主题]` + 内容

**Step 3** — 更新 `logs/weekly/YYYY-WXX.md`（追加一行摘要）
- 格式：`| YYYY-MM-DD | [主题] | [一句话概括] | [状态] |`

**Step 4** — 更新 `state/focus.md`（更新停点 + 待办）
- 更新"上次停点"为本次对话结束位置
- 若有未完成的 🎓/🛠️/🔧 任务，必须写 `📂 上下文初始化读取顺序`

**Step 5** — 指针完整性检查
- 本次对话新建或归档了 state/ 或 config/ 文件？→ 必须同步更新 WORKSPACE.md 路由表

**Step 6** — 更新 `logs/changelog.md`（仅当本次修改了 config/ 或 WORKSPACE.md 时）
- 格式：对话ID列用 `YYYY-MM-DD-#N`

**Step 7** — 更新 `state/jarvis/learning.md § 1`（仅当本次对话有被纠正或发现新模式时追加）

## Commit 完成后

提醒用户将本对话标题改为 `YYYY-MM-DD-#N — 简短描述`（多主题用 ` + ` 连接）

## #N 分配规则

同一对话窗口内多次 commit 沿用同一个 #N；续接对话也沿用，标题累积追加主题。
