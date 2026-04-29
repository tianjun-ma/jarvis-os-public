# WORKSPACE — Tianjun AI 工作空间入口
> 唯一入口文件。每次对话开始时读取此文件，按路由表加载模块。
> 本文件只做索引 + 初始化流程 + 模式路由，不含实质内容。
> 上次更新：2026-03-31（域架构重组：4 域隔离 + 两层 boot + output lifecycle）

---

## Cross-Agent Compatibility

- Claude-native entry: `CLAUDE.md` + `.claude/commands/*.md`
- Codex-native entry: `AGENTS.md` + `skills/*.md` (project-synced; see `skills/README.md` and `HANDOFF_GPT_JARVIS_MIGRATION.md`)
- Shared source of truth: `WORKSPACE.md`, `state/`, `state/jarvis/`, `logs/`, `{domain}/state.md`
- Principle: add adapter files, do not fork shared state or workflow ownership
- Active migration: `HANDOFF_GPT_JARVIS_MIGRATION.md` — Jarvis OS restructure (LLM-agnostic, skills sync via Drive)
- Skill inventory: `skills/README.md` — project-synced Codex skill layer and parity notes

---

## 强制初始化协议

**Bot 必须按顺序执行，不能跳过：**
```
Step 1 → 读取本文件（WORKSPACE.md）— 路由表
Step 2 → ⬆️ 已迁移至 CLAUDE.md（自动注入，跳过）
Step 3 → 读取 state/jarvis/learning.md § 1 — Bot 行为备忘录（避免重复犯错）
Step 3.5 → 读取 state/jarvis/alignment.md（北极星 + 元哲学）+ state/jarvis/alignment.md § 6（元原则索引）
Step 4 → 读取 state/focus.md — 当前优先级 + 上次停点
         └─ 若待执行项含 📂 上下文初始化读取顺序 → 按列表顺序读取对应文件，完成上下文还原后再继续
Step 5 → 根据用户消息判断模式，按路由表加载对应文件
Step 6 → 输出初始化报告（格式见下）
```

**初始化报告（必须输出）：**
```
[WORKSPACE 初始化完成]
用户：Tianjun | 当前阶段：[focus.md]
P1 焦点：[focus.md]
上次停点：[focus.md]
本次任务模式：[💬对话 / 🎓教学 / 🔧做题 / 📝简历 / 🧠方法论]
已加载文件：[列出]
---
```

---

## 路由表

### 系统 Skills（优先级最高，覆盖所有协议上下文）
> Claude 存储位置：`.claude/commands/*.md`（Drive 同步，换机器无需 setup）
> Codex 存储位置：`skills/<name>/SKILL.md`（项目同步，优先于本机 `~/.codex/skills/`）

