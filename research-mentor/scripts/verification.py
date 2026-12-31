"""Optional, replayable checks. No code or expressions from notebook records are executed."""
import re

from guidance import module

TITLES, FIELDS, TABLES = {}, {}, {}
OPTIONAL = {"plan": {"prediction": "该实验的可观察预测", "success": "成功条件", "stop": "停止条件"},
            "run": {"job_id": "带来源范围的作业标识"}}
EXTRA = {
    "plan": {"dataset": "稳定的评测划分 ID", "exposure": "设计时是否已见结果"},
    "run": {"slot": "方案中的配置或种子 ID"},
    "analysis": {"test_role": "是否检验原主预测", "integrity": "测量与实现核验",
                 "precision": "对原判据的精度", "protection": "保护条件",
                 "judgment": "按原判据判断的依据、未决项和可改变决定的比较"},
}
NUMBERS = {"at": "稿源路径或 - 表示卡内", "excerpt": "含数字的原句", "baseline": "基线 CSV",
           "candidate": "候选 CSV", "unit": "配对 ID 列", "metric": "指标列", "scale": "量纲",
           "direction": "偏好", "match": "必须相同的列，逗号分隔，无则 -", "count": "预计配对行数",
           "stat": "重算量", "expected": "原文差值或命中分数"}
RESOURCE = {"amount": "非负十进制数", "unit": "计量单位", "at": "原始依据和位置"}
ROWS = {"run": {"usage": RESOURCE},
        "plan": {"limits": RESOURCE, "cells": {"arm": "组别", "slot": "配置或种子 ID"},
                 "contrasts": {"control_arm": "参照组", "test_arm": "比较组", "slot": "配置或种子 ID",
                               "if_main": "主解释成立时的征象", "if_rival": "竞争解释成立时的征象",
                               "undecided": "分不开时怎样处理", "deliverable": "要交付的表或图及其内容"},
                 "rules": {"control_arm": "基线组", "test_arm": "候选组", "slot": "配置或种子 ID",
                           **{k: NUMBERS[k] for k in ("unit", "metric", "scale", "direction", "match", "count")},
                           "minimum": "改善下限（含等号，比例用百分点）"}},
        **{key: {"numbers": NUMBERS} for key in ("analysis", "claim", "paper", "figure", "revision")}}
CODES = {
    "search_state": ("searched", "planned", "partial", "failed", "unknown"),
    "exposure": ("fresh", "seen", "unknown"), "test_role": ("primary_test", "exploratory"),
    "integrity": ("checked", "invalid", "unchecked"), "precision": ("adequate", "limited", "unknown"),
    "protection": ("met", "violated", "unchecked", "not_applicable"),
    "scale": ("raw", "fraction"), "direction": ("higher", "lower"),
    "stat": ("change", "baseline_hits", "candidate_hits"),
}
LABELS = {"searched": "已执行", "planned": "仅计划", "fresh": "声明未见", "seen": "已见",
          "primary_test": "原主预测", "exploratory": "探索性", "checked": "已核", "invalid": "失真",
          "unchecked": "未核", "adequate": "足够", "limited": "不足", "met": "满足",
          "violated": "违反", "not_applicable": "不适用", "raw": "原单位", "fraction": "比例",
          "higher": "越大越好", "lower": "越小越好", "change": "均值差",
          "baseline_hits": "基线命中", "candidate_hits": "候选命中"}


def texts(name, data):
    if name == "claim":
        return [data["statement"], data["rewrite"]]
    if name == "analysis":
        return [data["contrast"]]
    if name == "paper":
        return [s["draft"] for s in data["sections"]]
    if name == "figure":
        return [data["caption"]]
    if name == "revision":
        return [r["reply"] for r in data["responses"]] + [
            r["excerpt"] for r in data["responses"] if r["response_state"] == "verified"]
    return []


def cells(plan):
    return [(r["arm"], r.get("slot", "-")) for r in plan.get("cells", plan["arms"])]


