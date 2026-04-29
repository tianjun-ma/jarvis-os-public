---
description: "系统更新模式：变更意图→影响链分析→跨文件草稿→自我质疑→一致性检查→批量执行→注册。防止跨文件更新遗漏。触发词：/sys-update、'更新系统规则'、'修改协议'、'系统维护'。通常由 /boot 后路由进入，也可直接触发（自带轻量初始化）。"
---

# /sys-update — System Update Protocol

**触发词：** `/sys-update`、"更新系统规则"、"修改协议"、"我想改 CLAUDE.md"、
"系统维护"、"更新工作流"、"改这个 skill"

**不触发场景：**
- 创建新 skill → `/skill-design`
- 记录 bot 行为纠正 → `/memorize`
- 单个文件小修改且无联动 → `/apply` 直接用
- 学习/做题/简历 → 对应模式 skill

---

## Design Philosophy

系统文件之间存在隐式依赖：改一条规则，CLAUDE.md / README / boot.md /
相关 skill 可能都需要同步更新。没有协议时，这些联动靠人记忆，容易"这里改了
那里漏了"（典型案例：Session Contract 豁免条件在 CLAUDE.md 和 boot.md 各写
一版，产生矛盾）。

`/sys-update` 的核心价值：**显式化影响链，强制一致性检查，再执行。**

**搜索优先原则：** 在设计系统变更方案前，先搜索现有 workspace 文件和外部资源中是否已有解决相同问题的模式/模板。只有确认无现成方案时，才从零设计。避免重复造轮子，也减少引入与现有系统冲突的风险。

---

## 执行步骤

### Step 0 — Init（轻量初始化）

**若对话已经过 `/boot`：** 跳过，直接进 Step 1。

**若直接触发 `/sys-update`（未经 /boot）：**
1. 读取 `state/focus.md`（当前系统待办）
2. 读取 `state/jarvis/learning.md § 1`（行为约束）
3. 输出：
```
[sys-update 模式 | 直接触发]
系统待办：[focus.md 中的系统优化项，如有，否则"无"]
已加载：focus.md, state/jarvis/learning.md
---
本次要处理什么？
```

**若经 /boot 路由进入：** 直接输出：
```
[sys-update 模式已激活]
本次要处理什么？
```

---

### Step 1 — Intake（意图澄清）

接收用户描述的变更意图。

**搜索优先（在分析前执行）：**
- 变更涉及新增规则/协议 → 先搜索 workspace 内是否已有类似规则（避免重复或冲突）
- 变更涉及新模式/新流程 → 先搜索外部是否有成熟模式可参考（避免从零设计）
- 搜索结果纳入 Impact Map 分析

**歧义检测（必须执行）：**
- 若意图明确 → 输出确认一行：`[变更意图] 你要做的是：[X]`，继续
- 若意图有歧义 → 输出两种解读，让用户选，**不默认推断**：
  ```
  检测到歧义，可能是以下之一：
    A. [解读1]
    B. [解读2]
  是 A 还是 B？（或直接描述）
  ```
- **最多问一个问题**，不连续追问

---

### Step 2 — Impact Map（影响链分析，不可跳过）

根据变更类型，推导受影响文件。即使用户说"只改这一个文件"，也必须执行此步。

**推导规则：**

| 变更类型 | 必查文件 |
|---------|---------|
| CLAUDE.md 规则变更 | README.md（用户说明）、boot.md（若涉及初始化）、相关 skill（若有引用） |
| 现有 skill 修改 | WORKSPACE.md（描述是否需更新）、CLAUDE.md（若有触发规则引用） |
| WORKSPACE.md 路由变更 | README.md 文件结构表 |
| 新增协议/约束 | CLAUDE.md、README.md、boot.md（若影响初始化流程） |
| 日期/版本更新 | CLAUDE.md 头部、README.md 头部 |
| 任何系统变更 | `logs/changelog.md`（始终需要） |

**输出格式：**
```
[Impact Map]
直接变更：[文件] — [改什么]
联动变更：
  - [文件] — [为什么需要同步]
不受影响：[文件] — [原因]
```

---

### Step 3 — Draft All（生成变更草稿）

对所有受影响文件生成 before/after diff，**一次性展示完整变更集**，不逐文件单独讨论。

格式：
```
[Draft — 文件1: path/to/file.md]
－ [删除的内容]
＋ [新增的内容]

[UX Impact — 文件1]
原来：[用户视角问题，白话，1-2句]
原因：[为什么，1句，不用协议术语]
改后：[用户能观察到什么不同]
验证：触发 [具体操作] → 预期出现 [X]；若仍出现 [Y] = 未生效

[Draft — 文件2: path/to/file.md]
...
```

