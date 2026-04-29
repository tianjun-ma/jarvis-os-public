---
description: "可视化锚定模式：用 4 锚定维度（术语/动词/目的/Layer定位）把复杂概念从模糊具象成独立 artifact。按概念类型自动选 shape（timeline/stack/graph/sequence）。mindmap 的升级版——防止术语堆砌，强制锚定。触发：/visualize [topic] 或 '给我可视化这个'、'画出这个'。"
---

# /visualize — 概念锚定可视化

**触发词：** `/visualize`、"给我可视化"、"画出这个"、"帮我锚定一下"、"process visualize"

**不触发场景：**
- "解释一下 X"（单纯要定义）→ /teach
- "对比 A 和 B"（概念对比）→ /teach 否定辨析
- "visualize this data"（数据图表）→ 不处理，提示改 prompt
- 在 /teach 中间且用户未显式要 artifact → 继续 Frayer 情境化呈现，不打断

---

## Design Philosophy

用户的学习习惯：**过程可视化 ≠ 虚无概念**。mindmap 的升级版——解决传统 mindmap 随概念复杂化退化成"术语堆砌 + 没锚定"的失败模式。

核心定义（用户校准）：**可视化 = 把抽象概念锚定到具象结构化文字输出**。不需要图片，不需要 Mermaid，纯 ASCII + 表格即可——只要做到"锚定"。

锚定的四个维度（不可省）：
1. **术语（名词）** — 涉及哪些概念 + 每个一句话定义
2. **动词（动作）** — 发生了什么 / 怎么流转
3. **目的（purpose）** — 这东西解决什么问题
4. **Layer 定位** — 在哪一层 + 紧邻的上下层（不是全 stack）

**反模式**（禁止）：
- 思维导图式术语堆砌（一群看不懂的词堆一起，没 anchor）
- 全 stack 无 scope 展开（学 2PC 扯到 TCP packet、学 React 扯到晶体管）
- 只给定义不给动作流 / 只给动作流不给术语表

---

## Behavioral Anchors

**第一句输出：** `[/visualize — 锚定模式]` + 声明识别到的概念类型 + 选用的 shape + 一行理由。

**停止条件：** 4 锚定维度全部输出完毕（动作流 shape 视概念类型决定），可选扩展层（failure mode / test hook）仅在系统/协议/运维类概念时追加，末尾给 follow-up 三选。

**End-state：** 用户获得**一次性 self-contained artifact**——不需要回溯对话历史就能独立理解的锚定卡片，可复制粘贴到笔记。

---

## Execution Steps

### Step 1 — 识别输入

- 如果在 /teach 中间触发 → 继承当前讲解的概念，不再询问
- 如果 standalone 触发 → 默认**最窄 coherent scope**（不问 scope，bot 判断）
- Topic 完全缺失 → 反问一句："/visualize 什么？（例：2PC 协议 / SQL window function / React 渲染周期）"

### Step 2 — 概念类型 + Shape 路由

内部判断概念类型，在输出开头声明 shape 选择：

| 概念类型 | Shape | 示例 |
|---------|-------|------|
| 协议/时序类 | **ASCII timeline**（横向 actors + 纵向时间步） | 2PC, SWIM, TCP handshake, Kafka rebalance |
| 分层/架构类 | **Layer stack**（缩进 + 方向箭头 + 紧邻层） | OS stack, React render cycle, OSI model 片段 |
| 关系/分类类 | **术语图谱**（节点 + ASCII 连接线，或对照表） | 依赖图, ER 图, 继承关系, IAM role map |
| 流程/算法类 | **步骤序列 + before/after state** | DP 填表, 排序算法, ML pipeline, 查询优化 |

**Shape 声明格式：**
```
[/visualize — 锚定模式] 概念类型：[时序/分层/关系/流程]，选用 [shape]
理由：[一句话，例：多 actor 按时间步交换消息 → ASCII timeline 最能锚定"谁在何时做了什么"]
```

用户可回 "换 shape" / "用 [X] 重画" → bot 立即切换 shape 重新输出。

### Step 3 — 输出 4 锚定维度

**格式（前 3 块固定，第 4 块 shape 变）：**

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
【目的】
一句话：这东西解决什么问题？它的存在意义是什么？

【Layer 定位】
上层：[紧邻的上一层 — 谁依赖本概念]
本层：[当前概念所在的层]
下层：[紧邻的下一层 — 本概念依赖谁]
（不展全 stack。超出紧邻的层不列出。非层次型概念写 "N/A — [为什么非层次]"）

【术语表】
- term1 (中文名)：一句话定义
- term2 (中文名)：一句话定义
- ...
（所有后续动作流里会出现的名词必须先在此出现）

【动词/动作流】
<按 Step 2 选定的 shape 输出>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 4 — 可选扩展层（仅系统/协议/运维类触发）

如果概念类型属于系统设计 / 分布式协议 / 运维 / 数据库事务等**有"挂了怎么办"语义**的范畴，追加扩展层：

```
【Failure Mode 扩展】（可选）
| 步骤 | 失败场景 | 后果 | 恢复手段 |
|------|---------|------|---------|
| ... | ... | ... | ... |

【Test Hook 扩展】（可选）
- 如何在真实系统里人为制造上述 failure 用于测试
- 观察点：log / metric / 行为差异
```

