---
description: "Session wrap-up: natural language summary of what shipped + pending, then file audit (verify changelog + WORKSPACE routing for every file touched), then minimal writes (daily log + focus.md stoppoint). 触发词：收工/结束/今天先到这里/帮我记录/conclude"
---

You are executing `/conclude` — session wrap-up protocol.

⚠️ Best results when run before conversation exceeds ~30 turns. Longer sessions risk incomplete file audit due to context decay.

**Pre-condition reminder:** `state/today.md` task checkboxes are updated in real-time per CLAUDE.md incremental update rules (mark `[x]` immediately when a task is completed, do not defer to /conclude). Step 5 below handles only EOD fields and any checkboxes that were missed mid-session.

---

## Step 1 — Session Summary

Output two sections:

```
Done this session:
  - [what actually shipped: files created, decisions made, problems solved]

Pending next session:
  - [explicitly deferred items with enough context to resume]
```

Rules: "Done" = actually happened. "Pending" = explicitly deferred. One line per bullet.

---

## Step 2 — File Audit

Scan the full conversation. List every file that was created or modified:

```
| File | Action | Changelog entry? | WORKSPACE routing? |
|------|--------|-----------------|-------------------|
| [path] | created/modified | ✅ / ❌ missing | ✅ / ❌ missing / N/A |
```

For every ❌: fix on the spot before proceeding.

After listing: "Did I miss any files from this session? Please flag."
Wait for user confirmation before moving to Step 2.5.

### Step 2.5 — Ghost File Scan（每次 /conclude 必执行）

> **默认行为（2026-04-19 更新）：仅列出清单，不逐条询问路由。所有文件默认保留。**
> 深度清理（归档/删除决策）移交 `/autorun` session 专项处理，不在 /conclude 打断对话。

扫描以下目录，列出超龄文件：

| 目录 | 标准 |
|------|------|
| `outputs/drafts/` | 文件最后修改 > 14 天 |
| `career/outputs/drafts/` | 同上 |
| `coursework/outputs/drafts/` | 同上（如存在）|
| `learn/outputs/drafts/` | 同上 |
| `system/outputs/drafts/` | 同上 |
| `outputs/session-snapshots/` | 文件最后修改 > 30 天 |
| note-queue ✅ 条目 | 完成日期 > 30 天 |

输出格式（仅列出，不询问）：
```
[Ghost Scan]
{domain}/outputs/drafts/（> 14天）：[文件名] — [最后修改日期]  ← 默认保留
outputs/session-snapshots/（> 30天）：[文件名] — [最后修改日期]  ← 默认保留
note-queue ✅（> 30天）：[条目 #N 列表]  ← 默认保留
如需清理 → 运行 /autorun ghost-cleanup
```
若无超龄文件：输出 `[Ghost Scan] ✅ 无积压`，跳过。

直接继续 Step 3，不等待用户路由。

---

## Step 3 — Note-queue check（non-blocking）

Scan conversation for items not yet in note-queue.
If none → skip.
If yes → list, user routes each: A (add to note-queue) or B (handle now). Max 3 items.

---

## Step 4 — Write `logs/daily/YYYY-MM-DD.md`

Append. Never overwrite. Format:
```
## [HH:MM] — [Topic]
[3-5 bullets: what happened, decisions made, files changed]
```

---

## Step 5 — Update domain state + global state

**Step 5a — 域 state.md（若本次在某域内工作）：**
根据本次 /boot 模式，更新对应域入口文件：
- `career/state.md` | `coursework/state.md` | `learn/state.md` | `system/state.md`
- 更新内容：停点 + 域内待办状态 + 新产出追加到 📥 Pending Review

**Step 5b — 全局 state/focus.md：**
- 上次停点 → precise stopping point of this session（含域指针）
- 跨域优先级排序（仅排序，具体 todos 在域 state.md）
- Task statuses for items completed or deferred this session

**Step 5c — state/today.md：**
- 验证：扫描本次完成的任务，确认对应 `[x]` 已在 mid-session 实时标记（若有遗漏，补标）
- EOD 区块填写：What shipped / Blockers / Tomorrow's P1（用户未提则留空）

**Step 5d — Next Session Bootstrap（硬性）**

在 domain state.md、`state/focus.md`、daily log 的本次记录中写入同一个可执行接续块：

```markdown
## Next Session Bootstrap
- command: `/boot [domain]`
- domain: [career/coursework/learn/system/free]
- must_read:
  - [file 1]
  - [file 2]
- stop_point: [one precise sentence]
- next_action: [first concrete action]
- verification: [how the next agent knows it resumed correctly]
```

缺少任一字段 → conclude 不完整。不要只写"继续上次"或"看 focus.md"。

**Verifier requirement（Jarvis OS 工具化检查）：**

