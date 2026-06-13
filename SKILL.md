---
name: multi-agent--skills-review
description: Use when 需要审核AI技能的质量，评估安全性、逻辑性、稳定性、自我迭代完整性，或基于审核结果优化技能。满足任一即可触发：用户说"审核技能"、"review this skill"、"帮我看看这个技能有没有问题"。
version: 1.0.0
author: Muru AI
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [multi-agent, skill-review, quality, security, self-improvement]
    related_skills: [multi-agent--skills-factory]
---

# Multi-Agent Skills Review — 多Agent协作技能审核

> 一次审核，四维并行，自动生成报告 + 优化建议。

## Overview

主编调度 → 4个审核Agent并行 → 汇总评分 → 生成优化建议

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
   主编汇总评分报告
         ↓
   生成 grading.json
         ↓
   输出优化建议（P0/P1/P2）
```

## When to Use

**触发词（满足任一即可）：**

📦 **审核类**：
- "审核技能"
- "review this skill"
- "帮我看看这个技能有没有问题"
- "检查一下这个技能"
- "评估这个技能的质量"

📝 **优化类**：
- "根据审核结果优化技能"
- "修复审核中发现的问题"
- "让这个技能更完善"

🔧 **快捷指令**：`/审核技能 [路径]`

## 审核维度

| 维度 | 权重 | 评分范围 |
|------|------|----------|
| 🔒 安全性 | 30% | 0-100 |
| 🧩 逻辑性 | 25% | 0-100 |
| 🏗️ 稳定性 | 25% | 0-100 |
| 🔄 自我迭代 | 20% | 0-100 |

**评分计算：**
```
总分 = 安全性×0.30 + 逻辑性×0.25 + 稳定性×0.25 + 自我迭代×0.20
```

**评分规则：**
- ≥80分：✅ 优秀，技能质量良好
- 60-79分：⚠️ 良好，有改进空间
- <60分：🔧 不合格，需要修复

## 审核流程

### Step 1：主编接收技能路径

主编收到用户请求后：
1. 确认技能路径（本地文件路径）
2. 验证 SKILL.md 是否存在
3. 如果不存在，返回友好错误提示

### Step 2：并行调度4个审核Agent

**安全审核 Agent** → 检查敏感信息、注入风险、越权、依赖安全  
**逻辑审核 Agent** → 检查流程完整性、触发词合理性、输入输出定义  
**稳定性审核 Agent** → 检查错误处理、边界场景、容错机制  
**自我迭代审核 Agent** → 检查错误日志、自我复盘、回归测试机制

### Step 3：主编汇总评分

读取各Agent的审核报告，汇总生成综合评分：
- 更新 grading.json
- 生成审核报告（markdown格式）
- 输出优化建议（P0/P1/P2）

### Step 4：输出结果

主编向用户输出：
1. **四维评分表**：安全性 / 逻辑性 / 稳定性 / 自我迭代
2. **综合评分**：总分 + 等级
3. **问题列表**：按优先级排列
4. **优化建议**：具体可操作的改进措施

### Step 5：（可选）优化技能

用户要求优化时，主编调度开发者Agent，根据审核结果更新 SKILL.md：
- P0项必须修复
- P1项本迭代修复
- P2项下版本规划

## 目录结构

```
multi-agent--skills-review/
├── SKILL.md                    ← 主入口（主编调度）
├── scripts/
│   ├── review_skill.py         ← 执行审核（读取+解析+评分）
│   └── grade_skill.py         ← 生成 grading.json
└── references/
    ├── security_review.md      ← 安全审核Agent模板
    ├── logic_review.md         ← 逻辑审核Agent模板
    ├── stability_review.md    ← 稳定性审核Agent模板
    ├── self_iteration_review.md ← 自我迭代审核Agent模板
    ├── report_template.md      ← 审核报告模板
    └── grading_schema.md      ← grading.json格式规范
```

## 脚本使用

| 脚本 | 用途 |
|------|------|
| `python scripts/review_skill.py <skill-path>` | 执行完整审核，输出报告 |
| `python scripts/grade_skill.py <review-report>` | 生成 grading.json |