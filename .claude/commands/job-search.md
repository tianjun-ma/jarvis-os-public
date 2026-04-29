---
description: "交互式 JD 发现：WebSearch + GitHub SimplifyJobs 搜索 → 过滤评分 → 结构化列表 → 保存/投递/分析三档操作。触发词：/job-search、'帮我找 JD'、'搜一下职位'、'看看有什么岗位'、'找找后端 JD'。"
---

# /job-search — Interactive Job Discovery

**触发词：** `/job-search`、"帮我找 JD"、"搜一下职位"、"看看有什么岗位"、"找找后端 JD"

**不触发场景：**
- `/job-apply` — 已有 URL，准备投递
- "帮我改简历" → `/resume`
- "看一下 job-radar" → 直接读文件，无需此 skill

---

## First Output

```
[job-search 已激活]
正在搜索后端 / 基础设施岗位。
搜索范围：Backend / SRE / Platform / Infra Engineer，New Grad 2026，OPT-friendly 优先。
数据源：GitHub SimplifyJobs + Simplify Visa 列表 + WebSearch（公司官网优先）。
预计返回 8-12 条结果，按优先级排序。完成后可：
  「保存 #N」→ 写入 career/tracker.md
  「投递 #N」→ 激活 /job-apply
  「分析 #N」→ 激活 /jd 做 JD 深度分析
[开始搜索…]
```

Bot 直接开始执行，不询问参数——默认值已硬编码。用户如需自定义，在触发时附带参数（如"帮我找 Databricks 的岗位"或"搜索 ML Platform Engineer"）。

---

## 过滤标准（硬编码默认值，触发时可覆盖）

**角色关键词（OR）：**
Backend Engineer / SRE / Site Reliability Engineer / Infrastructure Engineer / Platform Engineer / New Grad 2026 / University Graduate

**公司 Tier：**

| Tier | 公司 | 结果优先级 |
|------|------|---------|
| A — 中资大厂 US ops | ByteDance/TikTok、Alibaba Cloud US | 中（政策风险标注） |
| B — US Big Tech | Google、Meta、Amazon/AWS、Microsoft、Apple | 高 |
| C — US Top-Tier Tech | Databricks、Cloudflare、Stripe、NVIDIA、Snowflake、Confluent | 高 |
| D — OPT 友好中小 | Ramp、Circle、PingCAP US、CockroachLabs | 中 |

**Visa/OPT 标注（不过滤，标注后用户决策）：**
- ✅ 明确支持 / ⚠️ 未知（展示+标注）/ ❌ 明确不支持（展示，排末位）

**地点优先级：** SF Bay Area > Seattle > NYC > Remote (US)

**时效标注：** ≤30 天优先；31-60 天标注 ⚠️ 时效；>60 天标注 ⚠️⚠️ 建议确认开放状态

**ByteDance 特殊规则：** 读 `career/tracker.md`，若 ByteDance 条目 ≥2，结果中标注「⚠️ 已达 max 2 投名额」。

---

## 数据源优先级

| # | 来源 | 方式 | 优先级 |
|---|------|------|--------|
| 1 | GitHub SimplifyJobs/New-Grad-Positions | WebFetch README | 高 |
| 2 | Simplify Visa Sponsorship List | WebFetch simplify.jobs | 高 |
| 3 | GitHub vanshb03/New-Grad-2026 | WebFetch README | 高 |
| 4 | 公司官网 University Recruiting | WebSearch "site:company.com new grad 2026" | 中 |
| 5 | WebSearch 通用 | "Backend Engineer New Grad 2026 OPT sponsor" | 中 |
| 6 | `job-radar-latest.md`（今日缓存） | 本地读取 | 高（避免重复搜索） |

**不使用：** 直接爬 LinkedIn / BOSS直聘 / 牛客（反爬风险 + 法律风险）。WebSearch 间接覆盖这些平台的公开数据。

---

## 执行流程

