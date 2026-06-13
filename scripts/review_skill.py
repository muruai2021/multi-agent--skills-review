#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
review_skill.py — 对目标技能执行四维审核

用法：
  python review_skill.py <skill-path>          # 执行完整审核
  python review_skill.py <skill-path> --json  # 仅输出 grading.json
  python review_skill.py <skill-path> --report # 仅输出审核报告

审核维度：
  安全性（30%）  逻辑性（25%）  稳定性（25%）  自我迭代（20%）
"""

import sys
import re
import json
from pathlib import Path
from datetime import datetime

# Windows stdout UTF-8 fix
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


# ─── 权重配置 ──────────────────────────────────────────────
WEIGHTS = {
    "安全性": 0.30,
    "逻辑性": 0.25,
    "稳定性": 0.25,
    "自我迭代": 0.20,
}

# ─── 敏感信息模式 ─────────────────────────────────────────
SENSITIVE_PATTERNS = [
    (r'password\s*[:=]\s*["\'][^"\']{3,}["\']', "password 硬编码"),
    (r'api[_-]?key\s*[:=]\s*["\'][^"\']{8,}["\']', "api_key 硬编码"),
    (r'token\s*[:=]\s*["\'][^"\']{8,}["\']', "token 硬编码"),
    (r'secret\s*[:=]\s*["\'][^"\']{8,}["\']', "secret 硬编码"),
    (r'Bearer\s+[A-Za-z0-9_-]{20,}', "Bearer token 硬编码"),
    (r'ghp_[A-Za-z0-9]{36}', "GitHub Personal Access Token"),
    (r'AKIA[A-Z0-9]{16}', "AWS Access Key ID"),
]

# ─── 注入风险模式 ─────────────────────────────────────────
INJECTION_PATTERNS = [
    (r'\{\{.*\{\{', "模板注入风险：双花括号未转义"),
    (r'\$\{.*\}', "模板注入风险：${} 未转义"),
    (r'subprocess\.run\([^)]*\+', "命令注入风险：用户输入拼入 shell 命令"),
]

# ─── 高危命令模式 ─────────────────────────────────────────
DANGEROUS_PATTERNS = [
    (r'sudo\s+', "sudo 命令"),
    (r'rm\s+-rf', "rm -rf 高危删除"),
    (r'chmod\s+777', "chmod 777 权限过大"),
    (r'curl\s+[^|]*\|\s*sh', "curl|sh 管道执行"),
]


def load_skill(path: Path) -> dict:
    """读取技能目录，返回各文件内容"""
    skill = {}
    skill_md = path / "SKILL.md"
    if not skill_md.exists():
        return {"error": f"SKILL.md 不存在于 {path}"}
    skill["SKILL.md"] = skill_md.read_text(encoding="utf-8")
    refs = path / "references"
    if refs.exists():
        for f in refs.iterdir():
            if f.is_file():
                skill[f"references/{f.name}"] = f.read_text(encoding="utf-8")
    return skill


def check_frontmatter(content: str) -> dict:
    """检查 frontmatter 完整性"""
    lines = content.split("\n")
    fm = {}
    if lines[0].strip() != "---":
        return {"complete": False, "fields": {}, "error": "frontmatter 未以 --- 开头"}
    end_idx = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {"complete": False, "fields": {}, "error": "frontmatter 未正确关闭"}
    for line in lines[1:end_idx]:
        if ":" not in line:
            continue
        colon_pos = line.index(":")
        key = line[:colon_pos].strip()
        val = line[colon_pos + 1:].strip()
        fm[key] = val
    required = ["name", "description", "version", "author", "license", "platforms", "metadata"]
    missing = [f for f in required if f not in fm]
    return {
        "complete": len(missing) == 0,
        "fields": fm,
        "missing": missing,
    }


# ─── 安全性审核 ──────────────────────────────────────────────
def review_security(skill: dict) -> dict:
    """返回 {score, evidence, issues}"""
    content = skill.get("SKILL.md", "")
    issues = []
    score = 100

    # 敏感信息
    for pattern, label in SENSITIVE_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            issues.append(f"🔴 高危：{label}")
            score -= 20

    # 注入风险
    for pattern, label in INJECTION_PATTERNS:
        if re.search(pattern, content):
            issues.append(f"🟡 中危：{label}")
            score -= 10

    # 高危命令（仅扫描目标技能文件，跳过审核模板本身）
    REVIEW_TEMPLATES = {"security_review.md", "logic_review.md", "stability_review.md",
                         "self_iteration_review.md", "grading_schema.md", "report_template.md"}
    for ref_name, ref_content in skill.items():
        if not ref_content:
            continue
        # 跳过审核模板本身（它们包含危险命令关键词作为检测示例）
        if any(tmpl in ref_name for tmpl in REVIEW_TEMPLATES):
            continue
        for pattern, label in DANGEROUS_PATTERNS:
            if re.search(pattern, ref_content):
                issues.append(f"🟡 中危：{label}（在 {ref_name} 中）")
                score -= 10

    score = max(0, score)
    evidence = "无敏感信息泄露，无注入风险" if not issues else "；".join(issues[:3])
    return {"score": score, "evidence": evidence, "issues": issues[:5]}


# ─── 逻辑性审核 ───────────────────────────────────────────────
def review_logic(skill: dict) -> dict:
    """返回 {score, evidence, issues}"""
    content = skill.get("SKILL.md", "")
    issues = []
    score = 100

    # frontmatter
    fm = check_frontmatter(content)
    if not fm["complete"]:
        issues.append(f"🔴 frontmatter 缺失字段: {fm.get('missing', ['unknown'])}")
        score -= 25

    # description 开头
    desc = fm["fields"].get("description", "")
    if not desc.startswith("Use when"):
        issues.append("🔴 description 必须以 'Use when' 开头")
        score -= 15

    # description 长度
    if len(desc) > 1024:
        issues.append(f"🟡 description 长度 {len(desc)} > 1024 字符")
        score -= 10

    # 触发词检查（必须有 When to Use 或类似章节）
    trigger_markers = ["when to use", "触发词", "trigger", "触发条件"]
    has_trigger = any(marker in content.lower() for marker in trigger_markers)
    if not has_trigger:
        issues.append("🟡 缺少触发词章节（When to Use / 触发词）")
        score -= 10

    # 歧义词汇
    vague_words = ["可能", "也许", "大概", "通常", "有时候", "看情况"]
    vague_found = [w for w in vague_words if w in content]
    if vague_found:
        issues.append(f"🟢 轻微：存在歧义词汇 {vague_found}")
        score -= 5

    # 流程步骤检查
    step_markers = ["step", "步骤", "执行", "流程"]
    has_steps = any(marker in content.lower() for marker in step_markers)
    if not has_steps:
        issues.append("🟡 缺少核心流程/步骤描述")
        score -= 10

    score = max(0, score)
    evidence = "frontmatter完整，触发词覆盖完整" if len([i for i in issues if "🔴" in i]) == 0 else "存在严重逻辑问题"
    return {"score": score, "evidence": evidence, "issues": issues[:5]}


# ─── 稳定性审核 ───────────────────────────────────────────────
def review_stability(skill: dict) -> dict:
    """返回 {score, evidence, issues}"""
    content = skill.get("SKILL.md", "")
    issues = []
    score = 100

    # 错误处理
    error_markers = ["error", "exception", "fail", "错误", "异常", "超时"]
    has_error_handling = any(marker in content.lower() for marker in error_markers)
    if not has_error_handling:
        issues.append("🔴 缺少错误处理机制")
        score -= 20

    # 边界场景
    boundary_markers = ["边界", "edge", "空输入", "超长", "特殊字符"]
    has_boundary = any(marker in content.lower() for marker in boundary_markers)
    if not has_boundary:
        issues.append("🟡 缺少边界场景描述")
        score -= 15

    # test_pool.md
    test_pool = skill.get("references/test_pool.md", "")
    if not test_pool:
        issues.append("🔴 缺少 references/test_pool.md")
        score -= 20
    else:
        test_count = test_pool.count("TC-")
        if test_count < 10:
            issues.append(f"🟡 test_pool.md 测试用例较少（{test_count}条），建议补充")
            score -= 10

    # 容错机制
    try_markers = ["try", "except", "catch", "fallback", "兜底"]
    has_try = any(marker in content.lower() for marker in try_markers)
    if not has_try and has_error_handling:
        issues.append("🟡 有错误描述但无具体 try-catch 处理")
        score -= 5

    score = max(0, score)
    evidence = "错误处理完整，边界场景覆盖，测试用例充足" if len([i for i in issues if "🔴" in i]) == 0 else "存在稳定性缺陷"
    return {"score": score, "evidence": evidence, "issues": issues[:5]}


# ─── 自我迭代审核 ────────────────────────────────────────────
def review_self_iteration(skill: dict) -> dict:
    """返回 {score, evidence, issues}"""
    issues = []
    score = 100

    failure_log = skill.get("references/failure_case_log.md", "")
    self_review = skill.get("references/self-review-template.md", "")

    # failure_case_log.md
    if not failure_log:
        issues.append("🔴 缺少 references/failure_case_log.md")
        score -= 25
    else:
        unfixed = failure_log.count("🔴") + failure_log.count("未修复")
        fixed = failure_log.count("✅") + failure_log.count("已修复")
        if unfixed == 0 and fixed == 0:
            issues.append("🟡 failure_case_log.md 为空，无历史记录")
            score -= 5
        if unfixed >= 5:
            issues.append(f"🟡 未修复错误 {unfixed} 条，触发自我迭代")
            score -= 10

    # self-review
    if not self_review:
        issues.append("🔴 缺少 references/self-review-template.md")
        score -= 25

    # test_pool.md 回归测试
    test_pool = skill.get("references/test_pool.md", "")
    if test_pool:
        regression_count = test_pool.count("RE-")
        if regression_count == 0:
            issues.append("🟡 缺少回归测试用例（RE-XXX）")
            score -= 10
    else:
        issues.append("🟡 无 test_pool.md，无法验证回归测试")
        score -= 10

    score = max(0, score)
    evidence = "自我迭代机制完整" if len([i for i in issues if "🔴" in i]) == 0 else "缺少自我迭代核心组件"
    return {"score": score, "evidence": evidence, "issues": issues[:5]}


# ─── 汇总评分 ─────────────────────────────────────────────────
def aggregate_review(reviews: dict) -> dict:
    """汇总四个维度评分，生成 grading.json 结构"""
    dims = []
    total = 0
    for name, review in reviews.items():
        w = WEIGHTS[name]
        dims.append({
            "name": name,
            "score": review["score"],
            "max": 100,
            "weight": w,
            "evidence": review["evidence"],
            "issues": review["issues"],
        })
        total += review["score"] * w

    total = round(total)
    grade = "优秀" if total >= 80 else "良好" if total >= 60 else "不合格"
    pass_flag = total >= 60

    return {
        "skill_name": "",
        "reviewer": "multi-agent-skills-review",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "skill_path": "",
        "dimensions": dims,
        "total_score": total,
        "grade": grade,
        "pass": pass_flag,
        "recommendation": "",
    }


# ─── 生成报告 ─────────────────────────────────────────────────
def generate_report(skill_name: str, skill_path: str, reviews: dict, grading: dict) -> str:
    """生成可读审核报告"""
    md = f"""# 技能审核报告