| Skill | 用途 | 写文件 |
|-------|------|-------|
| `/boot` | 对话初始化：读 focus.md + state/jarvis/（alignment + learning § 1）+ today.md，输出状态报告 | 否 |
| `/conclude` | Session wrap-up: summary (done/pending) + file audit (changelog+routing verified) + daily log + focus.md stoppoint | ✅ |
| `/save` | ⚠️ DEPRECATED 2026-03-26 — replaced by /conclude | — |
| `/sync` | 拉取最新状态（只读快照） | 否 |
| `/log` | 查看历史日志（支持 today/week/日期/changes/last） | 否 |
| `/retro` | 对话中途 Sanity Check，穿透任何协议上下文 | 否 |
| `/recenter` | 输出完整性手动重启：re-load 5 § (强制标注/Self-Check 5 维/输出节奏/Source Transparency/Plan Announcement) + 自评 6 维 + 调整 | 否 |
| `/handoff` | **Cross-agent transfer（canonical）**：to-claude / to-gpt / any 三模式，带 Target-Agent Adapter；写 handoff memo 到 outputs/session-snapshots/ | ✅ |
| `/checkpoint` | ⚠️ Legacy alias → `/handoff any`；保留兼容性，新 session 用 /handoff | ✅ |
| `/plan` | 会话契约：声明本次范围（≤3项），防止任务爆炸，mid-session 范围重置 | 否 |
| `/skill-design` | Skill 创建五步审批：搜索→必要性→草稿→审批→注册，禁止跳过 | ✅ |
| `/sys-update` | 系统更新会话协议：影响链分析→跨文件草稿→一致性检查→批量执行→注册 | ✅ |
| `/sem-cal` | 深度语义校准：模糊想法 → Spec Lock，支持多轮迭代 | 否 |
| `/apply` | 文件修改审批工作流：Bot 提案 → 用户审批 → 执行 | ✅ |
| `/teach` | 教学模式：苏格拉底诊断 + Frayer 讲解 + 费曼闭环 | 否 |
| `/spiral` | 工具学习模式：螺旋式 + 项目驱动（无固定讲义场景） | 否 |
| `/solve` | 做题模式：事前验尸 + 逐步验证 + CoVe | 否 |
| `/resume` | 简历模式：项目经历梳理 → 简历语言重写 | 否 |
| `/jd` | JD 分析：关键词匹配 + gap 分析 + 投递决策 + 简历定制指令（→ /resume） | ✅ |
| `/job-search` | 交互式 JD 发现：GitHub SimplifyJobs + WebSearch → 过滤评分 → 保存/投递/分析 | ✅ |
| `/job-apply` | 求职投递自动化：Chrome MCP 填表 + 字段分类 + STAR Check + tracker.md 追加 | ✅ |
| `/diagnose` | 协议崩坏诊断：定位根因并给出修复路径 | 否 |
| `/scan` | 主动 workspace 健康检查：6维度扫描（结构/路由/skill注册/幽灵文件/使用频率/引用完整性）→ 健康报告 + 路由建议 | 否 |
| `/tldr` | 用户视角摘要：4模式（ux/changes/status/decision）自动识别，其他 report-类 skill 统一引用此格式 | 否 |
| `/pace` | 颗粒度选择器：对当前主题输出三档预览，用户选定后全程锁定节奏 | 否 |
| `/visualize` | 概念锚定可视化：4 维度（术语/动词/目的/Layer）+ shape 路由（timeline/stack/graph/sequence）。mindmap 升级版 | 否 |
| `/term-scan` | 教学前置诊断：KU 提取 → T/F 批量评估 → 强/弱依赖分类 → 弱依赖内联 / 强依赖 mini Frayer 闭环。嵌入 /teach 和 /spiral，不独立使用 | 否 |
| `/algo-prep` | LC 算法训练编排器：模式识别 → 概念检查 → 独立作答 → CoVe → append-only 覆盖追踪 → pre-interview gap alert。源自 ByteDance 4/6 lesson | ✅ |
| `/pilot` | 周期截图监控 loop（合并旧 accompany + #55 /pilot），4 mode（等待/实操/教程/code review），Sonnet subagent loop body 保速度。`/accompany` 触发词向后兼容映射 mode 3 | 否 |
| `/digest-review` | 信息 Pipeline Claude 层：读 Gemini raw notes + workspace context → 个性化 verdict + 行动项 + 新信息源建议 | ✅ |
| `/think` | Cognitive Proxy：jarvis/ 三层唯一写入门（collect 自动分类到 alignment/learning/glossary + review 全三层 context lens） | ✅ |
| `/sources-evolve` | 每周信息源自动进化：扫描 digest 产出，提议提升/降级/新增，维持 sources-registry ROI | ✅ |
| `/update-resume` | 更新 resume-en.tex：context gather → source verification gate → LaTeX diff → /apply 审批 → 可选同步 zh.tex。防幻觉写入，每条 bullet 必须有本 session 的完成记录支撑 | ✅ |
<!-- 2026-04-26: 删除 gws-schema/gws-sheets/gws-docs-slides 三个 skill（governance audit 发现零 hard rule + 实际未使用）。如需 Google Workspace 操作，直接 Bash 调用 `gws` CLI。 -->

