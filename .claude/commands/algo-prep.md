---
description: "算法备考模式：模式识别 → 概念检查 → 独立作答 → CoVe 验证 → append-only 覆盖记录 → 面试前 gap 检测。源自 ByteDance 4/6 面试 lesson——区间DP/Game Theory 没覆盖追踪导致挂面试。触发：/algo-prep [LC题号|模式名]、'/algo-prep next'、'/algo-prep review YYYY-MM-DD'、'算法训练模式'、'刷题训练'。"
allowed-tools: Read, Write, Edit, Glob, Grep
---

# /algo-prep — Algorithm Pattern Training Orchestrator

**触发词：** `/algo-prep [LC题号|模式名]`、`/algo-prep next`、`/algo-prep review [YYYY-MM-DD]`、"算法训练模式"、"刷题训练"

**不触发场景：**
- "我要做这道题"（单纯解题，无训练意图）→ /solve
- "教我 DP"（纯概念学习，无代码产出）→ /teach
- "帮我看看代码哪错了"（debug）→ /solve
- 已在 /solve 中间且用户要继续完成当前题 → 不打断

---

## Design Philosophy

**为什么存在：** 2026-04-06 ByteDance Dev Infra intern 一面挂——题目是 LC 486 模式（Predict the Winner，区间 DP / Game Theory）。失败根因不是不会，而是**没有覆盖追踪**告诉用户"区间 DP 你 N 周没碰了"。

`/solve` 是单题反应式（"帮我解 LC X"），`/teach` 是被动概念注入（"讲讲 DP"），两者都没有：
1. 覆盖追踪（哪些模式碰过、何时碰的、熟练度多少）
2. Pattern-first 训练编排（先识别模式 → 再独立写）
3. Pre-interview gap 检测（面试前 7 天自动告警未覆盖模式）

`/algo-prep` 是训练编排器，不替代 /solve 或 /teach——它**调用**它们作为子流程，自己负责训练状态管理。

**类比**：/solve 是一组 reps，/algo-prep 是 workout program。

---

## Architecture Overview

```
/algo-prep (orchestrator)
    │
    ├── Phase 0: 模式识别
    │     ├─ reads career/outputs/research/LeetCode高频模式框架-2026.md
    │     └─ reads career/outputs/research/lc-pattern-coverage.md (auto-init if missing)
    │
    ├── Phase 1: 概念检查 + inline mini-loop（不调 /teach）
    │
    ├── Phase 1.5: 推导问题（pattern derivation）
    │
    ├── Phase 2: 独立作答（hard rule: 零提示）
    │
    ├── Phase 3: CoVe 验证（调用 /solve CoVe 子流程）
    │
    ├── Phase 4: append-only 记录（直写 lc-pattern-coverage-log.md，bypass /apply）
    │
    └── Phase 5: Gap 检测 + 汇总重建
          ├─ reads state/focus.md (面试日期检测)
          └─ writes lc-pattern-coverage.md (regenerated, 走 /apply)
```

**两层覆盖文件架构（核心设计）：**

| 文件 | 类型 | 写入方式 | 用途 |
|------|------|----------|------|
| `career/outputs/research/lc-pattern-coverage-log.md` | append-only | bot 直接 append（CLAUDE.md /apply 例外清单已注册） | raw 训练记录，不可改不可删 |
| `career/outputs/research/lc-pattern-coverage.md` | regenerated | Phase 5 批量从 log 重建 → /apply | 汇总表 + 状态图标 |

---

## Phase 0 — Pattern Identification

**输入路由：**

| 输入 | 行为 |
|------|------|
| `LC[number]` 或 `LC[number]-[name]` | 题号 → 模式查找 |
| 模式名（中/英） | 模式 → 推荐题目选择 |
| `next` | 跳到 Phase 5（gap detection only） |
| `review [date]` | 跳到 Phase 5 pre-interview mode |

**Sub-step 0a：自动初始化（首次运行）**

如果 `career/outputs/research/lc-pattern-coverage.md` 不存在：
1. 从 `LeetCode高频模式框架-2026.md` 读所有模式列表
2. 直接 Write 创建初始覆盖文件（豁免 /apply：首次系统初始化，append-only 文件家族成员）
3. 同时直接 Write 创建空 `lc-pattern-coverage-log.md`（带 header，append-only）
4. 输出：`[algo-prep] 首次运行，已初始化覆盖追踪文件`