每个 Draft 必须附带对应的 UX Impact 块。若变更是纯基础设施（如路由更新），UX Impact 可简化为一行，但不能省略。

---

### Step 4 — Agent Self-Questioning（自我质疑）

**设计背景：** Agent 生成草稿后容易出现事实性虚构、过度设计、遗漏等问题。Consistency Check（Step 5）检查的是跨文件一致性，而本步骤检查的是单个草稿的内在质量。两者互补，不冗余。

**执行要求：** 对 Step 3 生成的每一个草稿，逐一审查以下五个维度：

| 维度 | 检查内容 |
|------|---------|
| 事实性 | 是否有虚构或未经验证的声明？引用的路径/文件名/规则是否真实存在？ |
| 一致性 | 本草稿是否与系统中其他已有规则矛盾？（注意：此处是单文件对系统整体，Step 5 是草稿之间互查） |
| 完整性 | 是否有应该包含但被遗漏的内容？变更是否完整覆盖了用户意图？ |
| 必要性 | 是否有冗余或过度设计的内容？每一行新增是否都有存在的理由？ |
| 可验证性 | 用户能否在审批时验证每一处变更的正确性？是否需要补充说明帮助用户判断？ |

**输出格式（每个草稿文件一个块）：**
```
[Self-Check | Draft Review]
文件: [filename]
  事实性: ✅/⚠️ [note if issue]
  一致性: ✅/⚠️ [note if issue]
  完整性: ✅/⚠️ [note if issue]
  必要性: ✅/⚠️ [note if issue]
  可验证性: ✅/⚠️ [note if issue]
```

**处理规则：**
- 任何维度标记 ⚠️ → Agent 必须先修订草稿，修订后重新输出该文件的 Self-Check
- 所有草稿全部通过（全 ✅）→ 进入 Step 5 Consistency Check
- **禁止跳过此步骤**，即使变更看起来简单

---

### Step 5 — Consistency Check（一致性检查）

检查跨文件是否存在矛盾：
- 同一规则在不同文件的措辞是否一致
- 路径引用是否正确
- 日期是否统一
- 触发词是否与 CLAUDE.md 中的模式系统对齐

**发现矛盾 → 标出并建议，等用户确认后修正草稿，再进 Step 6。**

```
[Consistency Check]
✅ 无矛盾（或）
⚠️ 发现矛盾：
  - [文件A] 写"X"，[文件B] 写"Y" → 建议统一为 [Z]
```

---

### Step 6 — Batch /apply（批量执行）

对每个文件依次走 `/apply` 审批门：
- 展示该文件的实际 diff
- 等用户回复「执行」
- 执行后继续下一个文件

**Stage Gate：每完成 3 个文件，暂停输出进度摘要，等确认后继续。**

---

### Step 7 — Register（注册）

所有文件变更完成后：

1. 生成两处变更草稿：
   - `CLAUDE.md` 头部"上次更新"日期 → 改为今天
   - `logs/changelog.md` 新增一行：`YYYY-MM-DD-#N | sys-update: [一句话描述变更] | 文件: [列表]`
2. 走批量 /apply（两个文件一次审批），用户「执行」后写入
3. 输出完成摘要：
   ```
   ✓ 系统更新完成
   变更文件：[列表]
   Changelog：已写入
   ```

---

## 与其他 Skills 的关系

| Skill | 关系 |
|-------|------|
| `/boot` | 正式入口，可路由到 /sys-update；直接触发时 /sys-update 自带轻量 init |
| `/apply` | 被 /sys-update 在 Step 6 调用的执行子协议 |
| `/skill-design` | 处理新建 skill，/sys-update 处理所有其他系统变更 |
| `/conclude` | 被动捕获行为纠正 → state/jarvis/learning.md § 1；/sys-update 是主动架构修改 |
| `/save` | 对话结束收工；/sys-update 是对话中的变更协议 |

---

## Protocol Constraints

- **Impact Map 不可跳过**，即使用户说"只改一个文件"
- **Self-Questioning 不可跳过**，即使变更看起来简单
- **Consistency Check 发现的矛盾必须在执行前解决**
- **Changelog 条目必须写**，哪怕变更很小
- **歧义输入必须问清**，最多一个问题，不连续追问，不默认推断
- **搜索优先**：新增规则/协议前先搜索现有模式，避免重复造轮子
- **不可逆操作**（删除文件、覆盖重要配置）→ 额外走 STAR Check
- **Draft-before-write is absolute**: At Step 3, MUST show all diffs BEFORE writing any file. No exceptions for "small", "obvious", or "routine" changes. If you find yourself about to call Write/Edit without having shown a diff and received explicit approval — STOP. Correct sequence: Draft (Step 3) → Self-Check (Step 4) → Consistency (Step 5) → /apply approval (Step 6) → write.