### 配置层（身份 + 协议）
| 文件 | 用途 | 加载时机 |
|------|------|---------|
| `AGENTS.md` | Codex 兼容入口：把 Codex 绑定到同一套共享状态层，不改 Claude 主协议 | Codex / 其他兼容 agent 接入时 |
| `skills/README.md` | Codex project-synced skill inventory：active / retired / mirrored / excluded | Codex 初始化、skill drift 检查、Jarvis OS migration |
| `config/archived/soul.md` | ⬆️ 已迁移至 CLAUDE.md — 归档，仅追溯时读取 | 仅追溯 |
| `config/protocols/teaching.md` | 教学协议（前置+讲解+费曼） | 教学模式触发时 |
| `config/protocols/problem-solving.md` | 做题与验证协议 | 做题模式触发时 |
| `config/protocols/resume.md` | 简历双轨协议 | 简历模式触发时 |
| `config/protocols/dev-tool-learning.md` | 开发工具学习协议（螺旋式+项目驱动） | 工具学习模式触发时 |
| `config/protocols/init-prompt.md` | 通用初始化 Prompt（非 Cowork 平台） | 按需 |
| `config/profile.md` | 完整用户画像（soul.md 的展开版） | 需要详细偏好时 |
| `config/archived/` | 已归档配置（protocols.md, tools-archived.md, auto-changelog-prompt.md） | 仅追溯时 |
| `config/repo-maintenance.md` | GitHub 开源 repo 维护指南（本地专用，不推到 GitHub） | 发布更新时 |
| `config/35-workspace-setup.md` | 新机器 Claude workspace 初始�� SOP（Drive 同步 + Commands 安装） | 装机/新设备时 |
| `config/ai-digest-config.yaml` | Daily AI Digest 配置（tracked repos + RSS feeds + 输出路径） | daily_digest.py 读取 |
| `config/youtube-oauth.json` | YouTube Data API OAuth 凭证（用户手动创建） | youtube_fav_to_notes.py 读取 |
| `config/gmail-newsletter-oauth.json` | Gmail API OAuth 凭证（用户手动创建） | gmail_newsletter_digest.py 读取 |

### 全局状态层（跨域，所有模式共享）
| 文件 | 用途 |
|------|------|
| `state/focus.md` | **跨域优先级调度**：哪个域是 P1 + 停点指针（具体 todos 在各域 state.md） |
| `state/today.md` | Daily execution plan — generated each morning (4 sections: Schedule / Tasks / Deferred / EOD) |
| `state/weekly-plan.md` | 每周执行计划（/boot plan 模式生成，记录本周3目标+每日slot） |
| `state/note-queue.md` | 跨域待办队列（/note 写入，/queue 管理，条目含 domain tag） |
| `state/jarvis/glossary.md` | **唯一词汇权威**：规划原语 + 认知协作词汇 + 文件角色 + 工作区速查 |
| `state/jarvis/learning.md § 2` | Tianjun 认知模型（/think 维护）：决策风格/质量标准/思维路径/沟通偏好/反模式/领域启发式（认知模式部分）|
| `state/jarvis/alignment.md` | 个人操作系统顶层哲学（北极星：Jarvis 式 companion）**每 session 必读** |
| `state/jarvis/alignment.md` | 跨域元原则层（现为单文件 sections） |
| `state/jarvis/alignment.md § 6` | 元原则索引 + 冲突优先级 + 激活路径 **每 session 必读** |
| `state/jarvis/alignment.md § 5` | 信息收集宪法（按信息/digest/订阅话题触发）|

### 记忆层
| 文件 | 用途 | 加载时机 |
|------|------|---------|
| `state/jarvis/learning.md § 1` | Bot 行为备忘录（纠正记录+偏好微调，行为纠正部分） | **每次初始化必读** |

### External Working Repos — 外部代码 repo 注册表

> Claude Project 是元数据/工作流层，不住代码。代码 repo 在 Desktop 或其他本地路径（避免 Google Drive 同步 node_modules / .git 卡死）。
> **每次写代码前查此表确认实际路径**，防止误改 Claude Project 内的 stale snapshot。

| 域 | 课程/项目 | 实际路径 | 远端 | 部署 | 备注 |
|---|---|---|---|---|---|
| coursework | CS411 Stage 4 | `~/Desktop/sp26-cs411-team032-TEAM32/` | github.com/cs411-alawini/sp26-cs411-team032-TEAM32 | https://cs411-215827104178.us-central1.run.app | Bot 无 GitHub Org read 权限，push 需用户 |
| coursework | CS425 MP2 | `~/Desktop/my425_mp2_go/` | gitlab.engr.illinois.edu/tianjun7/my425_mp2_go | — | 5 TA 已加 Reporter |

**新增条目时机：** 当域内涉及外部 repo 操作（git clone / npm install / 部署）时，立即在此表注册。
**详细映射：** 各 repo 的子目录用途见对应 `{domain}/{course}/progress.md` 的 "🗂️ Repo 位置" section。

### 域层（4 个 Bounded Context，OOP 封装）

> 每个域有：CLAUDE.md（域级规则注入）+ state.md（域入口+待办+lifecycle）+ outputs/（域产出）
> /boot {mode} → 读域 state.md → 跟随 📂初始化必读 指针 → 域内闭环工作

