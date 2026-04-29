# /tldr — 用户视角摘要

**触发词：** `/tldr`、`/tldr ux`、`/tldr changes`、`/tldr status`、`/tldr decision`、"给我 tldr"、"总结一下你刚做了什么"

**不触发场景：**
- 需要完整文件 diff → /apply changes 视图
- 需要教学内容回顾 → /teach 费曼环节

---

## Design Philosophy

其他 skill 的长输出是给系统的，/tldr 是给人的。
目标：用户一眼看清"这对我意味着什么"，不需要读完整输出。

作为依赖模块使用：其他 report-类 skill 在完成后引用 `/tldr`，
格式定义统一在本文件。skill 只写指针，不复制格式。

---

## 模式选择

### 4 种模式

| 模式 | 适用场景 | 参数 |
|------|---------|------|
| `ux` | skill/协议变更、文件修改执行后 | `/tldr ux` 或默认 |
| `changes` | 用户想知道改了哪些文件 | `/tldr changes` |
| `status` | /boot、/scan、/sync、/conclude 之后 | `/tldr status` |
| `decision` | 设计讨论、/skill-design、/sys-update 前期 | `/tldr decision` |

### Auto-detect 规则（无参数时）

按顺序匹配，第一个命中为准：

1. 上一个操作 = 文件写入 / skill 变更 / /apply 执行 → **ux**
2. 上一个操作 = /boot / /scan / /sync / /conclude → **status**
3. 上一个操作 = 设计讨论 / /skill-design / /sys-update 讨论阶段 → **decision**
4. 无法判断 → **ux**（默认，覆盖最广）

首行必须标注模式来源：`(auto)` 或 `(param)`，用户可随时用参数覆盖。

---

## 输出格式

### ux 模式（默认）

```
[TL;DR — UX (auto/param)]
→ [一句话：这次之后，你的哪个操作体验具体变了]
原来：[没有时你需要做 X]
现在：[有了之后只需要做 Y]
验证：输入 [触发词/操作] → 预期看到 [Z]；否则 = 未生效
```

### changes 模式

```
[TL;DR — Changes (auto/param)]
→ [一句话：共改了 N 个文件，主要方向是 X]
• [文件1] — [一句话说明变了什么]
• [文件2] — [一句话说明变了什么]
```

### status 模式

```
[TL;DR — Status (auto/param)]
→ 当前焦点：[一句话]
完成：[N 项，列举关键词]
未完成：[N 项]
下一步：[具体第一个动作，可直接执行]
```

### decision 模式

```
[TL;DR — Decision (auto/param)]
→ 决策：[一句话]
理由：[核心原因，一句话]
排除：[最主要替代方案] — 因为 [一句话]
```

---

## 被其他 Skills 引用的方式

以下 skill 在完成后引用 /tldr 作为最后输出步骤：

| Skill | 嵌入位置 | 默认模式 |
|-------|---------|---------|
| `/autorun` | batch /apply 全部完成后 | ux |
| `/skill-design` | Vetted Draft 输出后 | ux |
| `/sys-update` | 执行完成后 | ux |
| `/scan` | 健康报告输出后 | status |
| `/apply` | approval brief 第一栏（已有，格式与本文件对齐） | ux |

引用格式（在对应 skill 中写）：
```
→ /tldr 摘要（格式见 tldr.md，auto-detect 模式）
```

---

## Protocol Constraints

- **首行必须标注模式来源**：`[TL;DR — UX (auto)]` 或 `[TL;DR — UX (param)]`
- **每种模式最多 5 行**：禁止扩展成长段落，本末倒置
- **不替代完整输出**：tldr 是附加摘要层，不是内容本体
- **其他 skill 引用时只写指针**：不复制格式定义到各 skill 文件
- **auto-detect 可覆盖**：用户任何时候说 `/tldr [mode]` 立即切换