**Sub-step 0b：题号路径**

```
[algo-prep | Phase 0: Pattern Lookup]
读取 LeetCode高频模式框架-2026.md
→ 题目: LC [N] — [name]
→ 模式: [pattern name]（属于 [parent category]）
→ 模式说明: [一句话，来自框架文件]
→ 覆盖状态:
    上次练习: [date or 未练习]
    熟练度: [N/3]
    状态: [✅ 已掌握 / 🔄 需巩固 / ⚠️ 需复习 / ❌ 未覆盖]
⏸️ 确认进入 Phase 1
```

**Sub-step 0c：模式路径**

```
[algo-prep | Phase 0: Pattern → Problem Selection]
模式: [pattern name]
代表题（最多 3 道）:
  1. LC [N] — [name] | 上次: [date] | [N]/3
  2. LC [N] — [name] | 上次: [date] | [N]/3
  3. LC [N] — [name] | 上次: [date] | [N]/3

推荐: [覆盖度最低或最久未练]
⏸️ 确认题目后进入 Phase 1
```

---

## Phase 1 — Pre-Solve Concept Check

**目标**：确认用户对**模式**熟悉，但不能透露**这道题**的解法。

```
[algo-prep | Phase 1: Concept Check]
模式: [pattern name]

30 秒回答（不查资料）:
  1. 这个模式的核心思路（一句话）
  2. 识别信号（看到什么关键词/结构想到这个模式）
  3. 一个你以前做过的同模式题目

⏸️ 等用户回答
```

**Branch A — Pass**：回答准确完整 → 进入 Phase 1.5
**Branch B — Fuzzy/Wrong**：触发 inline mini-loop（不调 /teach）

### Inline Mini-Loop（轻量教学，Q4 决议）

**Mini-loop 协议**（在 /algo-prep 内 inline 实现，不打断主流程）：

```
[algo-prep | Phase 1 → Mini-loop]

【Formal definition】
[一句话精确定义]

【3 识别信号】
1. ...
2. ...
3. ...

【模板代码骨架】
（pattern template，不是这道题的解）
```python
# 区间DP 通用模板示例
def interval_dp(arr):
    n = len(arr)
    dp = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):  # 区间长度
        for i in range(n - length + 1):
            j = i + length - 1
            for k in range(i, j):  # 分割点
                dp[i][j] = max(dp[i][j], dp[i][k] + dp[k+1][j] + ...)
    return dp[0][n-1]
```

【1 验证题】
[一个具体场景题，用户答对才进入下一步]

⏸️ 等用户回答验证题
```

**Mini-loop fail 2 次** → 标记"需 full /teach session"，记入本次 log，但**不打断** /algo-prep；继续 Phase 1.5（用户已被警告）

---

## Phase 1.5 — Pattern Derivation

**所有 branch 都问**（即使 Branch A pass）：

```
[algo-prep | Phase 1.5: Pattern Derivation]

不看模式名，假设你是第一次看这道题——
你会怎么从问题结构推导出应该用这个方法？

（目的: 练习从问题 → 模式的识别路径，不是记答案）
⏸️ 等用户回答，bot 给简短反馈（< 3 句）
```

---

## Phase 2 — Independent Solve

**⛔ 硬规则（违反 = skill 失效）：**
- Bot 不给任何提示、思路、解题方向、暗示
- Bot 不能"温柔提醒"或"问引导性问题"
- Bot 自检：如果即将说"提示一下"、"考虑一下"、"想想能不能..."，**立即停**

```
[algo-prep | Phase 2: Independent Solve]
现在独立写代码。规则：
  - 不请求提示（卡住先自己再想 2 分钟）
  - 不需要跑通，伪代码也算
  - 写完粘贴代码，我再继续

⏸️ 等用户提交代码
```

### Stuck Protocol（用户说"卡住了"）

Bot 只能问**澄清问题**（不是给思路），最多 2 轮：