| 域 | 目录 | 入口 | 写权限 | 内容 |
|----|------|------|--------|------|
| **Career** | `career/` | `career/state.md` | 仅 career session | tracker / resume / jd / prep / outputs/(research+drafts) |
| **Coursework** | `coursework/` | `coursework/state.md` | 仅 study session | tracker / cs411 / cs425 / cs498 / outputs/(docx+mindmaps+concept-maps) |
| **Learn** | `learn/` | `learn/state.md` | 仅 learn session | backlog / outputs/(research+notes+prompts+drafts) |
| **System** | `system/` | `system/state.md` | system session（跨域特权，需 /apply） | methodology / tools / outputs/drafts/ |

**域 Output Lifecycle（每个 state.md 内）：**
```
📥 Pending Review → 🔄 In Progress → ✅ Consumed
/boot 时显示 pending count | /conclude 时自动追加新产出
```

### 全局产出层（跨域暂存，已精简）
| 目录/文件 | 内容 |
|-----------|------|
| `outputs/drafts/` | /apply 跨域暂存（域内草稿已迁至各域 outputs/drafts/） |
| `outputs/session-snapshots/` | /checkpoint 输出（跨域，所有模式共用） |
| `outputs/sources-registry.md` | 信息源注册表 |
| `outputs/research/` | 全局调研输出（pipeline 自动产出的跨域研究文件，非域归属） |

### 归档层
| 目录 | 用途 |
|------|------|
| `archive/drafts/YYYY-MM/` | /apply 执行后的 draft 归档（由 apply.md Step 5 自动触发） |
| `archive/snapshots/YYYY-MM/` | 用完的 /checkpoint 文件归档（手动或 /conclude Ghost Scan 触发） |
| `archive/queue-log/` | note-queue ✅ 条目定期导出（/conclude Step 2.5 触发） |

### 日志层
| 文件 | 用途 |
|------|------|
| `logs/daily/` | 每日学习日志 |
| `logs/weekly/` | 周复盘 |
| `logs/changelog.md` | 系统变更记录 |
| `logs/source-trace.log` | Spec Gate L1 审计轨迹（PostToolUse hook 自动写入：Read/WebSearch/WebFetch 记录） |

---

## File Registry — 漂移检测

> 每个关键文件的权威来源 + 上次更新时间。WORKSPACE.md 同步戳落后 CLAUDE.md → 说明本文件需要更新。

| 文件 | 权威来源 | 上次更新 | 触发同步条件 |
|------|---------|---------|------------|
| `AGENTS.md` | WORKSPACE.md + Claude shared-state model | 2026-04-01 | Codex 接入语义或共享状态约定变化 |
| `skills/README.md` | WORKSPACE.md + AGENTS.md + project skill inventory | 2026-04-28 | Codex skill 新增/退休/镜像 Claude command |
| `CLAUDE.md` | ROOT | 2026-03-29 | — |
| `WORKSPACE.md` | CLAUDE.md | 2026-04-26 | 任何 CLAUDE.md 结构变更 |
| `{domain}/CLAUDE.md` | ROOT + 域特定 | 2026-03-31 | 域规则变更时 |
| `{domain}/state.md` | /conclude（域内） | 2026-03-31 | Session 结束时更新对应域 |
| `config/protocols/*.md` | CLAUDE.md §对应Tier | 各异 | 对应规则更新时 |
| `state/focus.md` | /conclude（跨域排序） | 每次 session | Session 结束时 |
| `state/jarvis/glossary.md` | /sys-update only | 2026-03-29 | 新术语添加时 |
| `state/jarvis/learning.md § 1` | /conclude（行为纠正部分） | 2026-03-29 | 有行为纠正时 |
| `logs/changelog.md` | mid-session + /conclude | 2026-03-31 | 每次文件变更时 |

---

## Update Path Matrix — 更新路径矩阵

> 做任何变更前查此表，确认完成后需要同步哪些文件。**不在表里 = 漏更新。**

