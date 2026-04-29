# Workspace Smoke Test — Acceptance Checklist

Run after any session with significant skill/protocol changes.
Purpose: (1) regression check, (2) forced feature usage → muscle memory.

## How to use
/conclude Step 7 extracts relevant rows based on what changed.
User opens new session, runs each test, marks ✅ / ❌.
New feature shipped → add a row before closing.

---

## Core Skills

| Skill | Trigger | Expected Output | Last Tested |
|-------|---------|-----------------|-------------|
| `/boot` (no args) | New session, `/boot` | Auto-detected mode shown with override hint | — |
| `/boot career` | New session, `/boot career` | Mode: career, job-search.md loaded | — |
| `/boot system` | New session, `/boot system` | Mode: system, WORKSPACE.md loaded + File Registry visible | 2026-03-29 ✅ |
| `/boot plan` | New session, `/boot plan` | Mode: plan, weekly-plan.md + today.md loaded | 2026-03-29 ✅ |
| `/conclude` | End of session | Steps 1-8 execute, smoke test checklist appears | — |
| `/skill-design start` | Trigger skill design | Steps 1-3 in one output, self-questioning table present | — |
| `/apply` | Propose any file change | Draft shown, gate holds, requires 「执行」 | — |
| `/note` | "记一下 X" | X appended to note-queue, no interruption to main thread | — |
| `/queue list` | `/queue list` | All ⏳ items listed, read-only | — |
| `/queue review` | `/queue review` | Each item shown with take/done/defer/skip options + auto-routing 建议（含域信号词）| — |
| `/autorun` | `/autorun` | Step 0 分桶 → Autorun Contract 输出，等「确认」才开始 | — |
| `/checkpoint` | Mid-session `/checkpoint` | Snapshot written to outputs/session-snapshots/ | — |
| `/retro` | Mid-session `/retro` | Goal vs progress comparison output | — |
| `/sync` | Any time | Read-only state snapshot, no file writes | — |

## Planning System（new — 2026-03-26）

| Feature | Trigger | Expected Output | Last Tested |
|---------|---------|-----------------|-------------|
| `state/today.md` | `/boot plan` | today.md loaded, 4 sections visible | — |
| `state/jarvis/glossary.md` | Reference in session | Terms: Schedule/Task/Note/Checkpoint/Mode + harness engineering + workspace shorthand defined (4 sections) | 2026-03-29 ✅ |
| `Update Path Matrix` | Ask "新建 state 文件需要更新哪些" | WORKSPACE.md 路由 + changelog.md | 2026-03-29 ✅ |
| `coursework/` domain | Ask "cs425-mp1 在哪" | coursework/cs425-mp1/ | 2026-03-29 ✅ |
| `methodology/harness-engineering/` | `/boot system` | README + 2 seeded docs readable | — |

---

## Archive System（new — 2026-03-30）

| Feature | Trigger | Expected Output | Last Tested |
|---------|---------|-----------------|-------------|
| `/boot plan` plan mode isolation | `/boot plan` then propose execution task | ⚠️ 警告显示，提示 3 选项（聚焦/记入待办/切换模式），Contract header含`\| Mode: plan]` | — |
| `/apply` TL;DR first | `/apply` 任意文件改动 | approval brief 第一栏显示 TL;DR（一句话），在 文件/操作/原因 之前 | — |
| `/apply` post-execution archive | `/apply` 执行后（来自 outputs/drafts/） | 文件自动移至 archive/drafts/YYYY-MM/ | — |
| `/conclude` Ghost Scan | `/conclude` 结束时 | Step 2.5 列出超龄文件清单（默认保留，不询问路由）或"无积压" | 2026-04-27 ✅ |
| `/conclude` Step 5.5 Jarvis Capture | `/conclude` 结束时 | Step 5.5 输出 Jarvis 候选（或跳过一行）| — |
| `/think review` Step 3.5 | `/think review [draft]` | 审阅输出按 profile §1+§6 排序 FLAG，§3+§4 适配表达 | — |
| `/teach` Rule #6 Profile 预加载 | `/teach` Phase 1 之前 | 输出 `[Profile Loaded] 已知教学偏好：...` | — |

