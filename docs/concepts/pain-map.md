> Created: 2026-04-29 | Part of Jarvis OS public docs

# Jarvis OS 七个痛点 — 为什么需要 Runtime Interface

## 痛点全景

在 Jarvis OS 运行数月后，反复出现的问题收敛为七个痛点。它们不是孤立 bug，而是同一个根因的不同表现。

| # | 痛点 | 描述 | 根因层 |
|---|------|------|--------|
| 1 | 接续失败 | 新 session 找不到上次停在哪，重复问"我们上次做到哪了" | Context Interface |
| 2 | Skill 不执行 | agent 知道该做什么、说了该做什么，但没有实际调用对应工具 | Capability Interface |
| 3 | 输出过长/机器人腔 | 表格套表格、bullet 套 bullet，不说人话 | Model layer（非 interface） |
| 4 | Subagent 黑盒 | 背景 agent 在跑，看不到进度、不知道有没有卡住 | 架构限制（CC 当前无 subagent 可见性） |
| 5 | 搜索优先违反 | 该先查文件再回答，但 model 靠记忆直接输出，结果有误 | Verification Interface |
| 6 | 多 agent 能力边界不清 | Claude/Codex/GPT 各能做什么，全靠用户猜和试 | Capability Interface |
| 7 | Digest 漂移 | 校准输出格式的对话无限循环，永远对不齐 | Verification — output schema 无 enforcement |

## 根因分析

七个痛点的共同根因：**Jarvis 没有 runtime 可见性，全靠 model 自觉**。

具体来说：
- **Context Interface 缺失** — 没有标准化的 session 交接协议，每次新 session 都是"冷启动 + 盲搜"
- **Capability Interface 缺失** — 没有声明"我能做什么"的注册表，skill 的可用性靠 model 的 description 触发（model layer），不靠 runtime 查表
- **Verification Interface 缺失** — 没有输出 schema enforcement，格式合规全靠 prompt 约束

Model layer 的问题（#3 输出过长）不在此框架内——那是 prompt engineering，不是 runtime interface。架构限制（#4 subagent 黑盒）是 CC 平台级约束，Jarvis 只能做有限缓解。

## 解决方案：5 个 Runtime Interface

Draft 86 设计了统一的 Runtime Interface 层，覆盖上述根因：

| Interface | 职责 | 解决痛点 |
|-----------|------|----------|
| Context Interface | session 交接、checkpoint、状态恢复 | #1 接续失败 |
| Capability Interface | agent/skill 能力注册表、可用性查询 | #2 Skill 不执行、#6 能力边界不清 |
| Tool Interface | 工具调用权限、allowed-tools enforcement | #2 补充（执行层） |
| Artifact Interface | 输出产物注册、路由可达性 | 间接缓解 #1（产物可被下次 session 发现） |
| Verification Interface | output schema、质量循环、搜索先行 gate | #5 搜索优先违反、#7 Digest 漂移 |

## 统一入口：jarvis doctor

五个 Interface 不是独立运行的——它们通过 `jarvis doctor` 命令统一暴露。

```
jarvis doctor
├── context   — session 交接完整性检查
├── skills    — skill YAML 合法性 + description 触发率
├── tools     — hook 健康度 + allowed-tools 一致性
├── artifacts — 路由可达性 BFS
└── verify    — output schema 覆盖率 + gate 触发记录
```

每个子命令输出 PASS / WARN / FAIL，不输出散文。目标：任何人运行一次就知道系统哪里不健康。

## 关键认知

- 痛点 #3（输出过长）和 #4（subagent 黑盒）不在 Runtime Interface 范围内——前者是 model layer 问题，后者是平台限制
- Runtime Interface 不替代 CLAUDE.md——CLAUDE.md 仍然是 model layer 规则的载体，Interface 处理 agent layer
- 五个 Interface 的优先级：Context > Verification > Capability > Tool > Artifact（按痛点频率排序）

## 参考

- Draft 86 — Runtime Interface 完整设计
- `docs/concepts/agent-vs-model-layer.md` — layer 分类框架
- `docs/concepts/rule-to-gate-pattern.md` — gate 迁移方法论
