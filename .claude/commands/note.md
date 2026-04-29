---
description: "对话中临时待办捕捉队列：原话+来源追加到 note-queue，不分析不打断主线。触发词：/note、/inbox、记一下、先放着、后面做。管理操作（review/take/list）→ /queue。"
---

# /note — Personal Todo Queue

> 对话中的待办便利贴。捕捉原话 + 来源上下文，不分析不打断主线，后续显式处理才清除。
> 全局唯一数据文件：`state/note-queue.md`

---

## 触发词

`/note`、`/inbox`、"记一下"、"先放着"、"后面做"
（当上下文是对话中临时冒出的待办时）

**不触发：**
- 需立即执行的任务 → 直接执行
- 超出 Session Contract 的新任务 → Session Contract 处理
- 系统规则变更 → 在专门的系统对话中进行

**分工边界：**
- "这个先放着" = 待办 → `/note`
- "帮我加个功能，今天先不做" = 新任务超出范围 → Session Contract

---

## 操作

### `/note`（默认：add）— 捕捉待办

**执行：**
1. 保留用户原话，逐字，不改写
2. 生成"来源"一行（见下方协议）
3. 直接追加到 `state/note-queue.md`（豁免 /apply，见下）
4. 输出 `📥 #N 已记入 note-queue`，立即回主线，不展开

**条目格式：**
```
### #N [YYYY-MM-DD]
原话：[用户原话，逐字]
来源：[见来源写入协议]
状态：⏳ 待处理
```

**来源写入协议（Bot 自检 checklist）：**

来源必须同时包含以下三点，缺一不可：
1. **当时在做什么** — 当前任务/对话主题
2. **为什么这条待办出现了** — 触发原因，不是主题本身
3. **涉及哪些具体对象** — skill 名、文件名、概念名，点名

示例对比：
```
❌ sys-update 讨论
❌ sys-update 职责分离讨论，规划 /scan skill
✅ sys-update skill 职责分离审查中，发现系统缺少定期主动扫描协议漏洞
   的机制；区别于 /diagnose 的被动响应，需要新建 /scan skill
```

---

### `/note done #N` — 标记完成

将指定条目状态改为 `✅ [YYYY-MM-DD 处理]`。
不删除条目（保留历史）。豁免 /apply（见下）。

---

## /apply 豁免原则

以下操作豁免 /apply，直接执行：
1. Append-only（只追加，不覆盖已有内容）
2. 原子性状态翻转（⏳ → ✅），影响范围固定
3. 原有内容不被覆盖或删除

`/note add`、`/note done`、`/note take` 均满足以上三点。

---

## 与其他 Skills 的分工

| | `/note` | Session Contract | `focus.md` |
|---|---|---|---|
| 用途 | 对话中临时冒出的待办 | 超出本次范围的新任务 | 跨会话持久待办 |
| 触发 | "记一下" | 用户提出新任务 | /save 收工时转移 |
| 写入 | state/note-queue.md | 不写文件 | state/focus.md |

**与 /save 集成：** 收工时 Step 0 检查 note-queue ⏳ 条目，提示是否转入 focus.md。

---

## 状态机

```
⏳ 待处理 →（/note done）→ ✅ 已处理
```

> 管理操作已迁移至 `/queue`（review / take / list / prioritize / export）

---

## 硬约束

- 捕捉时不展开分析，不建议，不提问——只记录，立即回主线
- 来源是事实陈述，不是 Bot 对用户意图的解读；后续解读走 `/sem-cal`
- Bot 不自动触发对 note 条目的处理
- 条目只能被用户显式 `/note done #N` 清除，Bot 不自动清除

---

## Bot-Initiated Passive Capture (📌 Mode)

> Unlike user-triggered /note, this mode is Bot-initiated.
> Bot detects capturable moments and writes to disk immediately
> to survive context decay. No user prompt needed.

### Trigger Signals

| Signal | Detection Pattern | Category |
|--------|------------------|----------|
| **Vocabulary gap** | User says "I don't know the word" / uses wrong term / struggles to articulate | `vocabulary` |
| **Decision made** | Explicit choice: "let's go with B" / "I prefer X" / "确定" on a design choice | `decision` |
| **Unfulfilled idea** | Future intent not flagged as /note: "maybe someday..." / "we should eventually..." | `idea` |
| **Knowledge gap** | User reveals misconception or missing prerequisite | `gap` |

### Execution

1. Detect signal during conversation
2. Immediately append to `state/note-queue.md` (disk write, not memory)
3. Output ONE line: `📌 [category]: [term/summary] — [short definition or context]`
4. Continue conversation without pause

### Entry Format in note-queue.md

```
### #N [YYYY-MM-DD] 📌
type: vocabulary | decision | idea | gap
content: [one line description]
context: [what was being discussed when this surfaced]
status: ⏳ pending
```

### Threshold Rules (Prevent Over-Capture)

- **Novelty**: Only capture if NOT already in glossary / note-queue / MEMORY
- **Actionability**: Must be learnable, decidable, or buildable — skip passing remarks
- **Certainty**: If unsure whether it's worth capturing → don't (false negative > noise)
- **Frequency**: Max 3 passive captures per 10 conversational turns — if exceeding, batch into one

### /apply Exemption

Passive capture satisfies the same three conditions as /note add:
append-only, no overwrite, no deletion. Exempted from /apply.

### Relationship to /save

At `/save` time, Step 0 already checks note-queue ⏳ items.
📌 items are included in that sweep — user decides: keep / route to glossary / discard.
