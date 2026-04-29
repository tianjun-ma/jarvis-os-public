> Created: 2026-04-29 | Part of Jarvis OS public docs

# Agent Layer vs Model Layer — 哪条规则该放哪里

## 核心框架

CC in Action 的第一课：你写的每条规则，都属于两个 layer 之一。

**Model Layer** — LLM 生成行为。包括推理风格、输出格式、主动建议、语气控制。  
**Agent Layer** — CC runtime 执行行为。包括工具调用拦截、文件写入权限、schema 验证。

混淆两者是最常见的系统设计错误。把该用 hook 拦截的规则写成 prompt prose，长 session 后一定漂移；把该用 prompt 引导的风格规则写成 hook，根本无法实现（hook 看不到生成内容）。

## 判断标准（一句话）

> 能写成"发生 X 工具调用时检查 Y"→ Agent layer → hook  
> 不能 → Model layer → skill prompt

## Agent Layer 工具箱

| 工具 | 机制 | 例子 |
|------|------|------|
| PreToolUse hook | Write/Edit 前拦截，exit 2 = 硬 block | `check_routing.py`：新文件必须从 boot 入口可达 |
| PostToolUse hook | 工具执行后注入反馈，触发自修正 | digest schema 校验：字段缺失 → additionalContext 回传 |
| `allowed-tools`（YAML） | skill 级别限制可用工具，CC runtime 机械执行 | `/teach` 只允许 Read/Grep，禁止 Write |

## Model Layer 工具箱

| 工具 | 机制 | 例子 |
|------|------|------|
| Skill-loaded prompt | 触发时加载进 immediate attention window | `/teach` 的 Frayer 教学流程 |
| CLAUDE.md prose | session 开始时全量注入 | 输出节奏控制（15-25 行甜区） |
| Session Contract | 对话初始化时锚定范围 | "本次范围：1. 做 X  2. 做 Y" |

Skill prompt 比 CLAUDE.md prose 更可靠：prose 在长上下文中间位置会被遗忘（lost-in-the-middle 效应），而 skill 在触发时才加载，始终在 immediate attention 内。

## Skills 的混合本质

Skills = **90% model layer + 10% agent layer**。

- 90%：instruction body 是 prompt，model 尽力遵守但无硬性保证
- 10%：`allowed-tools` YAML 字段是 agent layer，CC runtime 机械执行，不受 model 状态影响

这意味着：不要依赖 skill instruction 做 enforcement，那是 model 尽力而为。需要 enforcement 的规则，提取到 hook。

## 关键句

> **Hooks enforce at the tool boundary, not at the generation boundary.**

Model 说了什么（generation boundary）→ hook 管不了。  
Model 调用了什么工具（tool boundary）→ hook 可以拦截、验证、阻止。

## 实践建议

1. 新写一条规则时，先做 classification test
2. 如果一条规则反复被违反，检查它是否放错了 layer
3. Agent layer 规则不需要写进 CLAUDE.md（hook 会自己执行）
4. Model layer 规则尽量装进 skill 而非全局 prose

## 参考

- Anthropic "Building Effective Agents" — workflow patterns
- Claude Code Hooks Official Guide — PreToolUse / PostToolUse 机制
- CC in Action session notes — layer classification framework
