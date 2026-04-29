# /term-scan — Knowledge Unit Diagnostic

> 教学 session 的前置诊断层。扫描未知 Knowledge Unit → 按依赖强度分类 → 弱依赖内联扫盲 / 强依赖走 mini 教学闭环 → 回主线。
> 不独立存在，嵌入 /teach 或 /spiral 使用。

---

## Theoretical Foundations

> 本 skill 的设计有以下认知科学 / 教育学框架支撑，edge case 处理时以这些框架为判断依据。

| 层次 | 机制 | 框架 | 来源 |
|------|------|------|------|
| 诊断层 | T/F 批量评估 | Formative Assessment | Black & Wiliam, 1998 |
| 负荷层 | 3+ 阈值 / 提前清扫未知 | Cognitive Load Theory | Sweller, 1988 |
| 前置层 | 强/弱依赖分类 | Knowledge Space Theory | Falmagne & Doignon, 1985 |
| 锚接层 | 已知 KU → delta | Meaningful Learning / Advance Organizer | Ausubel, 1968 |
| 视觉层 | /visualize 视觉锚定 | Dual Coding Theory | Paivio, 1971 |
| 解释层 | mini Frayer 4行 | Frayer Model | Dorothy Frayer, 1969 |
| 验证层 | 一句 Feynman check | Self-Explanation Effect | Chi et al., 1989 |

---

## Trigger

**自动触发：** /teach 或 /spiral 中即将进入含 3+ 未建立 KU 的解释块时

**手动触发：** `/term-scan`、"帮我扫一下"、"这些术语我不懂"、"先检查一下"

**不触发：**
- 独立词汇查询（"X 是什么意思"）→ 直接回答即可
- 同一 KU 本次 session 已扫过 → 跳过
- 本次 session 已连续触发 2 次 → 抑制自动触发（防止过载）
- 用户已过 /pace 且颗粒度设为最细 → 不重复触发

---

## Core Flow

### Step 1 — KU 提取 + 分类（内部，不输出）

从当前 topic 上下文提取 KU，**先按类型分桶，再决定扫描顺序**：

**两种 KU 类型：**

| 类型 | 定义 | 例子 | 扫描优先级 |
|------|------|------|-----------|
| **Type A — Analogy Reference** | 用来解释内容的类比参照，来自其他 domain/layer。若未知 → 整个类比断裂，解释无效 | "就像 UNIX pipe"、"类比 SQL GROUP BY"、"和 JS .filter() 一样" | **优先扫，先于 Type C** |
| **Type C — Content KU** | 正在学的内容本身：domain 的术语、符号、operator、概念 | `$match`、`$group`、`$` 符号、aggregation pipeline | 正常扫，走强/弱路由 |

**提取规则：**
- 最小粒度 = 能独立出一道判断题的理解块
- 可以是：词、概念、函数/API、符号、概念集合
- Type A 识别信号：解释中出现 "就像 X"、"类比 X"、"等价于 X"、"和 X 一样"、"X 的概念" → X 标为 Type A
- 排除：本 session 已建立的 KU

### Step 2 — 三档批量评估（输出）

**Type A 先出，Type C 后出**（若 Type A 全 Y 则 Type C 单独一轮）：

```
[Term Scan] 快速扫一下，Y = 能解释，△ = 有印象但不确定，N = 没听过：

【解释用的参照】
A1. UNIX pipe — 命令行里 | 连接多个命令
A2. JavaScript .filter() — 数组链式处理

【正在学的内容】
C1. $group _id 字段 — 指定分组键
C2. $unwind — 把数组字段炸开成多行

回复：YN / △N（A 先，C 后，各一行）
```

**三档路由：**
- Y → 已建立，跳过
- △ → 一句桥接确认即可，不走完整流程
- N → 走对应路由（见 Step 4）

### Step 3 — 依赖强度分类（内部，仅 Type C 适用）

对每个 Type C N/△，bot 判断：

