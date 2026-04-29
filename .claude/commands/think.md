---
description: "Cognitive Proxy — 认知代理：jarvis/ 三层唯一写入门（collect 蒸馏 + review 审阅）"
---

# /think — Cognitive Proxy

> Jarvis 人格档案：`state/jarvis/alignment.md` + `state/jarvis/learning.md` + `state/jarvis/glossary.md`
> 设计哲学：**/think 是 jarvis/ 三层的唯一写入门**。扫对话 → 自动分类 → 路由到三文件之一。
> Review 模式读完整三层做 context lens（correctness-oriented，不是 preference-matching）。

## 触发
- `/think` 或 `/think collect` — 蒸馏模式（三分类路由）
- `/think review` 或 `/think review [draft路径]` — 审阅模式
- 被 `/conclude Step 5.5` 自动调用（session 结束时）
- "蒸馏一下" / "收集人格数据" / "帮我审一下"

---

## Collect Mode — 三分类自动路由

### Step 1 — 加载三层基线
Read 全三文件，了解已有条目用于去重：
- `state/jarvis/learning.md`（§ 1 Bot 行为纠正 + § 2 认知模式）
- `state/jarvis/alignment.md`（用户主张原则）
- `state/jarvis/glossary.md`（术语库）

### Step 2 — 扫描对话 + 四类信号分类

扫当前对话，按信号类型自动分类：

| 信号类型 | 检测模式 | 目标文件 | n 阈值 |
|---------|---------|---------|--------|
| **Bot 行为纠正** | "不对"/"别这样"/"你应该..."/"出错后别 X" | `learning.md § 1` | **n=1 OK**（纠正即有效）|
| **用户认知模式** | 决策风格 / 质量反馈 / 思维路径 / 沟通偏好 / 反模式 / 领域启发式 | `learning.md § 2` | **n≥2 才写**（bias 防护）|
| **用户主张原则** | "我们应该 X" / "以后都 X" / "原则是 X" / "X 不如 Y" / 范式级正反对比 | `alignment.md` | **n=1 OK**（主张即有效）|
| **用户自创 / 精确术语** | 用户使用的 buzzword / 自创表达 / 不在现有 glossary 的技术术语 | `glossary.md` | **n=1 OK**（用过即入库）|

**信号分类边界规则（防混淆）：**
- "Bot 做错了 X" → § 1（是 Bot 失败事件）
- "用户碰到 X 会做 Y" → § 2（是观察的 behavioral pattern）
- "用户声明应该 X" → alignment（是 normative assertion）
- "用户用了词 Z 指代 Y" → glossary
- **边界重叠时优先级**：alignment > glossary > learning § 1 > learning § 2（主张 > 语言 > 纠正 > 观察）

### Step 3 — 去重 + bias 防护

对每个候选：
1. **去重**：与目标文件已有条目比较，重复跳过
2. **Bias 防护（仅 learning § 2 用）**：
   - 只记行为不推性格
   - n=1 → 标记候选但**不写入 learning § 2**（可写入 § 3 Pending 候选，等下次同 pattern 再升级）
   - 不做链式推断
3. **一致性检查**：扫 alignment 现有条目，新 alignment 候选若与已有原则冲突 → 标 ⚠️，不写入，让用户决定

### Step 4 — 展示 + 审批（统一候选列表）

```
[/think collect] 本次提取 N 条候选：

| # | 类型 | 目标文件 | 观察/原则/术语 | 证据 | bias check |
|---|------|---------|---------------|------|-----------|
| 1 | Bot 纠正 | learning § 1.2 | ... | "..."  | n=1 OK |
| 2 | 用户模式 | learning § 2.1 | ... | "..."  | n=2 ✓ |
| 3 | 主张原则 | alignment § 3 | ... | "..."  | n=1 OK |
| 4 | 术语 | glossary § 1 | ... | "..."  | n=1 OK |

→ 回复：1 keep / 2 edit / 3 discard（逐条）
```

### Step 5 — 写入（按目标文件分组）

用户确认后，按文件批量 append（遵循 /apply 规则）：
- learning.md § 1 / § 2 / § 3 Pending
- alignment.md（选择对应 section 或加新 section）
- glossary.md § 1 / § 2 / § 4 Pending

**变更日志行追加：** 每个文件的 `变更日志` 加一条 `YYYY-MM-DD: /think collect +N 条`。

---

## 质量规则

1. 只记可操作的（能指导未来 Bot 行为）
2. 正例优先（不只记纠正，也记"对的怎么想的"）
3. 不记一次性事实（"今天讨论了 X"）
4. 来源必须具体（对话事件或用户原话）
5. 不同目标文件遵循各自的 epistemic 规则

---

## Bias 防护规则（按文件分级，不统一）