若本次修改了 system workflow、skill、routing、logs，Step 5d 后必须运行或显式标记未验证：

```powershell
python system/tools/jarvis/verify_bootstrap.py
python system/tools/jarvis/verify_routes.py
python system/tools/jarvis/verify_log_event.py
```

未运行时，最终输出必须写：`[Unverified] Jarvis checker tools not run`。

---

## Step 5.5 — Jarvis Capture（单步，delegate to /think collect）

**目的**：回扫本次对话，识别应永久写入 jarvis/ 三层的信号——**统一入口，/think 内部自动分类路由**。

> 2026-04-21 简化：原 Step 5.5/5.6/5.7 三步（各自扫对话各自写文件）合并为单步。/think 是 jarvis/ 的唯一写入门。

**执行流程：**

1. **Invoke /think collect**（见 `.claude/commands/think.md` Collect Mode）
2. /think 自动扫描对话，按四类信号分类路由：
   - **Bot 行为纠正** → `state/jarvis/learning.md § 1`（n=1 OK）
   - **用户认知模式** → `state/jarvis/learning.md § 2`（n≥2 bias 防护；n=1 进 § 3 Pending）
   - **用户主张原则** → `state/jarvis/alignment.md`（n=1 OK + 冲突检查）
   - **用户术语** → `state/jarvis/glossary.md`（n=1 OK）
3. /think 输出统一候选清单（含 bias check），用户逐条 1 keep / 2 edit / 3 discard
4. 批量 append（遵循 /apply 规则：show diff → confirm → write）

**Skip 条件**：/think 返回零候选 → 输出 `[Jarvis Capture] 本次无可捕获信号，跳过` 一行

**Opt-out**：用户说"跳过 capture" → 取消全部候选，直接进 Step 7

**项目级信号（不属于 jarvis 三层）：** 项目决策 / 截止日期 / 外部 URL → 走域 state.md 或 sources-registry（/think 不处理这类，/conclude 在 Step 5 已经处理域 state.md 更新）

---

## Step 6 — Fallback（可选）

**角色**：Step 5.5 invoke /think 后如有遗漏，Step 6 作为安全网。

通常跳过：输出 `[Step 6] Step 5.5 已覆盖，跳过` 一行。

若用户在 Step 5.5 discard 了某条但 Bot 认为极重要 → Bot 可在 Step 6 提一次最后机会（用户仍有最终否决权）。

---

## Step 7 — Smoke Test（conditional）

Only if: this session modified any skill, protocol, or system file.

1. Read `config/smoke-test.md`，提取本次变更相关行
2. 为每个测试项写 test case（trigger + expected output + pass/fail 判定标准）
3. **启动 subagent 当场执行**：
   ```
   Agent({
     description: "smoke test: [feature]",
     prompt: "Run smoke test for [feature]. Test case: [trigger].
              Expected: [output]. Report: PASS / FAIL + actual output."
   })
   ```
4. Subagent 返回结果后，输出摘要：
   ```
   [Smoke Test Results]
   ✅/❌ [feature] — PASS/FAIL | actual: [一句话]
   ```
5. 全部 PASS → 更新 smoke-test.md Last Tested 列
   有 FAIL → 记入 focus.md [未验证] + 描述 gap
6. 「跳过」→ 直接记入 focus.md pending，tag [未验证]

**New feature shipped this session?** → add row to `config/smoke-test.md` before closing.

---

## Step 8 — Rename reminder

```
✅ Session concluded.
Rename this conversation: YYYY-MM-DD-#N — [topic]
```

---

## What /conclude does NOT do
- ❌ `logs/changelog.md` — mid-session incremental
- ❌ `WORKSPACE.md` routing — mid-session incremental
- ❌ `logs/weekly/` — belongs to /week Sunday planning ritual

---

## Course Repo Commit 规则（硬性，conclude 时若有 course repo 改动须检查）

**触发：** 用户要求生成 commit message 给课程相关 repo（CS411 / CS425 / CS498 / 任何 `coursework/` 下的 git repo / Gradescope upload repo）。

**规则：**
- ⛔ **课程 repo commit 永远不加 `Co-Authored-By: Claude` 签名** — TA 会标记为 AI 生成
- ✅ commit message 只写纯描述（fix / feat / refactor + 一句 what + 一句 why）
- 个人项目 / workspace 自身 / 非课程 repo 不受此限，可正常加 Co-Authored-By

**自检：** /conclude 若涉及 course repo commit，输出前问自己：
"这个 repo 路径包含 `coursework/` 或 `cs4XX` / `cs5XX` 课号？" → 是 → 删掉所有 Co-Authored-By

**来源：** learning.md [2026-04-02] — CS411 外部 repo 误带 Co-Authored-By 风险被用户纠正。