def validate(name, data, depends, read, files, root):
    if any(data[k].strip() in {"?", "-"} for k in OPTIONAL.get(name, {}) if k in data):
        raise ValueError("Omit unknown optional details")
    if name in ("run", "plan"):
        if "job_id" in data and data["job_id"] != data["job_id"].strip():
            raise ValueError("Use a stable job ID without padding")
        units = set()
        for row in data.get("usage" if name == "run" else "limits", []):
            unit = row["unit"]
            if (unit in units or unit.strip() != unit or unit in {"?", "-"} or row["at"].strip() in {"?", "-"}
                    or not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,9})?", row["amount"])):
                raise ValueError("Give one located, nonnegative decimal amount per exact unit")
            units.add(unit)
    if name == "plan" and "cells" in data:
        expected = cells(data)
        if len(set(expected)) != len(expected) or {a for a, _ in expected} != {r["arm"] for r in data["arms"]}:
            raise ValueError("Specify unique cells covering every planned arm")
    contrasts = data.get("contrasts", [])
    for rule in contrasts + data.get("rules", []):
        arms = {arm for arm, slot in cells(data) if slot == rule["slot"]}
        pair = {rule["control_arm"], rule["test_arm"]}
        if len(pair) != 2 or not pair <= arms:
            raise ValueError("Choose two planned arms in the same slot")
    if contrasts:
        def normalized(text):
            return " ".join(text.casefold().split())
        if normalized(data["hypothesis"]) == normalized(data["rival"]):
            raise ValueError("Name a competing explanation for this comparison")
        for row in contrasts:
            if any(v.strip() in {"?", "-"} for k, v in row.items() if k != "slot"):
                raise ValueError("Omit a contrast until the comparison is specified")
            if normalized(row["if_main"]) == normalized(row["if_rival"]):
                raise ValueError("Give distinct observations for competing explanations")
    for rule in data.get("rules", []):
        if (not re.fullmatch(r"[1-9][0-9]{0,11}", rule["count"]) or len(rule["minimum"]) > 50
                or not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", rule["minimum"])):
            raise ValueError("Supply paired count and a decimal gain threshold")
    if name == "run" and data["plan"] in depends:
        plan = read(data["plan"], depends[data["plan"]]).get("card", {})
        if plan.get("type") == "plan" and (data["arm"], data.get("slot", "-")) not in cells(plan["data"]):
            raise ValueError("Run does not match a planned arm and slot")
    for row in data.get("numbers", []):
        for field in ("baseline", "candidate"):
            if row[field] not in files:
                raise ValueError("Bind both CSV versions in files")
        if row["baseline"] == row["candidate"] or not re.fullmatch(r"[1-9]\d{0,11}", row["count"]):
            raise ValueError("Use distinct files and a positive paired row count")
        if name == "analysis":
            paths = set()
            for item in data["runs"]:
                key = item["run"]
                if key in depends:
                    run = read(key, depends[key]).get("card", {})
                    if run.get("type") == "run":
                        paths.add(run["data"]["artifact"])
            if not {row["baseline"], row["candidate"]} <= paths:
                raise ValueError("Use the analyzed run artifacts")
        at = row["at"]
        if at != "-" and at not in files:
            raise ValueError("Bind the manuscript in files")
        sources = texts(name, data) if at == "-" else [(root / at).read_text(encoding="utf-8")]
        number = row["expected"]
        pattern = r"[+-]?[0-9]+(?:\.[0-9]+)?" if row["stat"] == "change" else r"[0-9]+/[1-9][0-9]*"
        if len(number) > 50 or not re.fullmatch(pattern, number):
            raise ValueError("Use the complete printed change or hit fraction from the passage")
        token = re.compile(r"(?<![0-9./+−-])" + re.escape(number) + r"(?![0-9/]|\.\d)")
        if not any(hit and hit.end() <= match.end()
                   for text in sources for match in re.finditer(re.escape(row["excerpt"]), text)
                   for hit in [token.search(text, match.start())]):
            raise ValueError("Locate the exact passage with the complete printed number")
        if row["stat"] != "change" and row["scale"] != "fraction":
            raise ValueError("Hit counts require binary fraction data")


def replay(root, note):
    from memory import Conflict
    from paired import compare

    checks = []
    for row in note["card"]["data"].get("numbers", []):
        fields = [] if row["match"] == "-" else [c.strip() for c in row["match"].split(",")]
        entry = dict(at=row["at"], excerpt=row["excerpt"], stat=row["stat"], expected=row["expected"],
                     count=int(row["count"]), matches=False)
        try:
            delta = row["stat"] == "change"
            result = compare(root, row["baseline"], row["candidate"], row["unit"], row["metric"],
                             row["direction"], row["scale"], fields,
                             expected=row["expected"] if delta else None, hits=not delta)
            if any(note["files"][k] != v for k, v in result["files"].items()):
                raise ValueError("Source changed")
            actual = result["change_check"]["calculated"] if delta else result[row["stat"]]
            ok = result["change_check"]["matches"] if delta else actual == row["expected"]
            entry.update(calculated=actual, observed_count=result["count"], unit=result["change_unit"] if delta else "hits",
                         matches=ok and result["count"] == entry["count"])
        except (Conflict, ValueError, OSError, ArithmeticError, RuntimeError) as error:
            entry["error"] = str(error)
        checks.append(entry)
    return checks


def uncovered(name, data):
    """Conservative prompt to inspect numerical passages that have no bound recipe."""
    rows = data.get("numbers", [])
    result = []
    for text in texts(name, data):
        for value in re.findall(r"[+-]?[0-9]+(?:[./][0-9]+)?", text):
            if not any(row["expected"] == value and row["excerpt"] in text for row in rows):
                result.append(value)
    return list(dict.fromkeys(result))