| 类型 | 判断标准 |
|------|---------|
| **强依赖（Strong）** | 会独立出现：debug 时会碰到 / 面试会考 / 别的 topic 也会用 |
| **弱依赖（Weak）** | 仅在本 topic 语境下需要，学完这个就不再出现 |

**分类规则：**
- 结合用户当前域（career → 偏向 Strong；coursework 纯理解 → 偏向 Weak）
- bot 显示分类理由，用户可 override："这个要深学" / "这个跳过"

### Step 4 — 路由执行

**Type A 路由（优先处理）：**

| Type A 结果 | 动作 |
|------------|------|
| 全 Y/△ | 类比可用，进入 Type C 路由 |
| 有 N | **类比无效** → 丢弃该类比，改用用户已知的 KU 重新锚接（不进子学习块，不深挖 Type A 本身） |

> Type A 的 N 不走子学习块——那是兔子洞。一句替换类比即可：
> "换个说法：[不用 UNIX 的解释]"

**Type C 路由：**

| 结果 | 动作 |
|------|------|
| 全 Y/△ | 继续主线，△ 项一句确认 |
| N 项全 Weak | 内联 glossary（每项一句话）→ 继续 |
| N 项有 Strong，非阻塞 | **锚接桥接**（见下） |
| N 项有 Strong，阻塞当前 | **插入子学习块**（见下）→ 完成后回主线 |
| 多个 Strong N | "建议先学 [X]，完成后 /term-scan 重扫" |

---

## 锚接桥接（非阻塞 Strong KU）

> 理论依据：Ausubel Meaningful Learning — 新知识必须锚定到现有认知结构

找用户已知的 KU 作锚点：

```
"[未知 KU] 就是你知道的 [已知 KU] + [delta]"
```

例：用户不知道 WAL，已知 MongoDB journal：
→ "WAL（Write-Ahead Log）就是 journal 文件那个机制的通用名，在任何数据库里都叫这个"

找不到锚点 → 跳过锚接，直接一句定义

---

## 子学习块（阻塞 Strong KU）

> 理论依据：Scaffolding（Vygotsky）+ Dual Coding + Frayer + Self-Explanation
> 目标：最小代价建立 schema，立刻回主线

对每个阻塞 Strong KU 依次执行：

**A. 视觉锚定（可跳过）**
→ 询问："要先看一张图吗？（/visualize [KU]）"
→ 用户说跳过 或 无响应 → 直接进 B

**B. Mini Frayer（4 行固定格式，不展开）**
```
是什么：[1句定义]
在这里为何重要：[1句上下文钩子，不是通用解释]
例子：[最贴近当前 topic 的具体例子]
容易混的：[1句，最高频误解或近义词区分]
```

**C. 锚接桥接**
→ 找已知 KU 作锚点："[KU] 就是你知道的 [Y] + [delta]"
→ 找不到锚点 → 跳过

**D. Mini Feynman 验证**
→ "用一句话说说 [KU] 是干嘛的？"
→ 用户回答 → bot 确认 或 一句补正
→ 验证通过 → 回主线

---

## Session Memory

- 本 session 已扫过的 KU 记入 context，不重复出题
- 用户 override 记录（"这个要深学" → 升为 Strong；"这个跳过" → 标记豁免）
- 连续 2 次自动触发后抑制，防止打断主线节奏

---

## 与其他 Skills 的关系

| Skill | 关系 |
|-------|------|
| `/teach` | term-scan 是 /teach 的嵌入 Phase，不是替代 |
| `/spiral` | 同 /teach，相同集成方式 |
| `/visualize` | 子学习块 A 步骤中可选调用，提供视觉双通道编码 |
| `/pace` | 正交：pace 控制解释深度（前向），term-scan 补前置缺口（后向） |

---

## 约束

- 不独立存在：必须在 /teach 或 /spiral 上下文内运行
- 不输出完整学习计划（路线调整仅一句建议）
- 子学习块使用 mini Frayer，**禁止升级为完整 /teach**
- 强/弱分类必须显示理由，用户一句话可覆盖
- 自动触发阈值 = 3+ 未建立 KU
