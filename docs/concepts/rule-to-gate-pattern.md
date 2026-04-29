> Created: 2026-04-29 | Part of Jarvis OS public docs

# Rule → Gate Pattern — 从 README 规则到机械执行

## 问题

写在 Markdown 里的规则（"写文件前必须搜索"、"输出不超过 25 行"）本质是对 model 的请求，不是对 runtime 的指令。长 session 后三种失败模式必然出现：

1. **Context dilution** — 规则在上下文中间位置，被 model 注意力遗忘
2. **Confident bypass** — model 自信地跳过规则，甚至没意识到规则存在
3. **Specification drift** — 规则被字面遵守但语义偏移（"我搜了"但 pattern 不相关）

## 解决：Rule → Gate 迁移

把规则重写为 gate：**发生 event 时 → binary check → proceed / block**。

```
Event（触发点）  →  Condition（外部事实检查）  →  Proceed / Block
  tool call           Grep/Glob 结果                deterministic
```

Gate 的核心区别：检查的是**外部可验证事实**，不是 model 的自我判断。

## Gate Design Principles（3 条）

### 1. Tool-Call-Result-Bound > Bot-Judgment-Bound

好的 gate 条件："本 session 是否有 Grep 调用且 pattern 包含任务核心名词？"  
差的 gate 条件："我觉得应该已经搜过了。"

前者可以从工具调用历史中验证，后者依赖 model 的主观记忆。

### 2. 枚举列表必须配"不含"条款

定义豁免列表时，同时声明什么**不在**豁免范围。防止 model 用类比推理把不相关项塞进豁免。

例：routing 豁免包含 `logs/daily/**`、`archive/**`。显式声明 `outputs/research/**` 不豁免，即使它"看起来像"输出目录。

### 3. 跨 gate 联动 > 单 gate 内部修补

当一个 gate 反复被绕过，不要在 gate 内加更多子条件。检查是否需要第二个 gate 在不同触发点拦截。

例：search-first gate 在 pre-draft 被绕过（"这不是 artifact"）→ 加 pre-write gate 在 Write 调用时再检查。两个 gate 互补，而非一个 gate 写得更复杂。

## 三种工业模式

### Pattern A: PreToolUse Gate（硬拦截）

触发：Write/Edit 工具调用前。检查外部条件。exit 2 = 硬 block，model 无法绕过。

```json
{
  "PreToolUse": [{
    "matcher": "Write",
    "hooks": [{ "type": "command", "command": "python .claude/hooks/check_routing.py" }]
  }]
}
```

Jarvis 实例：`check_routing.py` — 新文件必须从 boot 入口 BFS 可达，否则 block。

### Pattern B: PostToolUse Quality Loop（Evaluator-Optimizer）

触发：工具执行后。验证输出 schema。失败 → 通过 `additionalContext` 回传错误描述 → model 自修正。

不阻塞执行，而是注入反馈形成闭环。适合输出格式校验。

### Pattern C: Skill-Loaded Prompt（Model Layer 最佳实践）

不能做成 hook 的规则（风格、语气、输出长度）→ 装进 skill prompt，触发时加载进 immediate attention。比 CLAUDE.md 全局 prose 可靠，因为 skill 在使用时才注入上下文。

## CC Hook 机制速查

| exit code | 含义 | 效果 |
|-----------|------|------|
| 0 | 放行 | 工具调用正常执行 |
| 2 | 硬 block | 工具调用被阻止，model 收到 block 原因 |

Hook 在 permission check 之前执行。exit 2 是无条件阻止，不存在"用户可以覆盖"的路径。

## 迁移清单（Jarvis 已完成）

| 原始规则（prose） | 迁移后（gate） | 模式 |
|---|---|---|
| "新文件必须注册在路由链中" | `check_routing.py` PreToolUse | A |
| "conclude 必须包含 bootstrap block" | `verify_bootstrap.py` 格式检查 | B |
| "changelog 条目必须结构化" | `verify_log_event.py` | B |

## 什么不能做成 gate

关于 model 生成内容的规则（语气、长度、风格、主动建议）无法 gate 化——hook 看不到生成内容，只看到工具调用。这类规则的最佳归宿是 skill-loaded prompt（Pattern C）。

## 参考

- Jesse Vincent "Rules and Gates" — gate 设计理论
- Claude Code Hooks Official Guide — exit code 语义与 hook 配置
- Anthropic "Building Effective Agents" — Evaluator-Optimizer workflow
