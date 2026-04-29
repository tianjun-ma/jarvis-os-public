---
description: "自动化编排模式：读取 note-queue ⏳ 条目 → Autorun Contract → subagents 并行执行 → 进度写域内 outputs/drafts/（按 domain tag 路由）→ end-of-session 批量 /apply 审批。触发词：/autorun、/autorun system、'自动化处理待办'、'批量处理 note-queue'。"
---

# /autorun — Autonomous Batch Processing Mode

**触发词：** `/autorun`、`/autorun system`、"自动化处理待办"、"帮我处理所有待办"

**不触发场景：**
- 单个任务 → 直接执行或 /plan
- 实时交互任务（教学、做题）→ 对应模式
- 系统规则变更 → /sys-update
- 代码迁移/重构 → CC 内置 /batch

---

## Design Philosophy

每次想批量处理 note-queue，都要先用 /sem-cal 重建一套编排合约——进度文件写哪、/apply 怎么延迟、subagent 怎么分配。这些细节每次都一样，但没有固化的地方，靠记忆重建有遗漏风险。

`/autorun` 把这套 orchestration contract 内置，触发即生效。主 agent 做编排，subagents 做执行，用户只在最后 /apply 时出现一次。

> 配合 Claude Code auto permission mode（Shift+Tab 切换）体验最佳——
> subagent 工具调用无需逐一确认，真正的无打断执行。

---

## 模式路由

| 命令 | 状态 | 行为 |
|------|------|------|
| `/autorun` | ✅ 已实现 | 等同于 `/autorun system` |
| `/autorun system` | ✅ 已实现 | 处理系统类 note-queue 条目 |
| `/autorun research` | 🔲 STUB | 输出"此模式尚未实现，请描述意图后走 /sem-cal 设计" |
| `/autorun career` | 🔲 STUB | 同上 |

---

## 执行步骤

### Step 0 — 读取 & 分桶

读取 `state/note-queue.md`，列出所有 ⏳ 条目，按类型分桶。

**过滤规则（自动执行）：** 只有一条排除标准——**用户是否需要在过程中参与**？

| 排除（需过程参与） | 包含（用户只需验收结果） |
|-------------------|------------------------|
| 学习/复习任务（无法替用户学习） | 编码/实现任务（bot loop 写+验证） |
| | 实际操作任务（bot 开浏览器填表） |
| | 设计/草稿/研究/迁移（出 draft/报告） |

Contract 输出格式：
```
处理范围（bot 自主完成）：[分桶列表]
已排除（需用户在场学习）：[条目，一行]
```

### Step 1 — Autorun Contract

输出并等待确认：

```
[Autorun Contract]
处理范围：
  #N — [标题]（类型）
  ...共 N 条
模式：subagent 并行 + 进度写 outputs/drafts/session-progress.md（跨域暂存）
产出路由：按 note-queue 条目 domain tag 写入 {domain}/outputs/drafts/
  #career → career/outputs/drafts/
  #learn → learn/outputs/drafts/
  #system → system/outputs/drafts/
  #study → coursework/outputs/drafts/
  无 tag → outputs/drafts/（全局暂存）
/apply 规则：所有文件变更延迟到 Step 4 批量审批
Stage Gate：N ≥ 5 时每 3 个 subagent 完成暂停；N < 5 跳过中间门

回复「确认」开始
```

### Step 2 — 分配 & 执行

- 每种类型 spin up 独立 subagent（Agent tool）
- 每个 subagent 将输出写入 `{domain}/outputs/drafts/[item-id]-[topic].md`（按 Contract 中的 domain tag 路由）
- 主 agent 只做编排，不承担具体任务上下文
- Stage Gate 触发时：输出进度摘要，等「继续」后才继续

### Step 3 — 编译报告

- 读取所有 subagent 产出：`outputs/drafts/`、`career/outputs/drafts/`、
  `learn/outputs/drafts/`、`system/outputs/drafts/`、`coursework/outputs/drafts/`
- 生成统一 /apply 批量 brief（含 UX Impact 层）
- 标出需要 /skill-design 完整五步门的条目

### Step 4 — 批量 /apply

逐项展示 diff → 等「执行」→ 写入。不可跳过，不可合并审批。

### Step 5 — 收尾

- 对所有已处理条目执行 `/note done #N`
- 追加 `logs/changelog.md` 条目
- → /tldr 摘要（格式见 tldr.md，auto-detect ux 模式）

---

## Protocol Constraints

- **subagent 只产出草稿**，不直接写系统文件——/apply 门不可绕过
- **/skill-design 条目必须过完整五步**，不因 autorun 模式简化或加速
- **session-progress.md 必须写**，防止 session 中断导致上下文丢失
- 用户说"处理全部" ≠ 跳过 /apply——Step 4 仍需逐项审批
- 豁免 Session Contract 数量限制（系统维护类豁免，见 CLAUDE.md）

---

## 与现有 Skills 的关系

| Skill | 关系 |
|-------|------|
| /plan | 可选前置（范围声明） |
| /apply | Step 4 调用的写入门，不可绕过 |
| /skill-design | autorun 内嵌调用但不简化五步 |
| /note | Step 5 调用更新条目状态 |
| CC /batch | 无关——代码迁移 vs todo 编排，名字不同，语义不同 |
