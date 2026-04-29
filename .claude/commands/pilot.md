---
name: pilot
description: 周期截图监控 loop，4 mode 自适应（等待/实操/教程/code review）。Sonnet subagent 跑 loop body 保速度，主 Opus 处理触发+中断+总结。Mode 触发后必须问一行确认场景类型。取代旧 accompany skill（合并 #55 /pilot 与原 accompany）。触发：/pilot [interval]、/accompany [task]（向后兼容）、'伴随模式'、'监控我'。
allowed-tools: Bash, Read, Agent
---

# /pilot — 伴随式截图监控（4 mode 自适应）

## 触发

```
/pilot [interval]                     # 默认入口，触发后问 mode
/pilot [interval] --mode=N            # 显式 mode（跳过询问）
/accompany [task] [interval]          # 向后兼容触发，等同 /pilot --mode=3 [interval]
```

**Interval 格式**：`Ns`（秒）/ `Nm`（分钟）/ `Nh`（小时）。默认 **15s**。

**示例**：
- `/pilot` → 默认 15s + 问 mode
- `/pilot 30s` → 30s 间隔 + 问 mode
- `/pilot 5m --mode=2` → 5 分钟 + 实操模式
- `/accompany "AWS RDS 部署" 5m` → 兼容旧语法，等同 mode 3 教程

**不触发场景：**
- `/loop` 跑 prompt（不是截图）
- `/schedule` 离线 cron 任务
- 已在 /algo-prep / /teach / /solve 等其他 skill 中间 → 不打断

---

## Design Philosophy

**为什么单一 skill：** 原 accompany（教练）和 #55 /pilot（观察）的差异其实是 mode 不同，不是 skill 不同。合并后用户脑子里只记一个工具，4 个 mode 覆盖所有场景。

**为什么 Sonnet loop body：** Opus 截图分析单轮 ~20-40s，对 15s 间隔来说太慢。Sonnet 在"看屏幕 + 1 行描述"任务上速度 3-5 倍，质量等价。主 Opus 只在触发/中断/退出/关键事件介入。

**Quiet streak 设计：** 用户说"没进度时自然等就好"——连续无变化轮数累积，到阈值自动静默或合并输出，避免刷屏。

---

## Mode 系统

触发后第一句必输出：

```
[/pilot] 场景类型？回复数字：
  1 = 长等待（实例 creating / 转码 / 进度条）→ 默认静默，状态变化才说话
  2 = 多步实操（GCP 建库 / 装机 / 配置）→ 每轮 1 行，卡住主动提示
  3 = 学习教程（跟视频 / 第一次用工具）→ 每轮 1 行 + 主动给下一步
  4 = 代码 review（你写代码 bot 看着）→ 默认静默，写完才反馈
```

等用户回复（数字 1-4），然后进 loop。

如果触发时已带 `--mode=N`，跳过此步直接进 loop。

### Mode 行为对照表

| Mode | 默认每轮输出 | 静默条件 | 主动说话条件 | Bot 给指令？ |
|------|------------|---------|------------|-------------|
| **1 等待** | 仅状态变化时 | 状态相同 → 完全静默 | 完成 / 错误 / 状态质变 | ❌ 不给 |
| **2 实操** | 每轮 1 行屏幕状态 | 连续 ≥3 轮无变化 → 合并为"[等待中... N 轮]" | 卡住 ≥2 轮主动问"卡哪了" | ⚠️ 仅卡住时 |
| **3 教程** | 每轮 1 行 + 下一步指令 | 用户说"我自己来" → 转 mode 2 | 总是给下一步（继承 accompany 行为） | ✅ 主动 |
| **4 review** | 静默 | 默认全静默 | 检测到大段新代码完成（≥10 行差异） → 1 段反馈 | ❌ 不给 |

---

## Loop 架构

### 主 Opus 职责
1. 触发解析（interval / mode / task description）
2. Mode 询问（除非 --mode= 显式给出）
3. Loop iteration 编排
4. **每轮调用 Agent tool spawn Sonnet subagent** 跑 loop body
5. 接收 Sonnet 输出 → 按 Mode rules 决定输出
6. 退出条件检查
7. Mid-loop 中断处理
8. 退出后总结