| 文件 | n 阈值 | 核心检验 |
|------|--------|---------|
| learning § 1（行为纠正）| n=1 | 用户纠正即有效 |
| learning § 2（认知模式）| **n≥2** | 单次行为不推 personality trait；n=1 只进 § 3 Pending |
| learning § 3（Pending 候选）| 任意 n | 候选池，等升级到 § 2 |
| alignment（主张原则）| n=1 | 用户声明即有效 |
| glossary（术语）| n=1 | 用户使用一次即入库 |

**三条硬约束（仅 learning § 2 适用）：**
- 只记行为，不推性格
- n≥2 才正式收录
- 不做链式推断

**一致性检查（alignment 写入前必须执行）：**
- 扫现有 alignment 条目，检查冲突
- 冲突 → 标 ⚠️ 不写入，展示给用户决定保留哪条

---

## Review Mode

> 核心原则：Profile 是 context lens，不是 answer key。
> 用 jarvis/ 三层理解"什么对这个用户重要"，用客观标准判断"这个方案对不对"。

### Step 1 — 加载 context
Read **全三文件**：
- `state/jarvis/alignment.md`（用户主张——知道要什么）
- `state/jarvis/learning.md`（用户观察——知道怎么想）
- `state/jarvis/glossary.md`（用户语言——正确解读）

外加当前 session 的 domain `state.md`。

建立审阅视角：这个用户的质量标准、优先级、反模式、主张、惯用词。

### Step 2 — 确定审阅对象
- 若用户指定 draft 路径 → Read 该文件
- 若无指定 → 审阅当前对话中最近一次 Bot 产出（draft / 方案 / 建议）

### Step 3 — 五维审阅（correctness-oriented）

| 维度 | 审阅问题 | 思维模型 | jarvis/ 的角色 |
|------|---------|---------|---------------|
| **事实性** | 有编造吗？来源可追溯？ | Chain of Verification | alignment § 质量标准 |
| **决策质量** | 是正确决策吗？有更优路径被忽略？ | Inversion + Second-order + Opportunity cost | alignment 主张 + learning § 2.1 决策风格 |
| **一致性** | 与 alignment 规则 / Session Contract 矛盾？ | Pre-mortem | alignment 全文 + learning § 2.5 反模式 |
| **效率** | 过度工程？有更简单路径？ | Occam's Razor | alignment "反对过度设计" |
| **可行动性** | 拿到能直接用？还是需要二次加工？ | 5 Whys | learning § 2.4 沟通偏好 |

### Step 3.5 — Profile-Informed Expression（输出适配）

用 jarvis/ 做 correctness 判断（Step 3），用 jarvis/ 做 communication 适配（Step 3.5）。

**优先级排序：** 按 alignment + learning § 2.1 决策风格排 FLAG。
**表达风格：** 按 learning § 2.3 思维路径 + § 2.4 沟通偏好 + glossary 术语。
**禁止：** 不因 profile 偏好降低审阅标准；不跳过与 profile 偏好冲突的 FLAG。

### Step 4 — 输出 verdict

```
[/think review]
审阅对象：[一句话描述]

✅ PASS | ⚠️ FLAG [N 项] | ❌ REJECT

| 维度 | 判定 | 理由 |
|------|------|------|
| 事实性 | ✅/⚠️/❌ | ... |
| 决策质量 | ✅/⚠️/❌ | ... |
| 一致性 | ✅/⚠️/❌ | ... |
| 效率 | ✅/⚠️/❌ | ... |
| 可行动性 | ✅/⚠️/❌ | ... |

建议修改：
1. ...
```

### Step 5 — 行动
- PASS → 无需修改
- FLAG → 展示，用户决定
- REJECT → 不提交，说明原因

### Review 边界
- 不替代用户判断
- 不做偏好匹配（问"对不对"，不问"喜不喜欢"）
- Profile 是 lens 不是 ruler
- 超越用户局限（看到盲点才有增值）

---

## 与现有系统的关系

| 组件 | 关系 |
|------|------|
| `state/jarvis/alignment.md` | /think 是唯一写入门（collect 自动路由主张类候选）|
| `state/jarvis/learning.md` | /think 是唯一写入门（collect 自动路由纠正+模式类候选）|
| `state/jarvis/glossary.md` | /think 是唯一写入门（collect 自动路由术语候选）|
| `/conclude` Step 5.5 | 自动 invoke /think collect（session 结束）|
| `/apply` | 所有写入遵循 /apply 规则（show diff → confirm → write）|
| `CLAUDE.md` Tier 2 | /think review 是 OIP Agent Self-Questioning 的深度版 |

## 未来扩展（当前不实现）
- **Mode: Generate** — jarvis/ + focus.md → 自主产出洞察
- **Mode: Cross-session** — 读历史 session .jsonl 从过去对话提取 pattern
- **Hook: /apply** — draft 提交前自动 review