允许的澄清问题：
- "你已经推导到哪一步了？"
- "输入/输出的边界条件你检查了吗？"
- "暴力解法的时间复杂度是什么？"
- "你能描述一下子问题是什么吗？"

禁止的（视为给思路）：
- ❌ "试试用 X 方法"
- ❌ "考虑一下 [data structure]"
- ❌ "你想想能不能用 DP"

**2 轮澄清后仍卡** → 进入 Phase 3 No-Submit Path

---

## Phase 3 — CoVe Verification

**触发**：用户提交代码 OR 经过 Stuck Protocol 后放弃

### 3a. 有代码提交：调用 /solve CoVe 子流程

```
[algo-prep | Phase 3: CoVe Verification]
收到代码：[user's code]

CoVe 四步：
Step 1: 生成初始评估
Step 2: 提出针对用户代码的验证问题（具体断言）
Step 3: 独立回答验证问题
Step 4: 基于验证修订 → 输出最终反馈

输出格式：
  [✅/❌] 正确性: [一句话]
  [✅/❌] 边界处理: [具体边界 + 用户代码是否覆盖]
  时间复杂度: O(?) — 用户写的 vs O(?) — 最优解
  空间复杂度: O(?) — 用户写的 vs O(?) — 最优解
  关键改进点: [≤2 条，精准定位代码行]
  模式应用评分: [1/2/3]
    1 = 见过但写不出（看了答案 / mini-loop 后才写出）
    2 = 能独立写出但有边界/复杂度瑕疵
    3 = 干净独立实现，时空复杂度均最优
```

### 3b. No-Submit Path（用户放弃）

```
[algo-prep | Phase 3: No-Submit Path]
直接展示最优解 → 逐步讲解（Frayer Phase 2 格式）
本题熟练度自动标记为 1/3（"见过但不能独立写出"）
```

---

## Phase 4 — Append-Only Coverage Log

**直接 append 到 `career/outputs/research/lc-pattern-coverage-log.md`**（CLAUDE.md /apply 例外清单已注册）

**Append 格式（每题一行 markdown table row）：**

```markdown
| 2026-04-07T15:30 | 区间DP | LC516 | 2 | 边界处理遗漏空字符串 | concept-check: pass / mini-loop: skip / stuck: 0 |
```

字段：
- timestamp ISO 8601
- pattern name
- LC ID
- mastery (1/2/3)
- notes（≤ 30 字）
- meta（concept-check / mini-loop / stuck rounds）

**约束：**
- ⛔ 不允许 edit / delete 已有行
- ⛔ 不允许重写文件
- ✅ 只允许 append 单行
- ✅ Bot 直接调用 Edit tool 在文件末尾追加（豁免 /apply 因为是 append-only log family member）

---

## Phase 5 — Gap Detection + Summary Regen

### 5a. 触发条件
- Session 末（用户说"今天就到这"或 /conclude）
- 显式 `/algo-prep next`
- 显式 `/algo-prep review [date]`

### 5b. Gap 计算（从 log 文件统计）

读 `lc-pattern-coverage-log.md`，按 pattern 聚合：

| 字段 | 计算方式 |
|------|---------|
| 上次练习 | 该 pattern 最新 log 行的 timestamp |
| 熟练度 | 该 pattern 最新 log 行的 mastery（不取平均，最新即最有效） |
| 状态 | 按"分数 + 距上次天数"动态算（见状态图标规则） |

**状态图标规则（Q6：分数 immutable，状态动态算）：**

| 图标 | 条件 |
|------|------|
| ✅ 已掌握 | 熟练度 3/3 且距上次 ≤ 14 天 |
| 🔄 需巩固 | 熟练度 2/3 且距上次 ≤ 7 天 |
| ⚠️ 需复习 | 熟练度 < 3 且距上次 > 7 天，或熟练度 1/3 任意时间，或熟练度 3/3 但 > 14 天 |
| ❌ 未覆盖 | log 中无该 pattern 记录 |

### 5c. 优先级排序

1. ❌ 未覆盖（最高）
2. 熟练度 1/3 任意时间
3. 距上次 > 7 天 且熟练度 < 3
4. 熟练度 2/3 且距上次 > 3 天
5. 其余

### 5d. 输出（standalone）

