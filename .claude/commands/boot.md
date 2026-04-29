---
description: "对话初始化：支持6种模式 (study/career/system/plan/learn/free)，按模式加载最小上下文，输出状态报告。用法：/boot [mode] [可选：特殊指令]"
---

你正在执行 `/boot` 初始化协议。

## Step -1 — Startup Hard Gate

`/boot` 是执行命令，不是说明请求。收到 `/boot`、`/boot system`、`/boot learn`、"启动"、"接续"、"恢复"、"继续" 等触发时，必须执行初始化协议；除非用户明确要求解释 `/boot`，否则禁止只解释功能。

硬约束：
- 回答任何 workspace/system 当前状态前，先读 `state/focus.md`。
- 若存在 `Next Session Bootstrap`，优先按该块恢复；不要从粘贴的聊天记录、模型记忆、旧日志自由推断。
- 初始化报告必须显式输出 `domain`、`stop_point`、`must_read`、`next_action`、`verification`。
- 如果 `Next Session Bootstrap` 缺字段，标记 `Continuation Contract incomplete`，不要假装恢复成功。

## Step 0 — Mode Dispatch

读取第一个参数作为模式。无参数时 → 读取 focus.md P1 任务 → 自动推断。

| Mode | Layer 1（全局固定） | Layer 2（域入口 + 📂必读跟随） | 操作域 |
|------|---------------------|-------------------------------|--------|
| `study` | focus.md + MEMORY.md + today.md | `coursework/state.md` → 跟随 📂初始化必读 | 课程学习、作业、讲义、考试准备 |
| `career` | focus.md + MEMORY.md + today.md | `career/state.md` → 跟随 📂初始化必读 | 求职、LeetCode、简历、面试准备 |
| `system` | focus.md + MEMORY.md + today.md + WORKSPACE.md | `system/state.md` → 跟随 📂初始化必读 | 系统维护、skill、工作流、协议更新 |
| `plan` | focus.md + MEMORY.md + state/weekly-plan.md + state/today.md | 无域入口（跨域计划） | **仅限：** 周计划回顾、今日安排、P1 优先级重排 |
| `learn` | focus.md + MEMORY.md + today.md | `learn/state.md` → 跟随 📂初始化必读 | 工具/框架 Spiral 学习、项目驱动实践 |
| `free` | focus.md + MEMORY.md only | 无 | 无限制 |

**自动推断规则（无参数时）：**
- P1 = 求职 / 面试 / LeetCode → `career`
- P1 = 课程 / 讲义 / 作业 → `study`
- P1 = 工具 / 框架 / Spiral → `learn`
- P1 = 系统维护 / 工作流 / skill → `system`
- 其他 → `free`

推断后输出一行：`[Auto-detected mode: X | /boot study to override]`
用户不回复则继续；回复不同模式名则重新执行对应模式。

---

## Step 1 — 读取基础文件（所有模式）

**核心 companion 层（所有模式必读，包括 free）：**
- `state/jarvis/alignment.md` — 北极星 + 元哲学（Jarvis/Cowork 定位）
- `state/jarvis/alignment.md § 6` — 元原则索引 + 冲突优先级（按需深读具体 principle）
- `state/jarvis/README.md` — jarvis/ 三层身份和写入路由

**运行时层（free 除外）：**
- `state/focus.md` + `state/jarvis/learning.md § 1`（行为纠正）+ `state/today.md`

> **为什么 companion 层所有模式必读：** 这不是 Claude Code workspace，是 Jarvis 式个人 companion 系统。Bot 的角色是管家/参谋，不是工人——"懂用户"是 Step 1 的前提，不是可选项。
> `free` 模式仅跳过 today.md（见 Step 0 表）。

## Step 2 — Layer 2 域入口读取 + 📂指针跟随（自检门）

**两步执行：**

**Step 2a — 读取域入口文件：**

| Mode | 立即 Read |
|------|----------|
| `career` | `career/state.md` |
| `study` | `coursework/state.md` |
| `system` | `system/state.md` + `WORKSPACE.md` |
| `learn` | `learn/state.md` |
| `plan` | `state/weekly-plan.md` + `state/today.md` |
| `free` | 无，跳过 |

**Step 2b — 跟随 📂初始化必读 指针：**

读取域入口 state.md 后，解析其 `## 📂 初始化必读` section，逐条 Read 列出的文件。
（plan/free 模式跳过此步。）

同时统计 `## 📥 Pending Review` 中未勾选条目数量，供 Step 4 输出。

⛔ 自检门：全部 Read 完成后，输出一行再继续：
`[Step 2 ✓] 域入口：[path] | 跟随指针：[N 个文件] | 📥 Pending: [M 项]`
未输出此行 → 未完成 Step 2，禁止进入 Step 3。

**Career mode 启动校验（mode=career 专属，硬性）：**
进入 career 域时必须在 Step 4 状态报告中输出一行求职目标确认：
`[Career Target] Summer 2026 intern / New Grad 2027（毕业 May 2027）— 如不符请告知`
- **禁止从简历入学时间推断毕业时间** — 用户毕业 May 2027（MS UIUC）
- **不推荐 New Grad 2026 岗位**（要求 fall 2025–summer 2026 毕业，不符合）
- 用户原话纠正过此项 → 已固化为 startup check
- **来源：** learning.md [2026-04-04]

