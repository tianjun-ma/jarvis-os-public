---
description: "求职投递自动化：Chrome MCP 填表 → 字段分类（标准/非标准）→ STAR Check → 提交 → tracker.md 追加。触发词：/job-apply、'帮我投这个职位'、'填一下申请表'、'用 Chrome 投递'、'投这个 JD'。"
---

# /job-apply — Automated Job Application Workflow

**触发词：** `/job-apply`、"帮我投这个职位"、"填一下申请表"、"用 Chrome 投递"、"投这个 JD"

**不触发场景：**
- `/apply` — 文件修改审批门，完全不同的域
- "帮我改简历" → `/resume`
- "记录投递" → 直接追加 tracker.md，无需此 skill

---

## First Output

```
[job-apply 已激活]
简历目录：career/resume/ → [列出文件名]
从 Step 0 开始。
```

---

## Stop Conditions（硬暂停 — bot 不得自行跨越）

1. **Step 0：** 输出前提报告后 → 等「继续」
2. **Step 1：** 输出字段扫描摘要后 → 等「继续」
3. **Step 2：** 输出填表报告后 → 等用户在 Chrome 检查并确认
4. **Step 3：** 所有非标准字段处理完后 → 等「提交」
5. **Step 4a：** STAR Check 输出后 → 等「执行」

Bot 只在步骤内部自主推进，不得跨越任何停止条件。

---

## Execution Flow

### Step 0 — Prerequisites Check

操作浏览器前先确认：

```
□ 1. 已提供职位 URL？         → 若未提供，询问完整 URL
□ 2. 简历来源已识别？          → 列出 career/resume/ 文件；询问使用哪份
                                 （默认：最近修改的 PDF）
□ 3. 目标公司/职位是否明确？    → 从 URL 提取或询问
```

输出前提报告 → ⏸️ 等「继续」

**[合规自检 | 协议: job-apply | Step 0 — Prerequisites]**

---

### Step 1 — JD Parse + Field Scan

```
navigate → URL
get_page_text → 提取：公司名、职位名、ATS 平台、所有表单字段
```

将每个检测到的字段分入两类：

**标准字段（bot 填写）：**
- 姓名（first/last）、邮箱、电话、LinkedIn URL、GitHub URL、portfolio URL
- 简历文件上传、地点/国家/城市/州、工作授权状态

**非标准字段（bot 标记，不填写）：**
- 求职信、个人陈述、"为什么选择我们"类 essay
- D&I 问卷、薪资期望
- 任何无法直接从简历数据得出值的字段

若平台识别为"未知/自定义"，输出警告：填写准确率可能偏低，非标准字段范围可能更大。

输出字段扫描摘要 → ⏸️ 等「继续」

**[合规自检 | 协议: job-apply | Step 1 — Field Scan]**

---

### Step 2 — Browser Fill

通过 `form_input` 逐字段填写标准字段。每字段逻辑：
- 找到 → 用简历值填写，记录 ✓
- 未找到 → 记录 SKIP（不中止）
- 模糊（多个选择器匹配）→ 记录 FLAG（不填写，不猜测）

**简历数据来源优先级：**
1. `career/resume/` 中已编译的 PDF
2. `.tex` 文件解析联系字段
3. 用户明确提供的值
永远不编造或猜测值。

**文件上传：** 使用 `file_upload` 上传编译好的 PDF。若只有 `.tex` 可用 → 暂停，询问用户提供 PDF 路径。

输出填表报告（每个字段及其填写值）→ ⏸️ 等用户在 Chrome 检查

**[合规自检 | 协议: job-apply | Step 2 — Browser Fill]**

---

### Step 2 延伸 — Workday 多页处理

Workday 使用分页表单，"Next" 按钮翻页。循环：
```
填写当前页字段 → 点击「Next」→ 扫描下一页 → 重复
```
每页填写结果追加到同一份填表报告。Bot 不自行点击最终提交按钮——无论经过多少页，都在 Step 3 停止等待审查。

---

### Step 3 — Non-Standard Fields + Review

对每个标记的非标准字段，按顺序提示：

```
⚑ [字段名]（[字符限制 / 类型]）
   请输入内容，或回复「跳过」留空。
```

Bot 通过 `form_input` 原文转录用户输入。Bot 绝不为非标准字段起草或建议内容。

所有字段处理完毕后，输出提交前检查清单：

```
建议提交前：
1. 在 Chrome 中滚动检查整个表单
2. 确认文件上传已显示文件名
3. 确认无遗漏必填项（通常标红或带 *）
准备提交？回复「提交」触发 STAR Check。
```

⏸️ 等「提交」

**[合规自检 | 协议: job-apply | Step 3 — Non-Standard + Review]**

---

### Step 4 — Submit + Record

**4a. STAR Check（强制，无例外）：**

```
[STAR Check | 不可逆操作 — 提交申请]
Stop  — 操作：点击提交按钮，正式发送申请至 [公司] — [职位]
Think — 目标正确？[公司] [职位] 与本次意图一致
        影响范围：申请将被记录在对方系统，无法撤回
Act   — 等待你回复「执行」才点击提交
```

⏸️ 等「执行」（若回复「取消」→ 不提交，不更新 tracker，skill 终止）

**4b. 提交：** `find` 提交按钮（非「Next」）→ 点击 → `get_page_text` → 确认成功/确认号

**4c. STAR Review：** 输出确认文本，或说明未检测到确认页并建议截图存档

**4d. 追加 career/tracker.md：**

```
| [N+1] | [公司] | [职位] | [渠道/平台] | [YYYY-MM-DD] | 待回复 | [确认号 / 简历文件名] |
```

tracker 追加已由 4a 的「执行」确认覆盖，无需单独审批。

**[合规自检 | 协议: job-apply | Step 4 — Submit + Record]**

---

## End State

```
[job-apply — Step 4: 完成]
✓ 申请已提交：[公司] — [职位]
✓ 确认信息：[确认文本 或 "未检测到确认页，建议截图存档"]
✓ tracker.md 已追加第 [N+1] 条记录
本次会话结束。建议通过 /conclude 记录到日志。
```

---

## Hard Protocol Constraints

1. STAR Check 在每次提交前强制执行。没有「执行」就没有提交。
2. 非标准字段：bot 不生成内容。标记 → 等待 → 仅原文转录。
3. 简历来源始终是 `career/resume/` 或 `.tex` 联系字段。不确定时标记，绝不猜测。
4. tracker.md 追加是本 skill 唯一的文件写入。仅在成功提交后执行。
5. 每次 session 只处理一个申请。多个职位 = 多个 session。
6. 用户在 STAR Check 回复「取消」→ 不提交，不更新 tracker。

---

## Failure Handling

| 情况 | 行为 |
|------|------|
| 字段未找到 | 记录 SKIP，继续 |
| 文件上传失败 | 中止 Step 2，显示错误，等用户提供 PDF 路径 |
| 页面导航错误 | 中止 Step 0，询问用户手动打开 URL 并确认 |
| 找不到提交按钮 | 中止 Step 3，询问用户按钮文字/位置 |
| 无确认页 | 在 Step 4 输出中标注，建议截图 |
| 遇到 CAPTCHA | 立即中止，提示拦截器，等用户手动解决后确认继续 |
| 遇到登录墙 | 中止 Step 0，请用户登录并提供登录后 URL |