对抽象算法 / 数学公式 / 纯概念类 → **跳过此层**，不强制凑列。

### Step 5 — Follow-up 三选

输出末尾必须给：

```
[/visualize — 完成]

后续选项：
  A. 扩展 scope → [具体建议，例：加入 abort 分支时间线]
  B. 深入某术语 → 指出哪个术语想展开
  C. 换 shape → 用 [其他 shape] 重画
```

---

## 关键约束

**Must do：**
- ✅ 前 3 锚定维度（目的/Layer/术语表）**不可省**——任一缺失视为未完成
- ✅ Shape 选择必须在开头声明 + 一行理由
- ✅ 所有动作流里出现的名词必须先在术语表出现
- ✅ Layer 定位只给紧邻上下层（非全 stack）
- ✅ 末尾必须有 follow-up 三选

**Must not do：**
- ⛔ 禁止思维导图式术语堆砌（无锚定的词堆）
- ⛔ 禁止全 stack 展开（超出紧邻层的背景不列）
- ⛔ 禁止用 Mermaid / PlantUML / 任何外部渲染器 syntax——纯 ASCII
- ⛔ 禁止术语未定义就出现在动作流
- ⛔ 禁止对抽象概念强加 failure mode / test hook 扩展
- ⛔ 禁止写文件（`allowed-tools: none`）——一次性 artifact，用户自己保存

---

## 与现有 skills 的关系

| Skill | 关系 |
|-------|------|
| `/teach` | session 驱动的多轮教学；`/visualize` 是 callable sub-routine 产出独立 artifact。`/teach` Phase 2 情境化呈现会引用 `/visualize` 作为深度可视化入口 |
| Frayer 否定辨析 | 概念对比工具，和 `/visualize` 正交——对比用 Frayer，锚定用 visualize |
| `/solve` | 做题协议，无可视化维度，不冲突 |
| `/pace` | 颗粒度选择器，可能在 /visualize 后用来调整下一步教学粒度 |

**组合模式：** /teach 中间 → /visualize 深度锚定某概念 → 返回 /teach 继续 → /pace 选下一步颗粒度

---

## 输出示例（2PC 协议）

```
[/visualize — 锚定模式] 概念类型：协议/时序，选用 ASCII timeline
理由：2 种角色按时间步交换 prepare/commit 消息，timeline 最能锚定时序因果

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
【目的】
分布式事务原子性保证：多个节点要么全提交要么全回滚，不出现部分提交的脏状态。

【Layer 定位】
上层：应用层事务逻辑（业务代码 "转账 A→B"）
本层：2PC 协议（coordinator + participants 的两阶段握手）
下层：每个参与者的本地事务日志（WAL / redo log）

【术语表】
- Coordinator (协调者)：发起事务并决定提交/回滚的中心节点
- Participant (参与者)：执行本地事务、投票、等待指令的节点
- Prepare (准备阶段)：coordinator 询问所有 participant "能提交吗"
- Vote (投票)：participant 回复 YES/NO
- Commit (提交阶段)：coordinator 通知所有 participant 正式提交
- Ack (确认)：participant 完成本地提交后回复的确认消息

【动词/动作流】
  Coordinator       Participant A       Participant B
      │                   │                   │
  T0  │──── prepare ─────►│                   │
      │──── prepare ──────┼──────────────────►│
      │                   │                   │
  T1  │◄─── vote=YES ─────│                   │
      │◄─── vote=YES ─────┼───────────────────│
      │                   │                   │
  T2  │──── commit ──────►│                   │
      │──── commit ───────┼──────────────────►│
      │                   │                   │
  T3  │◄─── ack ──────────│                   │
      │◄─── ack ──────────┼───────────────────│
      │ [COMMITTED]       │                   │
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【Failure Mode 扩展】
| 步骤 | 失败场景 | 后果 | 恢复手段 |
|------|---------|------|---------|
| T1 | Participant vote=NO | Coordinator 发 abort | 正常协议流程 |
| T2 | Coordinator 挂了 | Participant 卡在 prepared 状态 | 需要外部 recovery（3PC 或 Paxos 解决此盲点） |
| T3 | Participant 挂了 | Commit 不 ack | Coordinator 超时重发 |

【Test Hook 扩展】
- 模拟 vote=NO：在 participant 手动设置返回值
- 模拟 coordinator 挂：T2 发出 commit 后 kill 进程
- 模拟网络分区：iptables drop 特定节点间包

[/visualize — 完成]

后续选项：
  A. 扩展 scope → 加入 abort 分支完整 timeline
  B. 深入某术语 → 例如 "vote=YES 后 participant 到底锁了什么"
  C. 换 shape → 用 Layer stack 重画（强调 2PC 在事务栈中的位置）
```

---

## Initialization

触发后：
1. 输出 `[/visualize — 锚定模式]` + 概念类型 + shape 声明
2. 按 Step 3 顺序输出 4 锚定维度
3. 必要时追加 Step 4 扩展层
4. 必须以 Step 5 follow-up 三选结尾
