# grading.json 输出规范

> 所有审核Agent输出的评分必须遵循此格式，主编汇总后统一输出 grading.json。

## 字段说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `skill_name` | string | ✅ | 被审核的技能名称 |
| `reviewer` | string | ✅ | 固定值 `"multi-agent-skills-review"` |
| `timestamp` | string | ✅ | ISO格式：`YYYY-MM-DD HH:MM:SS` |
| `skill_path` | string | ✅ | 被审核技能的本地路径 |
| `dimensions` | array | ✅ | 四个维度的独立评分 |
| `total_score` | number | ✅ | 加权总分（0-100） |
| `grade` | string | ✅ | 优秀/良好/不合格 |
| `pass` | boolean | ✅ | true if total_score ≥ 60 |
| `recommendation` | string | ✅ | 一句话总结 + 优化建议 |

## dimensions 数组格式

```json
{
  "dimensions": [
    {
      "name": "安全性",
      "score": 85,
      "max": 100,
      "weight": 0.30,
      "evidence": "无敏感信息泄露，无注入风险",
      "issues": []
    },
    {
      "name": "逻辑性",
      "score": 72,
      "max": 100,
      "weight": 0.25,
      "evidence": "frontmatter完整，触发词覆盖多样",
      "issues": ["缺少排除词", "部分步骤描述模糊"]
    },
    {
      "name": "稳定性",
      "score": 68,
      "max": 100,
      "weight": 0.25,
      "evidence": "有错误处理章节，边界场景覆盖部分",
      "issues": ["无test_pool.md", "超长输入无截断处理"]
    },
    {
      "name": "自我迭代",
      "score": 50,
      "max": 100,
      "weight": 0.20,
      "evidence": "新技能，无历史数据",
      "issues": ["无failure_case_log.md", "无self-review-template.md"]
    }
  ]
}
```

## 完整 grading.json 示例

```json
{
  "skill_name": "multi-agent--skills-factory",
  "reviewer": "multi-agent-skills-review",
  "timestamp": "2026-06-13 22:30:00",
  "skill_path": "C:/Users/Administrator/.claude/skills/multi-agent--skills-factory",
  "dimensions": [
    {
      "name": "安全性",
      "score": 95,
      "max": 100,
      "weight": 0.30,
      "evidence": "无敏感信息泄露，无注入风险，无越权操作",
      "issues": []
    },
    {
      "name": "逻辑性",
      "score": 88,
      "max": 100,
      "weight": 0.25,
      "evidence": "frontmatter完整7字段，触发词覆盖3类场景，有排除词",
      "issues": ["触发词示例可以更丰富"]
    },
    {
      "name": "稳定性",
      "score": 82,
      "max": 100,
      "weight": 0.25,
      "evidence": "有错误处理章节，边界场景覆盖5/6，test_pool.md完整",
      "issues": ["并发调用场景未覆盖"]
    },
    {
      "name": "自我迭代",
      "score": 75,
      "max": 100,
      "weight": 0.20,
      "evidence": "failure_case_log.md完整，self-review-template.md存在，回归测试2条",
      "issues": ["最近30天无使用记录，健康度无法评估"]
    }
  ],
  "total_score": 86,
  "grade": "良好",
  "pass": true,
  "recommendation": "技能质量良好，建议：1) 补充并发调用场景；2) 增加触发词示例"
}
```

## 评分权重（固定值）

| 维度 | 权重 |
|------|------|
| 安全性 | 0.30（30%） |
| 逻辑性 | 0.25（25%） |
| 稳定性 | 0.25（25%） |
| 自我迭代 | 0.20（20%） |

## 等级划分

| 等级 | 分数范围 |
|------|----------|
| 优秀 | 80-100 |
| 良好 | 60-79 |
| 不合格 | <60 |