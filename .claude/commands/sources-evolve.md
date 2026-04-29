---
description: "每周信息源自动进化：扫描 digest 产出，提议提升/降级/新增，维持信息源注册表的 ROI"
---

# /sources-evolve — 信息源每周进化

## 触发条件
- 每周日 10:00 scheduled task 自动触发
- 手动输入 `/sources-evolve`

## 核心设计原则

信息源不是一次配完就不动的清单。每周自动 review：
- 产出多的源 → 提升层级
- 30 天无产出的源 → 提议降级或移除
- digest 里多次提到但未注册的名字 → 候选新源

**三层哲学锚定**（与 sources-registry.md 同步）：
- Layer 1 = 加工过的高质量信息（ROI 最高）
- Layer 2 = 高质量第一手来源
- Layer 3 = 第一性原理

## 执行流程

### Step 1 — 扫描上周数据

读取：
- `learn/outputs/notes/digest/` — 过去 7 天的 digest 文件
- `learn/outputs/notes/digest/archive/` — 用户已消化的历史 digest
- `outputs/sources-registry.md` — 当前注册表
- `learn/outputs/daily-digest/` — 上周原始 digest

### Step 2 — 打分统计

对每个已注册源，统计过去 30 天：
- ✅ 产出行动项次数
- 📌 备查次数
- 💤 跳过次数
- 🔀 路由到主线次数

对 digest 文本做 entity extraction，统计"未注册但被提到"的名字（作者/项目/频道），累计出现 ≥ 2 次 = 候选新源。

### Step 3 — 输出进化提议

```markdown
# 信息源进化提议 — YYYY-MM-DD

## 编辑摘要
[1-2 句话：本周最显著的变化是什么]

## 📈 提升建议（自动应用，低风险）
| 源 | 当前层 | 建议层 | 理由 |
|---|---|---|---|
| [name] | 👀 观察区 | 🌐 一手源 | 本月 3 条 ✅ + 0 💤 |

## 📉 降级/移除建议（需审批）
| 源 | 当前层 | 建议 | 理由 |
|---|---|---|---|
| [name] | 👀 观察区 | 🗑️ 黑名单 | 60 天 0 产出 |

## ➕ 新增候选（需审批）
| 候选名 | 出现次数 | 引用上下文 | 建议层 |
|---|---|---|---|
| [name] | 3 | "...被 Simon Willison 推荐..." | 👀 观察区 |

## 📊 健康指标
- 总源数：N | Layer 1: X / Layer 2: Y / Layer 3: Z
- 上周产出：✅ N / 📌 M / 💤 K
- 低产出源：W 个 (30 天 ≤ 1 产出)
- 时间分配实际 vs 目标：Layer 1 [实际 %] vs 60% / Layer 2 [%] vs 30% / Layer 3 [%] vs 10%
```

### Step 4 — 自动应用 + 审批

**自动应用（低风险）：**
- 提升（下层 → 上层）
- 新增到 👀 观察区

**等待审批（高风险）：**
- 降级（上层 → 下层）
- 移除 / 加入 🗑️ 黑名单
- 新增直接进 🌐 一手源（绕过观察区）

审批方式：输出提议后等用户回复"批准 #1 #3 #5"或"全批准"或"全拒绝"。

### Step 5 — 写入变更

对批准的变更：
- 直接修改 `outputs/sources-registry.md`
- 修改 `config/ai-digest-config.yaml`（加/删 RSS feed）
- 写一条 changelog 到 `logs/changelog.md`

### Step 6 — 归档提议

提议文件写入 `learn/outputs/sources-evolution/YYYY-MM-DD-proposal.md`，用户决策记录在文件末尾。

## 节奏规则

- **一次一类**：提升 → 降级 → 新增，分三段输出，等用户回复"继续"
- 单周提议总数 ≤ 10 条，超过优先级裁剪
- 30 天评估窗口，不用 7 天（避免单次 digest 波动误判）

## 失效条件

- 连续 2 周无产出（digest 全空）→ 不运行，提示"信息源无输入"
- 连续 2 周用户全拒绝 → 暂停 4 周，重新校准标准

## 与其他 skill 关系

| 协议 | 关系 |
|---|---|
| /digest-review | 产出原始数据供本 skill 消化 |
| /sync | 可查看本周 evolve 状态 |
| /note | 手动添加源走 /note 不走本 skill |