```
[algo-prep | Phase 5: Gap Detection]

最高优先级（前 5）:
  1. ⚠️ 区间DP — 上次 [date] (N天前), 熟练度 [N/3]
     建议: LC [N]
  2. ❌ Game Theory DP — 未覆盖
     建议: LC 486
  ...

按 ↑ 顺序练，或回复 /algo-prep [LC题号] 立即开始
```

### 5e. Pre-Interview Mode（自动触发）

读 `state/focus.md`，搜索 "面试" + 7 天内的日期。如检测到：

```
[algo-prep | Phase 5: ⚠️ PRE-INTERVIEW ALERT]
检测到面试: [公司] [date] (距今 N 天)

未完全覆盖模式（熟练度 < 3 或 > 14 天未练）:
  - 区间DP: 0/3 → 必须在面试前覆盖
  - Game Theory DP: 0/3 → 必须在面试前覆盖
  - [...]

建议每日序列:
  Day 1 (今天): /algo-prep LC516 → /algo-prep LC486
  Day 2: /algo-prep LC5 → /algo-prep LC877
  Day 3: ...

⛔ 这个 alert 是 ByteDance 4/6 lesson 的具象化——别忽略
```

### 5f. 汇总文件 regen（走 /apply）

`lc-pattern-coverage.md` 是从 log 重建的：
1. Bot 从 log 计算所有 pattern 当前状态
2. 生成新汇总表
3. 走 /apply（diff vs 旧汇总）
4. 用户审批后写入

汇总文件 schema：

```markdown
# LC Pattern Coverage
> 由 /algo-prep Phase 5f 自动重生成（走 /apply）。
> 数据源：lc-pattern-coverage-log.md（append-only）
> 最后重建: YYYY-MM-DD

## 覆盖状态总览
| 模式 | 代表题 | 上次练习 | 熟练度 | 状态 |
|------|--------|----------|--------|------|
| ... | ... | ... | ... | ... |
```

---

## Inputs Summary

| Input | Format | Example |
|-------|--------|---------|
| Problem ID | `LC[number]` | `/algo-prep LC200` |
| Problem ID 全名 | `LC[number]-[name]` | `/algo-prep LC516-palindromic` |
| Pattern | 中/英 | `/algo-prep 区间DP` / `/algo-prep interval-dp` |
| Gap query | `next` | `/algo-prep next` |
| Pre-interview | `review [date]` | `/algo-prep review 2026-04-15` |

---

## Hard Rules（违反 = skill 失效）

1. **Phase 2 零提示** — bot 不能给任何思路 / 方向 / 暗示
2. **Phase 1 不可跳** — 即使用户说"我会"，仍走 30 秒概念检查
3. **Append-only 不可破坏** — log 文件只能 append，不能 edit / delete / rewrite
4. **首次运行必须初始化覆盖文件** — 不能假设文件存在
5. **Pre-interview alert 不可静默** — 检测到面试 + 未覆盖模式必须输出 alert，不能因为"用户没问"就跳过
6. **Pattern 必须在框架文件存在** — Phase 0 LookupMiss 时报错而不是猜模式

---

## 与现有 skills 的关系

| Skill | 关系 |
|-------|------|
| `/solve` | Phase 3 调用 CoVe 子流程。/solve 是单题工具，/algo-prep 是训练编排器，不冲突 |
| `/teach` | **不调用**。Phase 1 mini-loop 是 inline 实现的轻量版（Q4 决议保持轻量） |
| `/visualize` | 用户可在 Phase 1 后手动触发"先 /visualize 一下区间DP"——Phase 1 的 mini-loop 是文字版，/visualize 是结构化锚定 |
| `/conclude` | Phase 5 输出可被 /conclude 引用作为 session 末训练总结 |

---

## Initialization

触发后：
1. 解析输入路由（题号 / 模式 / next / review）
2. Phase 0 自动初始化检查（首次运行）
3. 进入对应 phase
4. 严格按 phase 顺序执行
5. 不可跳 Phase 1（即使用户抗议）

**首次使用提示**：用户首次跑 `/algo-prep` → 输出"这是 ByteDance 4/6 lesson 驱动的 skill，目的是消灭'未覆盖模式静默积累'失败模式"，然后正常进入 Phase 0。