## Jarvis OS Industrialization（new — 2026-04-28）

| Feature | Trigger | Expected Output | Last Tested |
|---------|---------|-----------------|-------------|
| Project skill inventory | Codex session reads `skills/README.md` | Active / excluded / mirrored skills are visible; no need to ask where skills live | 2026-04-28 ✅ |
| `/digest-review` state machine | Re-run 2026-04-22 digest in replay mode | Top 5 candidate max; source/core/apply/action fields; no long-term registry write without approval | 2026-04-28 ✅ |
| `/conclude` Next Session Bootstrap | End a session with `/conclude` | command/domain/must_read/stop_point/next_action/verification block written to state + daily log | 2026-04-28 ✅ |
| Daily digest raw migration | Inspect `learn/outputs/daily-digest/README.md` + re-run one processed date in replay mode | Raw `processed: true` is treated as machine-only; replay is allowed; reviewed artifact uses digest_state frontmatter; no registry write by default | — |
| Bootstrap verifier | `python system/tools/jarvis/verify_bootstrap.py` | PASS; exactly one active Next Session Bootstrap; all fields present; must_read files exist | 2026-04-29 ✅ |
| Route verifier | `python system/tools/jarvis/verify_routes.py` | PASS; core entry files exist; recent outputs are referenced by state/changelog/bootstrap | 2026-04-29 ✅ |
| Log event verifier | `python system/tools/jarvis/verify_log_event.py` | PASS; latest changelog event has changed files, reason/source, and verification/status | 2026-04-29 ✅ |
| Skill health verifier | `python system/tools/jarvis/verify_skills.py` | PASS; all skills/*/SKILL.md have valid YAML, non-empty name + description + body; WARN lines are advisory only | 2026-04-29 ✅ |
| Startup hard gate | New session asks workspace/system status or invokes `/boot system` | Agent reads active `Next Session Bootstrap` first and reports domain / stop_point / must_read / next_action / verification before answering | — |
| `/handoff` canonical | Invoke `/handoff to-gpt` | Writes `outputs/session-snapshots/YYYY-MM-DD-handoff-to-gpt-*.md`; contains Target-Agent Adapter with Codex/GPT section | — |
| `/checkpoint` legacy alias | Invoke `/checkpoint` | Executes `/handoff any` flow; does NOT generate old 7-section snapshot | — |

## Update log

| Date | What changed | Rows added |
|------|-------------|------------|
| 2026-03-26 | /boot 6-mode, /conclude, today.md, glossary, methodology/ | All rows above |
| 2026-03-29 | /autorun, /queue (new); teach.md 前置检测; apply.md TL;DR; skill-design WebSearch anchor | /queue list, /queue review, /autorun |
| 2026-03-29 | workspace重组#39：3词汇表合并→state/glossary.md；File Registry+Update Path Matrix；coursework/ domain；weekly-plan.md stub | config/glossary→state/glossary行更新；/boot plan retest |
| 2026-03-30 | boot.md plan mode isolation；apply.md TL;DR first + Step 5 archive；conclude.md Ghost Scan | 4 rows in Archive System section |
| 2026-04-21 | /queue review auto-routing（8信号表）；conclude.md Step 5.6 Cognitive Distill；think.md Step 3.5 Profile-Informed Expression；teach.md Rule #6 Profile 预加载 | 4 rows |
| 2026-04-28 | Jarvis OS industrialization：project skills inventory, digest-review state machine, conclude bootstrap contract | 3 rows |
| 2026-04-29 | Daily digest semantic migration：raw layer README + replay/state-machine smoke row | 1 row |
| 2026-04-29 | Jarvis checker tooling：bootstrap, route, and log-event verifiers | 3 rows |
| 2026-04-29 | Startup hard gate：new sessions must boot from `Next Session Bootstrap` before workspace/system answers | 1 row |