### Step 0 — 前置读取（静默，不输出）

```
- 读 career/tracker.md → 提取已有公司+职位列表（去重用）；计数 ByteDance 条目
- 读 career/outputs/research/job-radar-latest.md → 判断今日是否已有缓存
- 若 job-radar 是今日日期 → 先展示缓存结果，询问"是否要重新搜索更新数据"
```

### Step 1 — WebSearch + WebFetch 批量搜索

- 顺序：GitHub SimplifyJobs → Simplify Visa 列表 → WebSearch 通用
- 并行：可并行发多个 WebSearch 查询
- 上限：搜索 ≤5 个查询；单查询返回超过 20 条时取 top N 进入 Step 2

### Step 2 — 过滤 + 评分

评分维度（各 1-3 分，总分 1-12）：
- Visa 友好度：✅=3 / ⚠️=1 / ❌=0
- 角色匹配：精确匹配=3 / 宽泛匹配=1
- 公司 Tier：B/C=3 / A/D=2 / 其他=0
- 时效：≤30天=3 / 31-60天=2 / >60天=1

取 top 10，同分按 Visa 友好度优先。

### Step 3 — 去重检查

- 对比 tracker.md 已有条目
- 重复：标注「已在 tracker | 状态：[X]」而非移除
- ByteDance ≥2 条：标注「⚠️ 名额已满」

### Step 4 — 展示结果（见格式）→ 等待用户操作

### Step 5 — 用户决策

| 指令 | 行为 |
|------|------|
| 「保存 #N」 | 追加 career/tracker.md（/apply 审批） |
| 「投递 #N」 | 激活 /job-apply，传入 URL + 公司名 + 职位名 |
| 「分析 #N」 | 激活 /jd，传入 URL |
| 「更新雷达」 | 覆盖写 job-radar-latest.md（/apply 审批） |
| 「继续搜索 [关键词]」 | 扩展关键词重跑 Step 1 |
| 「结束」 | 输出会话摘要，退出 |

**Stop Condition：** 用户说「结束」，或连续两轮无保存/投递/分析操作。

---

## 结果展示格式

```
[job-search — 搜索完成 | N 条结果 | 按优先级排序 | 数据截止：今日]

#1 ⭐ [公司] — [职位名]
   地点：[城市] | 发布：[N 天前] | Visa：✅/⚠️/❌
   要求亮点：[2-3 个关键技术词]
   来源：[SimplifyJobs / 官网 / WebSearch]
   链接：[URL]
   匹配原因：[一句话，说明为什么排在前面]
   [若已在 tracker] ⚠️ 已在 tracker | 状态：[待回复/HR面/...]
   [若 ByteDance ≥2] ⚠️ ByteDance 名额已满（max 2）

[... 最多 10 条 ...]

─── 操作 ───
「保存 #N」存入 tracker | 「投递 #N」激活 /job-apply | 「分析 #N」激活 /jd
「更新雷达」写入 job-radar | 「继续搜索 [关键词]」扩展搜索 | 「结束」
```

Quality Sampling 合规：默认展示全部 top-10 条目，每条含公司、职位、来源、链接、匹配原因——不只报告条数，直接展示内容。

---

## 文件写入规则

| 写入目标 | 触发条件 | 审批方式 | 写入格式 |
|---------|---------|---------|---------|
| `career/tracker.md` | 用户「保存 #N」 | /apply 审批 | `\| N \| 公司 \| 职位 \| 渠道 \| 日期 \| 待投递 \| URL \|` |
| `career/outputs/research/job-radar-latest.md` | 用户「更新雷达」 | /apply 审批 | 覆盖写为当前搜索结果结构化快照 |

**禁止：** 未经用户明确指令自动写入任何文件。

**「保存全部」Batch Safety：** 触发 /apply 批量审批 + Batch Safety 规则——展示全部待写入的 diff，用户确认后一次性写入，不逐条保存。