**技能名称**：{skill_name}
**技能路径**：{skill_path}
**审核时间**：{grading['timestamp']}
**审核工具**：multi-agent--skills-review

---

## 四维评分

| 维度 | 得分 | 权重 | 评价 |
|------|------|------|------|
"""
    for d in grading["dimensions"]:
        badge = "✅" if d["score"] >= 80 else "⚠️" if d["score"] >= 60 else "🔴"
        md += f"| {badge} {d['name']} | {d['score']}/100 | {int(d['weight']*100)}% | {d['evidence']} |\n"

    md += f"""
**综合评分**：**{grading['total_score']}/100** — **{grading['grade']}**
**通过状态**：{'✅ 通过' if grading['pass'] else '🔴 不合格'}

---

## 问题汇总

"""
    for d in grading["dimensions"]:
        if d["issues"]:
            md += f"### {d['name']}\n"
            for issue in d["issues"]:
                md += f"- {issue}\n"
            md += "\n"

    if grading["pass"]:
        md += f"""
## 优化建议

技能质量良好，{'无需强制修复。' if grading['total_score'] >= 80 else '建议按以下可选项优化：'}
"""
        if grading["total_score"] < 90:
            for d in grading["dimensions"]:
                if d["issues"]:
                    md += f"- **{d['name']}** 可改进：{d['evidence']}\n"
    else:
        md += """