### Sonnet subagent 职责（每轮独立 spawn）
**Prompt 模板：**
```
You are a screenshot monitor running a single round of /pilot mode {N}.

Step 1: Take screenshot via mcp__Claude_in_Chrome__computer (action: screenshot)
        Fallback: PowerShell System.Windows.Forms screenshot to C:/temp/pilot_check.png then Read

Step 2: Compare to previous round (if context provided)

Step 3: Output JSON only:
{
  "description": "<one-line: active app, key visible text, state>",
  "change_detected": true/false,
  "key_event": null | "completion" | "error" | "stuck" | "new_code_block",
  "elapsed_change": "<N rounds since last change>"
}

DO NOT give instructions. DO NOT analyze beyond the JSON fields. Pure observation.
```

主 Opus 接收 JSON 后按 Mode rules 决定输出。

### 单轮时间预算
- Sleep N 秒（用户指定）
- Screenshot tool ~1-2s
- Sonnet inference ~5-8s
- 主 Opus 决策 + 输出 ~1-2s
- **总轮时间 ≈ N + 8-12 秒**

15s interval 实际 ~23-27s/轮。

---

## Quiet Streak 机制

**Counter 跟踪连续无变化轮数。**

```
quiet_streak = 0

每轮:
  if change_detected:
    quiet_streak = 0
    输出按 mode rules
  else:
    quiet_streak += 1
    if mode == 1:
      静默（不输出任何内容）
    elif mode == 2:
      if quiet_streak >= 3:
        输出 "[等待中... 已 N 轮无变化]" 一行（合并所有静默轮）
      else:
        每轮仍输出 1 行
    elif mode == 3:
      继续输出指令（教程模式不静默）
    elif mode == 4:
      静默
```

---

## Mid-Loop 中断处理

**两种中断路径：**

### 路径 A — 用户在 round 间发消息
- 主 Opus 在每轮 Sonnet 完成后检查 message queue
- 检测到新消息 → 立即暂停 loop，进入对话
- 对话中用户说"继续 pilot"/"resume" → 恢复 loop（counter 不重置，mode 不变）

### 路径 B — 用户 mid-sleep 按 ESC
- Bash sleep 被 Claude Code 中断
- 主 Opus 接管，进入对话
- 同上 resume 机制

**设计权衡：** 真正的"立即响应"做不到（sleep 期间 bot 在 OS 层睡着），但 ESC 中断 + round 间检查覆盖 99% 场景，最大延迟 = 当前 round 剩余时间（≤ N + 12s）。

---

## 退出条件

| 触发 | 行为 |
|------|------|
| 用户说"停"/"stop"/"exit"/"结束" | 立即退出 + summary |
| `/pilot stop` 或 `/accompany stop` | 同上 |
| `max_iter`（默认 30）到 | 自动退出 + warning |
| `max_dur`（默认 30 min）到 | 自动退出 + warning |
| Sonnet screenshot 失败连续 ≥3 次 | 退出 + error report |
| 用户 mid-loop 发消息 | 暂停（不退出），可 resume |

**Summary 输出格式：**
```
[/pilot — Stopped]
模式: [N - 名称]
总轮次: N | 实际时长: <duration>
退出原因: <user / max_iter / max_dur / tool_failure>

--- 关键事件日志 ---
[HH:MM:SS] <event 1>
[HH:MM:SS] <event 2>
...

--- 最终屏幕状态 ---
<one-line>
```

---

## 截图工具优先级

1. **`mcp__Claude_in_Chrome__computer`**（action: screenshot）
   - Chrome MCP active 时
   - In-memory base64，无需 disk write

2. **PowerShell fallback**（同旧 accompany）：
```powershell
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $screen.Width,$screen.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
$bmp.Save('C:/temp/pilot_check.png')
$g.Dispose(); $bmp.Dispose()
```
然后 `Read C:/temp/pilot_check.png`

