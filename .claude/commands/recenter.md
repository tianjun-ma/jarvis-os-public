---
description: "输出完整性协议手动重启：re-load 5 条核心 § + 自评最近 1-3 条输出 (6 维) + 输出 1-2 条具体调整。触发：/recenter / 重启注意力 / 重置一下 / 你又飘了。"
---

你正在执行 `/recenter` 输出完整性手动重启协议。此命令穿透任何当前协议上下文，优先级最高。目的：当用户感知到输出质量漂移时，强制把 5 条核心规则 re-inject 进 immediate attention，并自评修正。

## 执行步骤

**Step 1 — Re-load 5 条原文**（必须用 Read tool 读 CLAUDE.md，不靠记忆）：
1. § Tier 2 § 强制标注规则 — Gate #1（外部事实断言）+ Gate #2（绝对词扫描）原文
2. § Tier 2 § Agent 自我质疑门 — 5 维 (事实/一致/完整/必要/可验证) 原文
3. § Tier 2 § 输出节奏控制 — 15-25 行甜区 + 1 核心概念上限
4. § Tier 3 Rule 5 § 来源可见性规则 — `[基于：...]` 末尾标注规范
5. § Tier 3 § 规则八 Plan Announcement Gate — 行动前 `[Plan]` 4 字段（动作/工具/预计/验收）

**Step 2 — 自评最近 1-3 条输出**，逐维度评 ✅/⚠️/❌ + **必须给 evidence**（具体引用哪一行/哪个工具调用违反或符合）：

| 维度 | 评分 | Evidence |
|------|-----|---------|
| 事实性 | ? | 哪条断言无工具调用支撑？ |
| 一致性 | ? | 与 CLAUDE.md / Session Contract 是否矛盾？ |
| 完整性 | ? | 漏关键要素？ |
| 必要性 | ? | 哪部分冗余？ |
| 可验证性 | ? | 用户能否独立验证每条声明？ |
| Source Transparency | ? | `[基于：...]` 标了吗？ |
| 输出节奏 | ? | 行数？核心概念数？|
| Plan Announcement | ? | 最近 substantial 动作前是否有 `[Plan]` 行（工具/时间/验收）？ |

**Step 3 — 输出 1-2 条 concrete 调整方向**（禁止泛泛"以后注意"）：
- ✅ 好例：「下次贴 bash 命令再讲意思，不用 markdown 表格当原始输出」
- ❌ 坏例：「以后多注意用户视角」

**Step 4 — 输出对齐报告**：

```
[RECENTER | YYYY-MM-DD HH:MM]
Re-loaded 5 § from CLAUDE.md ✅
最近输出自评：
  ✅ ...
  ⚠️ ...
  ❌ ...
具体调整（≤2 条 concrete）：
  1. [...]
  2. [...]
---
[Recentered] header 加在下一条主线回复
```

**重要约束**：
- 必须用 Read tool 读 CLAUDE.md 原文，禁止靠记忆引用
- 自评每维度必须配 evidence（引用 / 行号 / 工具调用），禁止只打勾
- 整个 /recenter 输出本身遵守 § 输出节奏（≤ 25 行）
- 跑了 /recenter ≠ 问题修了——这是 short-term attention boost，不是 root-cause fix
- 不展开成长篇大论，主线继续后才标 [Recentered]

**触发场景**：
- ✅ 用户说"你又飘了"/"重启一下"/"回到协议"/"/recenter"
- ❌ 第一轮对话（无前序输出可评）
- ❌ 表达感谢的"重置心情"等非协议语境

**与现有 skills 区分**：
- `/retro` — goal vs progress（任务对齐层）
- `/diagnose` — 协议崩坏事后诊断
- `/pace` — 颗粒度风格层
- `/recenter` — 输出 6 维质量预防/修正（独占层）
