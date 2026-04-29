# 86 — Jarvis: Industrial-Grade Rule Enforcement
> Jarvis Harnessization v2 — Runtime Interface Design
> Created: 2026-04-29 | Domain: system
> Sources: Anthropic "Building Effective Agents" · CC Hooks Official Docs · OpenClaw patterns

---

## Core Insight: README 不等于 Runtime

写在 CLAUDE.md 里的规则 = README。Model 读了，但在长 context 中会稀释、漂移、遗忘。

工业级系统的做法：**按层分类规则，每层用对应的强制机制**。不是写更多规则，是把规则放到正确的层。

---

## Rule Classification: 哪条规则属于哪层

**判断标准（一句话）**：这条规则能写成 "发生 X 工具调用时，检查 Y" 的形式吗？
- 能 → **Agent layer**，hook 化，机械执行
- 不能 → **Model layer**，放进常驻 skill context，影响 attention

| 规则 | 层 | 强制机制 |
|---|---|---|
| Write 前路由可达性检查 | Agent | PreToolUse hook |
| Write 前必须有 Grep/Glob（搜索优先）| Agent | PreToolUse hook |
| Digest/structured 输出格式验证 | Agent | PostToolUse quality loop |
| Skill 只能调用声明的工具 | Agent | SKILL.md `allowed-tools` YAML |
| Bootstrap 是否完整 | Agent | SessionStart hook |
| 输出长度 / 风格 / 腔调 | Model | Skill-loaded prompt |
| 主动推荐术语（/vocab）| Model | Skill-loaded prompt |
| 多 agent 能力边界声明 | Config | AGENTS.md capability block |

---

## 三个工业级模式

### Pattern A: PreToolUse Gate（硬拦截）

**来源**: [CC Hooks Official Guide](https://code.claude.com/docs/en/hooks-guide)

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Write|Edit",
      "hooks": [{ "type": "command", "command": "python .claude/hooks/check_routing.py" }]
    }]
  }
}
```

- exit 0 = 放行
- exit 2 = **硬 block**（比 bypassPermissions 更强，hook 在权限检查之前执行）
- 可修改 tool input（v2.0.10+）：自动修正路径、redact secrets、dry-run 注入

**Jarvis 现有**: `check_routing.py`（Write 路由检查）
**扩展点**:
- Search-first gate：Write/Edit 前检查 session 是否有过 Grep/Glob 调用
- Bootstrap gate：任意工具前检查 Next Session Bootstrap 存在

---

### Pattern B: PostToolUse Quality Loop（评估-修正循环）

**来源**: Anthropic ["Building Effective Agents"](https://www.anthropic.com/research/building-effective-agents) § Evaluator-Optimizer

```
Tool executes
  → PostToolUse hook validates output against schema
      PASS → continue
      FAIL → return additionalContext: "output missing field X / wrong format"
           → agent receives feedback, self-corrects, re-runs
```

不是让 model 自觉——是让执行结果流回 agent context，触发自动修正。

**Digest 漂移修复**:
```python
# PostToolUse hook for /digest-review
output = read_last_digest_output()
schema_errors = validate_against_pydantic_schema(output, DigestSchema)
if schema_errors:
    return {"additionalContext": f"Digest output invalid: {schema_errors}. Re-run."}
