"""Manifest checks and paired, exact-label benchmark diagnostics."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import re
import unicodedata

ANCHORS = {"benchmark": ("construct", "unit", "gold", "metric", "quotas", "sampling", "rubric")}
TITLES = {"benchmark": "基准构建"}
FIELDS = {"benchmark": {"construct": "要测的能力与适用范围", "blindspot": "已有评测盲区及证据",
                         "unit": "独立单位及实体隔离方式", "sampling": "来源、抽样与难度校准",
                         "rights": "使用权限与发布限制", "gold": "参考来源", "rubric": "标注规则与争议裁决",
                         "baselines": "基线与公平预算", "metric": "计分规则与汇总权重",
                         "manifest": "已绑定的清单 CSV，规划中填 ?"}}
TABLES = {"benchmark": {"quotas": {"split": "划分", "stratum": "层", "minimum": "最少不同实体数"}}}
CODES = {"gold": ("provided", "annotated", "proxy")}
LABELS = {"provided": "已有参考", "annotated": "人工标注", "proxy": "代理参考"}


def rows(root, path, required, expected=None):
    from memory import Conflict, fingerprint
    before = fingerprint(root, path)
    if expected is not None and before != expected:
        raise Conflict("Manifest changed")
    with (root/path).open(encoding="utf-8-sig", newline="") as stream:
        try:
            reader = csv.DictReader(stream, strict=True)
            fields = reader.fieldnames or []
            if len(fields) != len(set(fields)) or not required <= set(fields):
                raise ValueError(f"Check unique CSV columns, require {sorted(required)}")
            result = []
            for row in reader:
                if None in row or None in row.values():
                    raise ValueError(f"Malformed CSV line {reader.line_num}")
                item = {k: v.strip() for k, v in row.items()}
                if any(item[k] in {"", "?", "-"} for k in required - {"reference", "a", "b", "resolution"}):
                    raise ValueError(f"Missing required value on line {reader.line_num}")
                result.append(item)
        except csv.Error as exc:
            raise ValueError(f"Malformed CSV: {exc}") from exc
    if not result:
        raise ValueError("Empty CSV")
    if fingerprint(root, path) != before:
        raise Conflict("CSV changed during inspection")
    return result, before


def validate(data, files):
    if data["manifest"] != "?" and data["manifest"] not in files:
        raise ValueError("Bind the manifest fingerprint")
    seen = set()
    for r in data["quotas"]:
        key = r["split"], r["stratum"]
        if (key in seen or any(s != s.strip() for s in key)
                or not re.fullmatch(r"[1-9][0-9]{0,10}", r["minimum"])):
            raise ValueError("Specify unique split/stratum pairs and positive entity minima")
        seen.add(key)


def scores(root, path, samples, split):
    """Use the manifest as denominator. An absent prediction must never improve a ranking."""
    selected = {r["id"]: r for r in samples if r["split"] == split}
    if not selected:
        raise ValueError("Unknown evaluation split")
    records, sha = rows(root, path, {"id", "system", "prediction"})
    systems = defaultdict(dict)
    for row in records:
        key = row["id"]
        outputs = systems[row["system"]]
        if key not in selected or key in outputs:
            raise ValueError("Extra or repeated prediction ID: " + key)
        outputs[key] = row["prediction"]
    if len(systems) < 2 or not all(s.keys() == selected.keys() for s in systems.values()):
        raise ValueError("Require at least two systems with exactly one prediction per evaluation ID")
    counts = Counter(r["stratum"] for r in selected.values())
    micro, macro, details = {}, {}, []
    for system, pred in systems.items():
        hits = Counter(r["stratum"] for k, r in selected.items() if pred[k] == r["reference"])
        by_layer = {k: Fraction(hits[k], n) for k, n in counts.items()}
        micro[system] = Fraction(sum(hits.values()), len(selected))
        macro[system] = sum(by_layer.values()) / len(counts)
        details.append(dict(system=system, micro=float(micro[system]), macro=float(macro[system]),
                            strata=[dict(stratum=k, hits=hits[k], count=n) for k, n in counts.items()]))
    def best(values):
        top = max(values.values())
        return sorted(k for k, v in values.items() if v == top)
    return dict(split=split, predictions={path: sha}, results=details, micro_best=best(micro), macro_best=best(macro),
                leaders_changed=best(micro) != best(macro),
                scope="逐行标签精确匹配与各层等权，仅作描述。实体相关性、显著性和真实场景权重另核。")


def inspect(root, note, predictions=None, split="test"):
    data = note["card"]["data"]
    path = data["manifest"]
    if path == "?":
        return dict(blockers=[dict(code="no_manifest")], next="prepare_manifest")
    required = {"id", "entity", "content", "split", "stratum", "reference", "source"}
    if data["gold"] == "annotated":
        required.update({"a", "b", "resolution"})
    samples, sha = rows(root, path, required, note["files"][path])
    keys, entities, buckets = set(), defaultdict(set), defaultdict(list)
    issues, contested, blank = [], [], []
    pairs = matches = 0
    for r in samples:
        key = r["id"]
        if key in keys:
            raise ValueError("Duplicate sample ID " + key)
        keys.add(key)
        entities[r["split"], r["stratum"]].add(r["entity"])
        text = " ".join(unicodedata.normalize("NFKC", r["content"]).casefold().split())
        buckets["entity", r["entity"]].append(r)
        buckets["content", hashlib.sha256(text.encode()).digest()].append(r)
        if r.get("cluster") and r["cluster"] != "-":
            buckets["cluster", r["cluster"]].append(r)
        if r["reference"] in {"", "?", "-"}:
            blank.append(key)
        if data["gold"] == "annotated":
            if any(r[k] in {"", "?", "-"} for k in ("a", "b")):
                contested.append(key)
            else:
                pairs += 1
                matches += r["a"] == r["b"]
                if not r["a"] == r["b"] == r["reference"] and r["resolution"] in {"", "-", "?"}:
                    contested.append(key)
    for (kind, _), group in buckets.items():
        if len(group) < 2:
            continue
        ids = [r["id"] for r in group]
        if len({r["split"] for r in group}) > 1:
            issues.append(dict(code="leak_"+kind, ids=ids))
        elif kind == "content":
            issues.append(dict(code="duplicate_content", ids=ids))
    if blank:
        issues.append(dict(code="missing_reference", ids=blank))
    if contested:
        issues.append(dict(code="adjudicate", ids=contested))
    limits = {(r["split"], r["stratum"]): int(r["minimum"]) for r in data["quotas"]}
    coverage = []
    for cell in sorted(entities.keys() | limits.keys()):
        count = len(entities[cell])
        coverage.append(dict(split=cell[0], stratum=cell[1], entities=count, minimum=limits.get(cell)))
        if cell not in limits or count < limits[cell]:
            issues.append(dict(code="unplanned" if cell not in limits else "shortfall", **coverage[-1]))
    result = dict(samples=len(keys), manifest={path: sha}, coverage=coverage, blockers=issues,
                  agreement=dict(pairs=pairs, same=matches, rate=matches/pairs if pairs else None),
                  reference=data["gold"], next=issues[0] if issues else "verify_baselines",
                  scope="仅检查声明的实体、规范化内容和可选近重复簇。不能排除外部训练污染或认证标注独立性。")
    if predictions is not None and not issues:
        result["scores"] = scores(root, predictions, samples, split)
    return result


def validate_route(note, old, key, graph, read):
    validate(note["card"]["data"], note["files"])


def inspect_route(key, graph, read, root, predictions, split):
    return inspect(root, graph.notes[key], predictions, split)