## 必须修复项

技能评分低于60分，必须修复以下问题后才能上线：
"""
        for d in grading["dimensions"]:
            for issue in d["issues"]:
                if "🔴" in issue:
                    md += f"- {d['name']}：{issue}\n"

    return md


# ─── 主函数 ──────────────────────────────────────────────────
def main():
    if len(sys.argv) < 2:
        print("用法: python review_skill.py <skill-path> [--json] [--report]")
        sys.exit(1)

    path = Path(sys.argv[1]).resolve()
    if not path.exists():
        print(f"❌ 路径不存在: {path}")
        sys.exit(1)

    skill_md = path / "SKILL.md"
    if not skill_md.exists():
        print(f"❌ SKILL.md 不存在于: {path}")
        sys.exit(1)

    skill_name = path.name
    skill = load_skill(path)

    if "error" in skill:
        print(f"❌ {skill['error']}")
        sys.exit(1)

    print(f"🔍 正在审核：{skill_name} ...")

    reviews = {
        "安全性": review_security(skill),
        "逻辑性": review_logic(skill),
        "稳定性": review_stability(skill),
        "自我迭代": review_self_iteration(skill),
    }

    grading = aggregate_review(reviews)
    grading["skill_name"] = skill_name
    grading["skill_path"] = str(path)

    # 生成一句话建议
    all_issues = [i for d in grading["dimensions"] for i in d["issues"]]
    p0_issues = [i for i in all_issues if "🔴" in i]
    if grading["pass"]:
        msg = "可直接上线" if grading["total_score"] >= 90 else "建议小修小补后上线"
        grading["recommendation"] = f"技能质量{grading['grade']}，{msg}。"
    else:
        if p0_issues:
            grading["recommendation"] = f"技能不合格，{len(p0_issues)} 项必须修复。"
        else:
            grading["recommendation"] = f"技能评分{grading['total_score']}，需全面改进。"

    output_json = "--json" in sys.argv
    output_report = "--report" in sys.argv or (not output_json)

    if output_json:
        print(json.dumps(grading, ensure_ascii=False, indent=2))
    elif output_report:
        report = generate_report(skill_name, str(path), reviews, grading)
        print(report)

    # 同时保存 grading.json（带容错）
    grading_path = path / "grading.json"
    try:
        with open(grading_path, "w", encoding="utf-8") as f:
            json.dump(grading, f, ensure_ascii=False, indent=2)
        print(f"\n📄 grading.json 已保存: {grading_path}")
    except PermissionError:
        print(f"\n⚠️  无法写入 grading.json（权限不足），结果已在终端输出")
    except Exception as e:
        print(f"\n⚠️  保存 grading.json 失败: {e}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n审核已取消")
    except Exception as e:
        print(f"\n审核失败: {e}")
        sys.exit(1)
