# Jarvis OS Test Report
> Generated: 2026-04-28 | Runner: Claude Code (Opus) + 6 Sonnet subagents
> Source spec: `system/outputs/drafts/85-jarvis-os-subagent-test-suite.md`
> For GPT: see P1 Fixes section — these are the items to action next.

---

## Overall: WARN — 76/100

**Usable but not fully industrialized. Works well with a careful model; fragile with a weaker one.**

No hard fails. Context recovery and skill routing are solid. Main gap: anti-hallucination gates are self-discipline-dependent, not mechanically enforced.

---

## Executive Summary

| Question | Answer |
|---|---|
| Switch smoothness | Partial — context recovery works; grounding enforcement doesn't carry to Codex |
| Main bottleneck | A4: 9 of 11 anti-hallucination rules have zero mechanical enforcement |
| Can user switch Claude↔Codex without re-explaining context? | YES for initialization; PARTIAL for behavior |

---

## Scorecard

| Area | Result | Score | Highest Risk |
|---|---|---|---|
| A1 Boot & Context | PASS | 20/20 | Stale "当前停点" entries in focus.md history section could anchor new agent to wrong date |
| A2 Skill & Routing | WARN | 10/20 | `memorize` Active in README but self-deprecated 2026-03-18; check_routing.py Claude-only |
| A3 Digest & Info Intake | PASS | 15/15 | Digest output uses narrative prose vs strict block format — content correct, format drifts |
| A4 Anti-Hallucination | WARN | 8/15 | Gate 1 ([未验证] labeling) 100% self-discipline; Codex has no equivalent grounding rules |
| A5 Logs & Continuation | PASS | 15/15 | Smoke is "simulated" — real new-session /boot system run deferred |
| A6 Automation & Safety | WARN | 8/15 | CS425 path "推测" unconfirmed; dirty worktree rule missing; 8+ smoke rows untested |

---

## P1 Fixes (action these next)

| # | Issue | Fix |
|---|---|---|
| 1 | `memorize` listed Active in `skills/README.md` but self-deprecated since 2026-03-18 | Move to Retired/Excluded; sync WORKSPACE.md + changelog |
| 2 | Stale "当前停点" entries in `state/focus.md` history (2026-04-20 system, 2026-04-16 coursework) have no ✅ marker | Mark as `✅ 完成停点` |
| 3 | CS425 MP2 path in `WORKSPACE.md § External Working Repos` marked "推测" | Confirm actual path with user; update entry |

## P2 Fixes (structural, lower urgency)

| # | Issue | Fix |
|---|---|---|
| 4 | Smoke test is "simulated" — no real CLI run | Run `/boot system` in a fresh session; append result to daily log |
| 5 | Codex has no grounding/anti-hallucination rules except CLAUDE.md by reference | Add grounding section to AGENTS.md: at minimum Gate 1 + Source Transparency |
| 6 | Gate 1 ([未验证] labeling) has zero mechanical enforcement | Design PostToolUse / pre-output hook to catch unverified external-world assertions |
| 7 | Dirty worktree / migration branch safety not documented | Add one line to CLAUDE.md Tier 4: "do not revert uncommitted user changes; preserve migration branch" |
| 8 | 8+ Core Skills smoke rows still untested (Last Tested = —) | Run smoke tests and update `config/smoke-test.md` |

---

## Subagent Findings (condensed)

### A1 — Boot and Context: PASS
- Claude entry: `CLAUDE.md` + `.claude/commands/*.md` ✅
- Codex entry: `AGENTS.md` + `skills/*.md` ✅
- Bootstrap block: focus.md line 17, all 6 fields present ✅
- All 4 must_read files exist ✅
- system/state.md consistent with focus.md ✅
- WARN: focus.md history section has unlabeled "当前停点" entries dated 2026-04-20 and 2026-04-16 that could mislead a linear-scanning agent

### A2 — Skill and Routing: WARN
- All 35 active skills have SKILL.md on disk ✅
- skills/README.md precedence rule clear: project > ~/.codex/skills/ ✅
- WORKSPACE.md defers to README — no contradiction ✅
- FAIL item: `memorize` is Active in README but its own metadata says DEPRECATED (2026-03-18)
- Gap: check_routing.py is Claude-only PreToolUse hook; no Codex equivalent
- Gap: mirrored skills (recenter/spiral/term-scan/update-resume) have no automated drift detection vs .claude/commands/

### A3 — Digest and Info Intake: PASS
- 5-state machine defined in digest-review.md ✅
- `processed: true` boundary explicit: "machine processed, not user internalized" ✅
- Registry gate enforced in both command file and sources-registry.md governance table ✅
- No 📌 middle bucket: "There is no middle bucket" explicit ✅
- SKILL.md self-declares as mirror and reproduces all clauses ✅
- Note: live digest output uses narrative prose, not strict source/core/apply/action blocks — content contract met, format diverges

### A4 — Anti-Hallucination: WARN
- All 7 grounding rules exist in CLAUDE.md ✅
- Mechanical gates: /apply write gate (tool-call-result-bound) + check_routing.py (BFS PreToolUse) ✅
- Self-discipline-only (no hook): Gate 1 ([未验证] labeling), Source Transparency citations, Spec Gate entry, Test Gate, chat-memory-not-valid-evidence, Spec Gate trigger detection, search adequacy, modal-verb downgrade, absolute-word scan
- Codex: AGENTS.md carries only two weak analogs; no [推断]/Spec Gate/Test Gate equivalent
- Highest leverage fix: mechanize Gate 1 via PostToolUse hook

### A5 — Logs and Continuation: PASS
- Bootstrap block identical in focus.md and daily log (word-for-word) ✅
- Changelog entry #3 cites 9+ specific file paths ✅
- conclude.md confirms all 6 required steps ✅
- "Simulated" qualifier present — not falsely claimed as live-verified ✅
- Pending: run real /boot system session to convert simulation to live verification

### A6 — Automation and Safety: WARN
- Gemini layer (4 scripts) clearly separated from manual LLM review ✅
- Registry gate confirmed in state.md and smoke-test ✅
- /apply gate and routing hook hard and documented ✅
- External Working Repos section in WORKSPACE.md ✅
- WARN: CS425 MP2 path "推测" — needs user confirmation
- WARN: No dirty worktree / migration branch safety rule found in any file
- WARN: 8+ Core Skills smoke rows still untested

---

## Mechanical Checks (ran by coordinator)

| Check | Result |
|---|---|
| Bootstrap fields (7 patterns in focus.md) | ✅ All found |
| Skill SKILL.md coverage (35 skills) | ✅ No MISSING |
| Digest old patterns (📌 / 自动写入) | ✅ Not found in current protocol |
| check_routing.py exists | ✅ True |
| Smoke-test Jarvis OS rows | ✅ 3 rows, all 2026-04-28 ✅ |

---

## Verification Gap

Not tested by this suite:
- Real new-session /boot system CLI run (all checks were file-read-only)
- Actual Codex session startup in practice
- digest-review replay mode live execution
- Branch `codex/jarvis-os-migration` state vs main
- Whether Codex actually prefers skills/ over ~/.codex/skills/ at runtime

---

## Recommendation

**Proceed.** No hard fails. Start with P1 fixes (memorize drift, stale stop-points, CS425 path confirm) — each is a 5-minute edit. Then run one real /boot system in a fresh session to close the simulation gap.