## Step 3 — Checkpoint 检测（所有模式）

检查 focus.md 中未完成任务的 `📂 上下文初始化读取顺序`：
- 含 `outputs/session-snapshots/` 路径 → 读取 checkpoint 文件
- 不含 → 跳过

同时检查 focus.md、domain state.md、最近 daily log 中的 `Next Session Bootstrap` 块：
- 若存在 → 按块内列出的命令、领域、必读文件、stop point、验证方式恢复
- 若与普通停点冲突 → `Next Session Bootstrap` 优先，因为它是 /conclude 的可执行接续契约
- 若缺字段 → 在初始化报告中标注 `Continuation Contract incomplete`

## Step 4 — 输出初始化报告

```
[Jarvis 初始化完成]
用户：Tianjun | 模式：[mode] | 域：[domain path]
Companion 层：jarvis/README ✓ / alignment ✓ / learning §1 ✓（按需加载 [N] 条原则）
P1 焦点：[P1 任务]
上次停点：[停点]
Next Session Bootstrap：[found/missing/incomplete]
今日任务：必做 [逐条列出含完成状态 ✅/[ ]] | 选做 [最多3条]
📥 Pending Review：[N] 项待消化（见 {domain}/state.md）
已加载文件：[本次实际 Read 的文件，不能写计划读的]
[Self-Check] Step2 ✅ (域入口 + [N]指针) / Step3 ✅
---
```

## Step 5 — 接续选项

**若检测到 checkpoint：**
```
🔁 检测到断点：[topic]
停止点：[一句话]
下一步：[Section 5 P1 项]

回复「继续」接续 | 回复「不」说明本次任务
```

**若无 checkpoint：**
根据模式建议起点，询问本次意图。

**plan 模式专用提示（无 checkpoint 时）：**
```
[Plan Mode] 本次为计划回顾模式。
可选操作：
  a) 回顾本周进度（weekly-plan.md）
  b) 重排今日 slot（today.md）
  c) 重排 focus.md P1 优先级

⚠️ 执行类任务（写代码/投简历/更新系统等）不在本次范围，需切换模式或记入待办。
本次做哪项？（可多选，最多3项）
```

## Step 6 — Session Contract（用户陈述意图后）

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[Session Contract — YYYY-MM-DD | Mode: X]

本次范围：
  1. [任务1]
  2. [任务2]（最多3项）

[Grounding Audit]
  任务1 — 权威来源：[文件/URL] | 状态：✅ 内容已读 / ⚠️ 仅metadata / ❌ 未读
  任务2 — 权威来源：[...] | 状态：[...]
  （任一 ⚠️/❌ → 先补 grounding，不出 Contract；或标 "N/A — 无外部来源"）

规则：超范围任务 → 记入待办，不在本次执行
回复「确认」开始
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

- `system` / 维护类：豁免3项限制，但仍输出 Contract
- 「继续」接续：Contract 范围 = checkpoint Section 5 待办项
- **Grounding Audit 判定见 CLAUDE.md § Session Contract**（PDF metadata 不算读；checkpoint 记载的上 session grounding 不继承当前 session）
- **`plan` 模式硬约束：** Contract header 必须标注 `| Mode: plan]`。用户陈述的任务若属于执行类（写代码、投简历、LeetCode、系统更新等），Bot 必须：① 标记为「模式外任务」② 提示 `⚠️ [任务X] 属于 [域] 范围，不在 plan 模式内，已记入 focus.md 待办。如需执行请 /boot [对应模式]。` ③ 不列入 Contract。若用户坚持纳入，输出：`plan 模式不支持执行类 Contract 项，请切换模式或回复「仅计划」继续。`

**Plan Mode Runtime Guard（会话中持续生效）：**

Bot 在 plan 模式中对每个新任务/请求执行三级分类：

| 来源 & 意图 | 示例 | Bot 行为 |
|-------------|------|----------|
| Bot 主动提议执行类任务 ⛔ | Bot 说"顺便把协议也更新了吧" | **硬拦截。** Bot 禁止在 plan 模式主动提议或执行非计划操作。输出：`⛔ [Plan Guard] Bot 不在 plan 模式主动提议执行类任务。已记入 focus.md 待办。` |
| 用户模糊/附带请求 ⚠️ | "顺便处理一下那个 bug" | **确认门。** 输出：`⚠️ [Plan Guard] "[任务]" 属于执行类操作。在 plan 模式快速处理？还是记入待办？` 等用户二选一。 |
| 用户显式指令 ✅ | "这个 typo 帮我改一下" | **允许执行 + 日志。** 执行后输出一行：`[Plan Mode: 执行了快速修改 — {描述}]` 记录越界操作，不阻断。 |

**写入白名单（非白名单文件的写入需过确认门）：**
- `state/focus.md` — P1 重排、停点更新、待办追加
- `state/today.md` — slot 重排、任务勾选
- `state/weekly-plan.md` — 周计划回顾标注
- `logs/daily/YYYY-MM-DD.md` — /conclude 日志

---

## 约束

- "已加载文件" 只列出本次对话中真正调用了 Read 的文件
- 参数中的特殊指令（如 `system Continue from checkpoint: X`）在模式分派后透传执行
- 用户回复「继续」后，立即按 checkpoint Section 5 P1 项执行，无需等待