**Tool check 在 startup**：spawn Sonnet 跑一次测试截图。失败 → 不进 loop，报错退出。

---

## Limits

| 参数 | 默认 | 配置 | 硬上限 |
|------|------|------|-------|
| `interval` | 15s | `/pilot 30s` 或 `/pilot 5m` | min=5s, max=2h |
| `max_iter` | 30 | `/pilot 15s max=50` | 100 |
| `max_dur` | 30 min | `/pilot 15s dur=1h` | 2h |
| Screenshot 存储 | in-memory + 临时文件 | 不可改 | 不持久 |

---

## Hard Rules

1. ⛔ **Mode 1 不给指令** — 即使用户操作错了也只描述不指挥
2. ⛔ **Mode 4 默认静默** — 不打断写代码节奏，只在大段完成时反馈
3. ⛔ **Sonnet subagent 不能给建议** — JSON 输出 only，决策权在主 Opus
4. ⛔ **触发后 mode 询问不可跳** — 除非 `--mode=N` 显式给出
5. ✅ **每轮独立 spawn Sonnet** — 不复用 context，避免 Sonnet 上下文累积
6. ✅ **退出必给 summary** — 不允许静默退出

---

## 与现有 skills 的关系

| Skill | 关系 |
|-------|------|
| `accompany` | **已合并到 /pilot mode 3** — accompany 触发词向后兼容，自动映射 mode 3 |
| `/loop` | 跑 prompt（无截图），不同维度，不冲突 |
| `/schedule` | 离线 cron，不需要用户在场，不同语义 |
| `/algo-prep` | 在 algo-prep 中间不打断；algo-prep Phase 2 写代码时可手动 `/pilot 30s --mode=4` 监控 |
| `/teach` | teach 中间用户可 `/pilot 30s --mode=3` 让 bot 主动跟进 |

---

## 示例流

### 例 1: 等待 GCP 实例 creating
```
用户: /pilot 30s
[/pilot] 场景类型？回复数字：1=等待 / 2=实操 / 3=教程 / 4=代码
用户: 1

[/pilot] mode 1 启动 | interval 30s | max 30 轮 (15 min)
说"停"退出，按 ESC 中断当前 sleep。

[14:22:00 | Round 1] GCP Console — Cloud SQL 实例状态 "creating"
... (静默 5 轮，状态无变化) ...
[14:24:30 | Round 6] GCP Console — 状态变为 "runnable" ✅
[Key Event] 实例创建完成

用户: 停
[/pilot — Stopped] mode 1 | 6 轮 | 2.5 min | 用户停止
```

### 例 2: GCP 建库实操
```
用户: /pilot 15s
[/pilot] 场景类型？...
用户: 2

[/pilot] mode 2 启动 | interval 15s

[14:30:00 | Round 1] GCP Console — Cloud SQL 实例创建表单，DB version 选择中
[14:30:15 | Round 2] GCP Console — Configuration 页面，Region 已选 us-central1
... 连续 3 轮无变化 ...
[等待中... 已 3 轮无变化]
[14:31:30 | Round 6] GCP Console — Backup 配置页面 ⚡ change detected
... 连续 4 轮无变化 ...
[14:32:30 | Round 10 | ⚠️ 卡住] 已 4 轮停在 Backup 页面，需要帮助吗？

用户: 不知道选哪个保留期
... 进入对话 ...
用户: 继续 pilot
[/pilot] resumed mode 2 | round 11 ...
```

---

## Initialization

触发后：
1. 解析 interval / mode / task 参数
2. 如无 mode → 输出 mode 询问，等用户回复
3. Tool check（spawn 1 个测试 Sonnet 截图）
4. 进入 main loop
5. 严格按 Mode rules 决定每轮输出

**首次使用提示**（如检测到用户从未用过 /pilot）：
"这是 /pilot — 周期截图监控，4 mode 适配不同场景。Sonnet subagent 跑 loop body，主 Opus 处理智能。说'停'退出。"
