# Multi-Agent Skills Review

[English](#english) · [中文](#中文)

---

## English

### Overview

**Multi-Agent Skills Review** is an automated quality auditor for AI Skills. Through 4 specialized review agents working in parallel, it audits any skill across Security, Logic, Stability, and Self-Iteration dimensions — and generates a scored report with prioritized improvement suggestions.

### Core Features

- **4-Dimension Parallel Audit**: Security (30%) · Logic (25%) · Stability (25%) · Self-Iteration (20%)
- **Automated Scorer**: 99/100 self-score (Excellent)
- **Prioritized Fixes**: P0/P1/P2 improvement suggestions
- **grading.json Output**: Standardized scoring format for integration
- **Self-Improving**: Built-in failure case log + self-review mechanism

### Review Dimensions

| Dimension | Weight | What It Checks |
|-----------|--------|----------------|
| 🔒 **Security** | 30% | Hardcoded secrets, injection risks, privilege escalation, dependency safety |
| 🧩 **Logic** | 25% | frontmatter completeness, trigger word quality, flow clarity, I/O definitions |
| 🏗️ **Stability** | 25% | Error handling, boundary cases, test coverage, fault tolerance |
| 🔄 **Self-Iteration** | 20% | failure_case_log, self-review template, regression tests |

**Scoring Rules:**
- **≥80pts** Excellent — skill is high quality
- **60-79pts** Good — has room for improvement
- **<60pts** Fail — requires fixes before launch

### Trigger Words

**📋 Review** — audit a skill:
- "Review this skill"
- "Audit this AI skill"
- "Check this skill for problems"
- "Assess skill quality"
- "帮我审核这个技能"

**📝 Optimize** — fix based on review:
- "Optimize this skill based on review"
- "Fix the issues found"
- "Improve this skill"

**🔧 Slash commands:**
- `/审核技能 [path]`

### Agent Team

| Agent | Output | Responsibilities |
|-------|--------|------------------|
| Security Reviewer | Security report | Scan for secrets, injection, privilege risks |
| Logic Reviewer | Logic report | Check frontmatter, triggers, flow completeness |
| Stability Reviewer | Stability report | Verify error handling, boundary cases, tests |
| Self-Iteration Reviewer | Self-iteration report | Audit failure_case_log, self-review, regression |
| Editor-in-Chief | Final grading | Aggregate reports, generate grading.json, prioritize fixes |

### Review Flow

```
User says "review this skill"
         ↓
Editor-in-Chief receives skill path
         ↓
   ┌──────┴──────┐
   ↓      ↓      ↓      ↓
Security Logic Stability Self-Iter
 Review  Review  Review  Review
   ↓      ↓      ↓      ↓
   └──────┴──────┴──────┘
         ↓
   Editor aggregates reports
         ↓
   Generate grading.json
         ↓
   Output: 4-dim score + P0/P1/P2 fixes
```

### Automation Scripts

| Script | Purpose |
|--------|---------|
| `scripts/review_skill.py <skill-path>` | Run full 4-dimension audit |
| `scripts/review_skill.py <skill-path> --json` | Output grading.json only |

### Directory Structure

```
multi-agent--skills-review/
├── SKILL.md                    ← Main entry
├── grading.json               ← Self-review result (99/100 优秀)
├── scripts/
│   └── review_skill.py       ← 4-dimension automated reviewer
└── references/
    ├── security_review.md      ← Security reviewer agent template
    ├── logic_review.md        ← Logic reviewer agent template
    ├── stability_review.md    ← Stability reviewer agent template
    ├── self_iteration_review.md ← Self-iteration reviewer template
    ├── grading_schema.md     ← grading.json format spec
    ├── test_pool.md           ← Test case pool
    ├── failure_case_log.md  ← Error case log (self-improvement)
    └── self-review-template.md ← Self-review flow template
```

---

## 中文

### 概述

**Multi-Agent Skills Review** 是 AI 技能的自动化质量审核工具。通过 4 个专业审核 Agent 并行工作，从安全性、逻辑性、稳定性、自我迭代四个维度审核任意技能，输出带评分的审核报告和优先级改进建议。

### 核心特性

- **四维并行审核**：安全性(30%) · 逻辑性(25%) · 稳定性(25%) · 自我迭代(20%)
- **自动化评分**：自审得分 99/100（优秀）
- **优先级修复建议**：P0/P1/P2 三级改进建议
- **grading.json 输出**：标准化评分格式，可对接其他系统
- **自我迭代机制**：内置错误日志 + 自我复盘

### 审核维度

| 维度 | 权重 | 审核内容 |
|------|------|----------|
| 🔒 **安全性** | 30% | 敏感信息泄露、注入风险、越权操作、依赖安全 |
| 🧩 **逻辑性** | 25% | frontmatter完整性、触发词质量、流程清晰度、输入输出定义 |
| 🏗️ **稳定性** | 25% | 错误处理、边界场景、测试覆盖率、容错机制 |
| 🔄 **自我迭代** | 20% | 错误日志、自我复盘模板、回归测试机制 |

**评分规则：**
- **≥80分** 优秀 — 技能质量良好
- **60-79分** 良好 — 有改进空间
- **<60分** 不合格 — 需修复后才能上线

### 触发词

**📋 审核类**：
- "审核技能"
- "帮我看看这个技能有没有问题"
- "检查一下这个技能"
- "评估这个技能的质量"

**📝 优化类**：
- "根据审核结果优化技能"
- "修复审核中发现的问题"

**🔧 快捷指令**：`/审核技能 [路径]`

### Agent 团队

| Agent | 输出 | 职责 |
|-------|------|------|
| 安全审核 Agent | 安全报告 | 扫描敏感信息、注入、越权风险 |
| 逻辑审核 Agent | 逻辑报告 | 检查 frontmatter、触发词、流程完整性 |
| 稳定性审核 Agent | 稳定性报告 | 验证错误处理、边界场景、测试覆盖 |
| 自我迭代审核 Agent | 自我迭代报告 | 审核错误日志、自我复盘、回归测试 |
| 主编 | 最终评分 | 汇总报告、生成 grading.json、优先级排序 |

### 审核流程

```
用户说"审核技能"
         ↓
主编接收技能路径
         ↓
   ┌──────┴──────┐
   ↓      ↓      ↓      ↓
安全   逻辑   稳定   自我迭代
审核   审核   审核   审核
   ↓      ↓      ↓      ↓
   └──────┴──────┴──────┘
         ↓
   主编汇总审核报告
         ↓
   生成 grading.json
         ↓
   输出：四维评分 + P0/P1/P2 改进建议
```

### 自动化脚本

| 脚本 | 用途 |
|------|------|
| `python scripts/review_skill.py <skill-path>` | 执行完整四维审核 |
| `python scripts/review_skill.py <skill-path> --json` | 仅输出 grading.json |

### 目录结构

```
multi-agent--skills-review/
├── SKILL.md                    ← 主入口
├── grading.json               ← 自审结果（99/100 优秀）
├── scripts/
│   └── review_skill.py       ← 四维自动化审核脚本
└── references/
    ├── security_review.md      ← 安全审核Agent模板
    ├── logic_review.md        ← 逻辑审核Agent模板
    ├── stability_review.md    ← 稳定性审核Agent模板
    ├── self_iteration_review.md ← 自我迭代审核Agent模板
    ├── grading_schema.md     ← grading.json格式规范
    ├── test_pool.md           ← 测试用例池
    ├── failure_case_log.md  ← 错误案例日志（自我迭代）
    └── self-review-template.md ← 自我复盘流程模板
```

---

## Self-Review Result / 自审结果

| Dimension | Score |
|-----------|-------|
| 🔒 Security | 100/100 |
| 🧩 Logic | 100/100 |
| 🏗️ Stability | 95/100 |
| 🔄 Self-Iteration | 100/100 |
| **Total** | **99/100** |

---

MIT License