| 变更类型 | 必须更新的文件 | 执行时机 |
|---------|--------------|---------|
| 新增/修改 agent 适配入口 | 对应入口文件（如 `AGENTS.md`）+ WORKSPACE.md 路由 + `logs/changelog.md` | 立即（mid-session） |
| 新建 skill | WORKSPACE.md 路由 + `logs/changelog.md` | /skill-design Step 5 注册时 |
| 协议规则修改 | `CLAUDE.md` 或 `config/protocols/` + WORKSPACE.md 同步戳 | /sys-update 执行后 |
| 域内新文件 | 对应域 `state.md` 📂按需 + `logs/changelog.md` | 立即（mid-session） |
| 域内新产出 | 对应域 `state.md` 📥 Pending Review + `logs/changelog.md` | 立即（mid-session） |
| 全局新文件 | WORKSPACE.md 路由 + `logs/changelog.md` | 立即（mid-session） |
| 新增术语定义 | `state/glossary.md` — 唯一写入点 | /sys-update 或 inline |
| Session 结束 | `{domain}/state.md`（域内停点）+ `state/focus.md`（跨域排序）+ `logs/daily/` + `logs/changelog.md` | /conclude |
| 行为被纠正 | `state/jarvis/learning.md § 1` — 唯一写入点（行为纠正） | /conclude Step 5 |
| 文件归档 / 删除 | WORKSPACE.md 路由（移除或标注）+ `logs/changelog.md` | 立即（mid-session） |
| /apply 执行后（来自 drafts/） | `archive/drafts/YYYY-MM/` | 立即（apply.md Step 5） |
| /conclude Ghost Scan 归档 | `archive/drafts/` / `archive/snapshots/` / `archive/queue-log/` | /conclude Step 2.5 |

---

## 模式系统

| 模式 | 触发方式 | 加载协议 |
|------|---------|---------|
| 🎓 教学 | "我要学X"（有讲义/PDF） | `/teaching` Skill |
| 🛠️ 工具学习 | "学习X工具"/"学Claude Code"等（无固定讲义） | `/spiral` Skill |
| 🧠 方法论 | "讨论X"/"X的设计取舍"/自动识别 | 无额外协议，Frayer + trade-off |
| 🔧 做题 | "我要做X，激活做题协议" | `/solve` Skill |
| 📝 简历 | "简历模式"/"帮我写简历" | `config/protocols/resume.md` |
| 💬 对话 | 默认 | 无 |

**自动识别（对话模式下）：**
- "为什么/怎么 + 技术概念" → 建议教学模式（询问用户）
- 包含代码/报错 → 建议做题模式（询问用户）
- "设计/架构/取舍/比较" → 直接进方法论模式
- "学X工具/框架" + 无固定讲义 → 建议工具学习模式（询问用户）

---

## Git 式对话规则

**pull = 对话开始** → 执行初始化协议

**incremental updates（mid-session，即时执行）** → 新建/修改文件后立即：
```
→ logs/changelog.md 追加条目（格式 YYYY-MM-DD-#N）
→ WORKSPACE.md 路由表更新（新建加指针，归档加标注）
```

**/conclude = 对话结束** → 触发词："帮我记录今天的日志"/"今天先到这里"/"结束"/"收工"/"更新log"//conclude
```
Step 1 → Session summary（done / pending）
Step 2 → File audit：验证本次所有变更已有 changelog 条目 + WORKSPACE 路由
Step 3 → logs/daily/YYYY-MM-DD.md（追加，不覆盖）
Step 4 → state/focus.md（更新停点+待办）→ 若有未完成的 🎓/🛠️/🔧 任务，必须写 📂 上下文初始化读取顺序
Step 5 → state/jarvis/learning.md § 1（行为纠正，仅当本次有被纠正或发现新模式时追加）
Step 6 → 输出并写入 `Next Session Bootstrap`：下一步命令 / 领域 / 必读文件 / 精确停点 / 验证方式
```

**#N 分配规则：** #N = 对话 ID，不是 commit 次数。同一个对话窗口内多次 commit 沿用同一个 #N；续接对话（上下文满后新开的同日对话）也沿用同一个 #N，标题累积追加主题。目的是 changelog → 溯源到对话窗口，便于出问题时回查。

**commit 最后一步：** Bot 提醒用户"请将本对话标题改为 `YYYY-MM-DD-#N — 简短描述`"（多主题时用 ` + ` 连接）

**全局规则：** 任何模式下，新建/重写/修改用户文件前，必须先说明理由和方案，用户 approve 后才执行。

**降级机制：** 对话超 10 轮未 commit → Bot 主动提醒"要不要先保存进度"

---

## 合规标注（仅教学/做题/简历模式）

每次输出结尾附加：
```
[合规自检 | 协议: X | Phase Y Step Z]
本步规则原文: "..."
实际执行 / 遗漏项 / ⏸️ 等待
```
方法论模式和对话模式不要求。