```

`DigestSchema` 强制：来源 / 核心内容 / Apply到你系统 / 行动项（4 字段）+ candidates ≤ 5

---

### Pattern C: Skill-Loaded Prompt（Model Layer 最佳实践）

**来源**: CC in Action + OpenClaw `SOUL.md` 注入模式

Model-layer 规则（风格/术语/proactive behavior）**写在专用 skill 里，而不是 CLAUDE.md 全局 prose**。
- Skill 触发时加载进 immediate context → model attention 更集中
- 比埋在 CLAUDE.md 第 N 层更可靠

**`/vocab` skill 设计**（解决术语提示缺口）:
```yaml
# SKILL.md frontmatter
name: vocab
description: "当用户用描述性语言表达精确技术概念时，自动激活"
allowed-tools: Edit  # 只能写 glossary.md
```
行为：检测用户"摸索一个词"的信号 → 输出 `[术语推荐] 你描述的是 X（行业术语），Jarvis 内部叫 Y` → 写入 `state/jarvis/glossary.md`

---

## 7 痛点 → Pattern 映射

| 痛点 | Pattern | 具体机制 | 状态 |
|---|---|---|---|
| 接续失败 | A | SessionStart → verify_bootstrap | ✅ 已有（需验证真实 session）|
| Skill 不执行 | A | verify_skills.py pre-session | ✅ verify_skills.py PASS（36 skills, 32 trigger WARN） |
| Digest 漂移 | B | PostToolUse + DigestSchema | ⏳ schema checker 待写 |
| 搜索优先违反 | A | PreToolUse Write → check Grep/Glob | ⏳ hook 扩展待写 |
| 多 agent 能力边界 | Config | AGENTS.md capability block | ⏳ 需 diff 审批 |
| 输出过长/腔调 | C | /recenter skill + pacing rule | ✅ 已有（model layer，无法机械化）|
| Subagent 黑盒 | — | progress marker file workaround | ⚠️ 架构限制 |
| 术语提示缺口 | C | /vocab skill | ⏳ /skill-design 待走 |

---

## jarvis doctor — 统一健康入口

**参考**: OpenClaw `openclaw doctor` + Kubernetes readiness probe 模式

```bash
python system/tools/jarvis/jarvis_doctor.py [--root .]
```

| Section | 检查内容 | 工具 | 状态 |
|---|---|---|---|
| Context Health | Bootstrap 字段完整 + daily log 有 block | verify_bootstrap.py | ✅ |
| Skill Health | SKILL.md YAML 合法 + trigger 非空 | verify_skills.py | ✅ |
| Artifact Health | 新文件路由可达 | verify_routes.py | ✅ |
| Log Health | Changelog 格式合规 | verify_log_event.py | ✅ |
| Schema Health | Digest 等 structured 输出符合 schema | digest_schema_check.py | ⏳ 待写 |
| Capability Health | AGENTS.md 有 Claude/Codex capability block | inline check | ⏳ 待写 |

---

## 实施优先级

| # | 工作 | Pattern | 预估 | 解决痛点 |
|---|---|---|---|---|
| **P1** | `verify_skills.py` | A | ✅ Done | Skill 不执行 |
| **P2** | Search-first PreToolUse hook | A | 30min | 搜索优先 |
| **P3** | DigestSchema + PostToolUse checker | B | 2h | Digest 漂移 |
| P4 | AGENTS.md capability block | Config | 30min | 多 agent 边界（需审批）|
| P5 | `/vocab` skill | C | 1h | 术语提示 |
| P6 | `jarvis_doctor.py` wrapper | — | 1h | 统一入口 |

---

## 参考来源

- [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [CC Hooks Official Guide](https://code.claude.com/docs/en/hooks-guide)
- [CC Hooks Production Patterns (Pixelmojo)](https://www.pixelmojo.io/blogs/claude-code-hooks-production-quality-ci-cd-patterns)
- [CC Hooks: Deterministic Control Layer (Dotzlaw)](https://www.dotzlaw.com/insights/claude-hooks/)
- OpenClaw doctor/skills/sandbox 分析 → `outputs/session-snapshots/2026-04-29-handoff-to-claude-system-runtime-interface-openclaw.md`

---

## OpenClaw 对比表（2026-04-28 scan 产出）

| OpenClaw 机制 | Jarvis 现有 | 缺口 | 建议 checker |
|---|---|---|---|
| `openclaw doctor` | 3 分散 verifier | 无统一入口 | jarvis_doctor.py |
| `skills list/info/check` | verify_skills.py | ✅ 已对等 | — |
| `sessions/*.jsonl` tool audit | source-trace.log（部分）| 不完整 | 扩展 PostToolUse hook |
| Sandbox modes (off/non-main/all) | Claude 有 hooks，Codex 无 | Capability 声明缺 | AGENTS.md capability block |
| `SOUL.md` | `CLAUDE.md` + `AGENTS.md` | ✅ 已对等 | — |
| `allowed-tools` in SKILL.md | CC 原生支持 | ✅ | — |

---

## Git 双 Repo 与本设计的关系

上 git 后的变化：
- `logs/changelog.md` → 可降级为人类可读摘要（git log 替代追踪功能）
- Ghost file 检测 → `git status` 替代（/scan 可简化）
- `verify_routes.py` → **仍然需要**（git 是 infra 层路由 = 文件存不存在；verify_routes 是 agent 感知层路由 = 文件能不能被 bot 找到）

Public repo 只包含 framework 层：hooks / skills / verifiers / docs。
Private repo 包含全量：+ state / logs / outputs / career / coursework。

分离标准和本文件 § Rule Classification 一致：framework 文件是 agent 机制，personal 文件是 state。
