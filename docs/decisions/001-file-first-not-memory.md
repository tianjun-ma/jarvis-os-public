> Created: 2026-04-29 | Part of Jarvis OS public docs

# ADR-001: File-First, Not Memory

**Status**: Accepted  
**Date**: 2026-04-29

## 决策

Jarvis 的状态层基于 Markdown 文件（Google Drive 同步），不基于 LLM memory。

文件是 durable truth。LLM memory 不是。

## 背景

构建 personal AI companion 系统时，状态持久化有三条路：

| 方案 | 优势 | 致命缺陷 |
|------|------|----------|
| LLM native memory | 零配置，开箱即用 | 不可审计、会丢、会 hallucinate、跨 provider 不可迁移 |
| 向量数据库 RAG | 语义检索强 | 复杂度高、需维护 embedding pipeline、个人用户 overkill |
| Markdown 文件 + 云同步 | 人类可读写、git 可追踪、任何 LLM 都能接入 | boot 时间长、需要路由系统 |

用户原话："记忆系统是小头，只要有文件管理就行，难的是接口问题。"

这句话定义了架构方向：不追求"更智能的记忆"，而追求"更可靠的文件发现"。

## 详细理由

### 1. LLM Memory 不可靠

LLM memory 的三个结构性问题：
- **会丢** — provider 升级、context 压缩、跨 session 传递均可能丢失条目
- **会 hallucinate** — model 可能"记住"从未发生的事，且无法从外部验证
- **不可审计** — 用户无法直接查看、编辑、回滚 memory 内容

这三条在 companion 系统中是致命的——companion 的价值建立在"它真的了解你"之上，如果记忆不可靠，信任链断裂。

### 2. 文件天然跨 provider

同一套 Markdown 文件可以被 Claude、GPT、Codex、Gemini 读取。切换 LLM provider 时，零迁移成本。

这不是理论优势——Jarvis 实际同时使用 Claude Code（主力）和 Codex（后台 agent），两者读同一套文件。如果状态锁在某个 provider 的 memory 里，多 agent 协作不可能。

### 3. 人类可直接编辑

用户可以用任何文本编辑器打开 `state/focus.md`，手动修改优先级。不需要通过 AI 界面，不需要特殊工具。

这保证了一个关键属性：**用户始终拥有系统的最终控制权**。AI 可以建议修改，但用户可以随时绕过 AI 直接改文件。

### 4. Git 可追踪

每次文件变更都有 commit 记录。可以 `git log` 查看状态演变历史，可以 `git diff` 对比两个时间点的差异，可以 `git revert` 回滚错误修改。

LLM memory 没有这些能力。

## 代价

这个决策不是免费的：

1. **Boot 时间长** — 每次新 session 需要 Read 多个文件才能恢复上下文（当前 boot 读 5-8 个文件）
2. **需要路由系统** — 文件多了之后，"怎么找到正确的文件"本身成为问题。Jarvis 为此建了 BFS routing 检查（`check_routing.py`）和 boot 入口体系
3. **手动维护成本** — 文件结构需要人工设计和维护，不像 RAG 可以自动索引

这些代价是可接受的。Boot 时间长换来的是决策质量（厚状态 > 无状态）。路由系统是一次性投入。手动维护是 companion 系统的设计约束，不是 bug。

## 替代方案评估

**向量数据库 RAG：** 语义检索能力强，但对个人 companion 系统来说复杂度过高。需要维护 embedding pipeline、处理 chunk 边界、应对 retrieval 质量波动。在文件数量 < 200 的场景下，BFS routing + Grep 已经足够。

**LLM Native Memory：** 上面已分析。核心问题是不可审计和不可迁移。

**混合方案（文件 + memory 辅助）：** 理论上可行，但增加了一致性维护负担——文件和 memory 说法不一致时以谁为准？File-first 通过"只有一个 source of truth"消除这个问题。

## 参考

- `docs/concepts/pain-map.md` — 痛点 #1（接续失败）的根因就是 Context Interface 不完善
- `CLAUDE.md § 设计原则` — "厚状态 > 无状态" 是第一条设计原则
- Draft 86 — Context Interface 设计基于 file-first 假设
