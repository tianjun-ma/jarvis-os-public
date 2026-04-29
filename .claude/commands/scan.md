# /scan — Workspace Health Check

**触发词：** `/scan`，"全盘扫描"，"健康检查"，"workspace 体检"

**不触发场景：**
- 已知具体问题 → 用 `/diagnose`
- Session 结束收工 → 用 `/conclude`
- 单个文件变更核查 → 用 `/apply`

---

## Design Philosophy

主动体检，不是问诊。不需要用户描述症状，Bot 按预定义维度自行扫描整个 workspace，
输出结构化健康报告 + 优先级路由。类比：`/diagnose` = 看医生（有症状），`/scan` = 体检（无症状）。

---

## Execution

### Step 1 — 声明扫描开始

输出：
```
[Scan 启动 — YYYY-MM-DD]
扫描 6 个维度 | 只读，不写任何文件 | 预计输出：健康报告 + 路由建议
```

### Step 2 — 并行扫描 6 个维度（内部执行）

**D1 — 结构完整性**
检查以下 5 个关键文件是否存在：
- `state/focus.md`
- `state/jarvis/learning.md`
- `WORKSPACE.md`
- `logs/changelog.md`
- `config/smoke-test.md`

判定：全部存在 → 🟢 | 任一缺失 → 🔴

---

**D2 — 路由覆盖**
用 Glob 扫描以下目录的所有 `.md` 文件：
`state/` `config/` `career/` `coursework/` `learn/` `system/` `outputs/`

对比 `WORKSPACE.md` 路由表：
- 有文件但路由表无条目 → 🟡（未路由文件）
- 路由表有条目但文件不存在 → 🔴（死链接）
- 全部匹配 → 🟢

排除：`archive/`、`logs/`、`.gitkeep`、README.md、临时文件

---

**D3 — Skill 注册完整性**
Glob `.claude/commands/*.md`，对比 WORKSPACE.md Skill 路由表：
- 有 .md 文件但未在 WORKSPACE 注册 → 🟡
- WORKSPACE 有条目但文件不存在 → 🔴
- 扫描触发词：若两个 skill 的触发词高度重叠 → 🟡（潜在冲突，列出）

---

**D4 — 幽灵文件**（等同 /conclude Step 2.5，可独立运行）

| 目录 | 阈值 | 判定 |
|------|------|------|
| `outputs/drafts/` | 最后修改 > 14 天 | 列出文件名 + 日期 |
| `career/outputs/drafts/` | 同上 | 同上 |
| `coursework/outputs/drafts/` | 同上（如存在） | 同上 |
| `learn/outputs/drafts/` | 同上 | 同上 |
| `system/outputs/drafts/` | 同上 | 同上 |
| `outputs/session-snapshots/` | 最后修改 > 30 天 | 列出文件名 + 日期 |
| `note-queue.md` ✅ 条目 | 完成日期 > 30 天 | 列出 #N |

有幽灵文件 → 🟡 | 无 → 🟢

---

**D5 — Skill 使用频率**（最佳估算，非精确统计）
Grep `logs/daily/` 最近 30 天所有日志文件，匹配 `\/[a-z]` 模式（skill 调用迹象）：
- 统计各 skill 被提及次数
- 标出 0 次 skill → 🟡（可能是 ghost skill，建议评估是否保留）

⚠️ 此维度为近似统计：grep 匹配"被提及"而非"实际被调用"，仅供参考。

---

**D6 — 内部引用完整性**
检查以下文件中的路径引用是否实际存在：
- `state/focus.md` 中所有 `📂 上下文初始化读取顺序` 列出的路径
- `WORKSPACE.md` File Registry 中的所有路径
- `state/jarvis/learning.md` 中的文件引用（如有）

路径不存在 → 🔴（死引用）| 全部有效 → 🟢

---

### Step 3 — 输出健康报告

```
[Workspace Scan Report — YYYY-MM-DD]

| 维度 | 状态 | 发现摘要 |
|------|------|---------|
| D1 结构完整性  | 🟢/🟡/🔴 | 5/5 关键文件存在 / 缺失：[list] |
| D2 路由覆盖    | 🟢/🟡/🔴 | X 个无路由文件 / Y 个死链接 |
| D3 Skill 注册  | 🟢/🟡/🔴 | Z 个未注册 / 触发词冲突：[list] |
| D4 幽灵文件    | 🟢/🟡/🔴 | N 个文件超期 / 无积压 |
| D5 Skill 使用  | 🟢/🟡/🔴 | 0次 skill：[list]（近似，仅供参考）|
| D6 引用完整性  | 🟢/🟡/🔴 | M 个死引用 / 全部有效 |

扫描范围：X 个文件 | Y 个 skills | 30天日志
```

严重度定义：
- 🔴 **结构性问题**：死链接、关键文件缺失、死引用 → 建议立即修复
- 🟡 **优化项**：无路由文件、低使用 skill、幽灵文件 → 排期处理
- 🟢 **通过**

---

### Step 3.5 — /tldr 摘要

→ /tldr 摘要（格式见 tldr.md，status 模式）

### Step 4 — 路由建议

**若有 🔴：**
```
发现 N 个结构性问题。
建议进入 /sys-update 修复。回复「修复」自动带入问题清单。
```

**若仅 🟡：**
```
无阻塞性问题，有 N 个优化项。
建议加入 note-queue 排期。回复「记录」逐条加入 note-queue。
```

**若全 🟢：**
```
✅ Workspace 健康
扫描范围：X 个文件，Y 个 skills，Z 天日志 — 0 issues
```

---

## 与现有 Skills 的关系

| Skill | 触发条件 | 与 /scan 的区别 |
|-------|---------|---------------|
| `/diagnose` | 用户发现具体问题 | Reactive；/scan 是 proactive |
| `/retro` | 会话中途 sanity check | 检查 goal vs progress；/scan 检查 workspace 结构 |
| `/conclude` Step 2.5 | Session 结束 | Ghost Scan 是 /scan D4 的子集；/scan 独立运行，范围更广 |
| `/sys-update` | 系统变更执行 | /scan 只诊断，修复走 /sys-update |

---

## Protocol Constraints

- **全程只读**：allowed-tools = Read, Glob, Grep。禁止使用 Write / Edit
- **不做根因分析**：发现问题后路由到 /diagnose 或 /sys-update，不在 /scan 内解决
- **D5 局限性必须声明**：每次输出 D5 结果时必须注明"近似统计"
- **不替代 /conclude**：/scan 是独立健康检查，不更新 focus.md / changelog 等
