"""Structured study artifacts. Check provenance constraints, not scientific truth."""
from datetime import date
import re

TITLES = {"survey": "文献调研", "reading": "精读", "idea": "候选想法", "overlap": "贡献对照"}
# One field map drives validation, the input guide, and Markdown rendering.
FIELDS = {
    "survey": {"scope": "检索范围和筛选条件", "gaps": "漏查风险"},
    "reading": {"title": "篇名", "source": "来源", "version": "版本",
                "access": "阅读范围", "method": "方法重建或缺失信息"},
    "idea": {"origin": "观察及出处", "value": "能改变的判断", "hypothesis": "待检验假设",
             "rival": "竞争解释", "prediction": "可区分的预测", "test": "最小验证与对照",
             "falsifier": "推翻或收缩条件", "budget": "资源与停止条件"},
    "overlap": {"scope": "查新范围与日期", "position": "可辩护的表述"},
}
TABLES = {
    "survey": {
        "queries": {"date": "日期", "source": "检索渠道", "query": "检索式", "outcome": "实际结果或阻碍"},
        "papers": {"title": "篇名", "source": "文献标识或原文", "decision": "筛选", "reason": "理由及相关性"},
    },
    "reading": {"evidence": {"at": "原文位置", "level": "来源层级", "claim": "作者主张",
                             "observation": "实际观察", "limit": "尚不支持的推断"}},
    "idea": {},
    "overlap": {"comparisons": {"claim": "我方具体贡献", "paper": "精读卡 ID", "at": "原文位置",
                                "shared": "共有内容", "delta": "差异或缺口", "verdict": "对照判断",
                                "action": "改写或验证"}},
}
CODES = {
    "access": ("metadata", "abstract", "excerpt", "full"),
    "level": ("metadata", "abstract", "body"),
    "decision": ("keep", "exclude", "pending"),
    "verdict": ("same", "partial", "different", "unknown"),
}
LABELS = {
    "metadata": "题录", "abstract": "摘要", "excerpt": "节选", "full": "全文", "body": "正文",
    "keep": "纳入", "exclude": "排除", "pending": "待核",
    "same": "已覆盖", "partial": "部分重合", "different": "存在差异", "unknown": "证据不足",
}


def template(module):
    def example(fields):
        return {k: " | ".join(CODES[k]) if k in CODES else label for k, label in fields.items()}
    data = example(FIELDS[module])
    data.update({k: [example(v)] for k, v in TABLES[module].items()})
    return dict(question="要解决的问题", finding="当前判断及边界", next_step="下一步", data=data)


def _fields(obj, expected):
    if not isinstance(obj, dict) or obj.keys() != expected.keys():
        raise ValueError("Expected fields: " + ", ".join(expected))
    for key, value in obj.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing text for {key}")
        if key in CODES and value not in CODES[key]:
            raise ValueError(f"{key}: choose one of {CODES[key]}")


def _identity(source):
    """Flag duplicate identifiers without merging different versions automatically."""
    source = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", source.strip(), flags=re.I)
    if source.lower().startswith("10."):
        return source.casefold()
    arxiv = re.fullmatch(r"(?:https?://arxiv\.org/(?:abs|pdf)/|arxiv:\s*)"
                         r"(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?", source, re.I)
    return "arxiv:" + arxiv[1] if arxiv else source


def validate(card, depends, read):
    module, data = card["type"], card["data"]
    tables = TABLES[module]
    if not isinstance(data, dict):
        raise ValueError("data must be an object")
    _fields({k: v for k, v in data.items() if k not in tables}, FIELDS[module])
    for table, fields in tables.items():
        rows = data.get(table)
        if not isinstance(rows, list) or (not rows and table != "papers"):
            raise ValueError(f"Invalid or missing {table}")
        for row in rows:
            _fields(row, fields)
    if module == "survey":
        for query in data["queries"]:
            date.fromisoformat(query["date"])
        seen = set()
        for paper in data["papers"]:
            canonical = _identity(paper["source"])
            if canonical in seen:
                raise ValueError(f"Repeated source {canonical}. Reconcile versions in one entry.")
            seen.add(canonical)
    if module == "reading":
        allowed = {"metadata": {"metadata"}, "abstract": {"metadata", "abstract"}}
        for row in data["evidence"]:
            if row["level"] not in allowed.get(data["access"], CODES["level"]):
                raise ValueError("Evidence exceeds the recorded reading access")
    if module == "overlap":
        for row in data["comparisons"]:
            key = row["paper"]
            if key == "?" and row["verdict"] == "unknown":
                continue
            if key not in depends:
                raise ValueError(f"Bind a version of reading card {key} in depends")
            source = read(key, depends[key]).get("card", {})
            if source.get("type") != "reading":
                raise ValueError(f"{key} must be a reading card")
            matches = [e for e in source["data"]["evidence"] if e["at"] == row["at"]]
            if not matches:
                raise ValueError(f"Unrecorded evidence location in {key}: {row['at']}")
            if row["verdict"] != "unknown" and not any(e["level"] == "body" for e in matches):
                raise ValueError("Only unknown is allowed without located body evidence")


def report(note, read_version):
    card = note.get("card")
    if not card:
        raise ValueError("This note is not a study card")
    module, data = card["type"], card["data"]
    lines = [f"# {TITLES[module]} · {note['id']} v{note['rev']}", ""]
    if note["review"]:
        lines += ["> **待复核，以下是先前判断。** " + "、".join(note["review"]), ""]
    lines += [f"**{note['question']}**", "", note["finding"], ""]
    for field, label in FIELDS[module].items():
        value = LABELS[data[field]] if field in CODES else data[field]
        lines.append(f"- **{label}** {value}")
    for name, columns in TABLES[module].items():
        if not data[name]:
            lines.extend(["", "本轮未登记候选文献。"])
            continue
        lines += ["", "| " + " | ".join(columns.values()) + " |", "|" + "---|" * len(columns)]
        for row in data[name]:
            cells = [LABELS[row[k]] if k in CODES else row[k].replace("|", r"\|").replace("\n", " ")
                     for k in columns]
            lines.append("| " + " | ".join(cells) + " |")
    if module == "overlap":
        sources = dict.fromkeys(row["paper"] for row in data["comparisons"] if row["paper"] != "?")
        if sources:
            lines += ["", "### 对照所用原文", ""]
        for key in sources:
            rev = note["depends"][key]
            paper = read_version(key, rev)["card"]["data"]
            lines.append(f"- {key} v{rev} · {paper['title']} · {paper['version']} · "
                         f"{LABELS[paper['access']]} · {paper['source']}")
    for label, field in (("判断依据", "reason"), ("返回位置", "location"), ("下一步", "next_step")):
        if note[field]:
            lines += ["", f"**{label}** {note[field]}"]
    if note["depends"]:
        lines += ["", "关联版本 " + "、".join(f"{k} v{v}" for k, v in note["depends"].items())]
    return "\n".join(lines)
