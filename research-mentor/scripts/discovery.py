"""Keep prior-art evidence, transfer hypotheses and investment judgments separate."""
from collections import defaultdict
import re
import unicodedata

KINDS = {"transfer": "evidence", "value": "decision"}
TITLES = {"transfer": "跨领域迁移", "value": "查新后的研究价值"}
FIELDS = {
    "transfer": {"paper": "来源精读卡 ID", "at": "原文位置", "domain": "来源领域",
                 "target": "目标领域与瓶颈", "mechanism": "可借的具体操作",
                 "breaks": "不能照搬的前提与失效场景", "adapt": "适配改动",
                 "backsearch": "带回目标领域的检索卡 ID，未查填 ?",
                 "baseline": "同预算朴素替代", "probe": "能区分机制的验证", "reject": "放弃条件"},
    "value": {"idea": "想法卡 ID", "overlap": "贡献对照卡 ID", "beneficiary": "谁的判断会改变",
              "baseline": "最强现有做法或解释", "threshold": "值得改变判断的门槛与依据",
              "countercase": "最强反对理由", "probe": "关键验证与对照", "positive": "若成立的行动",
              "negative": "若不成立能学到什么及行动", "budget": "增量投入、替代用途与停点",
              "verdict_next": "本轮建议"},
}
TABLES = {
    "transfer": {"mapping": {"source_role": "原领域角色", "target_role": "对应角色", "assumption": "成立条件"}},
    "value": {"residuals": {"claim": "对照卡原主张", "priority": "重要性", "treatment": "如何处理",
                            "remaining": "剩余贡献或明确撤回的内容", "why": "证据与可改变的判断"}},
}
CODES = {"priority": ("core", "secondary"),
         "treatment": ("retain", "reframe", "replicate", "withdraw", "unresolved")}
LABELS = {"core": "核心", "secondary": "次要", "retain": "保留差异", "reframe": "改问新问题",
          "replicate": "独立复核", "withdraw": "撤回", "unresolved": "待补证据"}


def validate(note, read):
    name = note["card"]["type"]
    data = note["card"]["data"]
    if note["kind"] != KINDS[name]:
        raise ValueError(f"Use kind={KINDS[name]} for {name}")

    def linked(key, expected):
        if key in note["depends"]:
            parent = read(key, note["depends"][key])
            if parent.get("card", {}).get("type") == expected:
                return parent
        raise ValueError(f"Bind {expected} {key} in depends")

    if name == "transfer":
        source = linked(data["paper"], "reading")["card"]["data"]
        if not any(row["at"] == data["at"] and row["level"] == "body" for row in source["evidence"]):
            raise ValueError("A transfer needs a located method from body evidence. Keep leads in survey.")
        if data["backsearch"] != "?":
            linked(data["backsearch"], "survey")
        return

    idea = linked(data["idea"], "idea")
    overlap = linked(data["overlap"], "overlap")
    compared = {k for k, rev in overlap["depends"].items()
                if read(k, rev).get("card", {}).get("type") == "idea"}
    if compared and idea["id"] not in compared:
        raise ValueError("The comparison concerns a different idea")
    statuses = defaultdict(set)
    for row in overlap["card"]["data"]["comparisons"]:
        statuses[row["claim"].strip()].add(row["verdict"])
    rows = data["residuals"]
    if len(rows) != len(statuses) or {r["claim"].strip() for r in rows} != set(statuses):
        raise ValueError("Cover each distinct comparison claim exactly once")
    if not any(r["priority"] == "core" for r in rows):
        raise ValueError("Identify the core claim")
    for row in rows:
        evidence = statuses[row["claim"].strip()]
        if row["treatment"] == "retain" and ("same" in evidence or evidence == {"unknown"}):
            raise ValueError("Cannot retain a covered or unverified contribution. Reframe or investigate.")
    if data["positive"].strip() == data["negative"].strip():
        raise ValueError("Specify what changes between outcomes")
    if data["verdict_next"] == "continue":
        core = [r for r in rows if r["priority"] == "core"]
        if not any(r["treatment"] in {"retain", "replicate"}
                   and statuses[r["claim"].strip()] != {"unknown"} for r in core):
            raise ValueError("No supported core remains. Recheck the new question or use a pilot.")
        if any("unknown" in statuses[r["claim"].strip()] for r in core if r["treatment"] == "retain"):
            raise ValueError("Resolve unknown core comparisons before recommending full investment")


def assess(key, read, check):
    """Group by claim, preserving paper identity, unknowns and cited locations."""
    note = read(key)
    name = note.get("card", {}).get("type")
    if name not in {"value", "overlap"}:
        raise ValueError("Use an overlap or value ID")
    flags = check(note)
    if flags:
        return dict(id=key, rev=note["rev"], review=flags, claims=[], decision=None)
    value = note["card"]["data"] if name == "value" else None
    residuals = {r["claim"].strip(): r for r in value["residuals"]} if value else {}
    comparison = read(value["overlap"], note["depends"][value["overlap"]]) if value else note
    data = comparison["card"]["data"]
    groups = defaultdict(list)
    covered = defaultdict(set)
    for row in data["comparisons"]:
        claim, paper = row["claim"].strip(), row["paper"]
        entry = dict(row)
        if paper != "?":
            rev = comparison["depends"][paper]
            source = read(paper, rev)["card"]["data"]
            entry.update(rev=rev, title=source["title"], source=source["source"], version=source["version"])
            if row["verdict"] == "same":
                covered[paper].add(claim)
        groups[claim].append(entry)

    claims = []
    for claim, rows in groups.items():
        states = {r["verdict"] for r in rows}
        strongest = next(v for v in ("same", "partial", "different", "unknown") if v in states)
        claims.append(dict(claim=claim, strongest=strongest, pending="unknown" in states,
                           comparisons=rows, residual=residuals.get(claim)))
    core = {k for k, r in residuals.items() if r["priority"] == "core"} or set(groups)
    matches = sorted(p for p, cs in covered.items() if core <= cs)
    union = set().union(*covered.values())
    if matches:
        risk = "单篇覆盖所列核心项，优先核查组合与适用条件"
    elif core <= union:
        risk = "多篇分别覆盖，组合本身仍待核对"
    elif core & union:
        risk = "部分核心项已覆盖，需收缩主张"
    elif any(c["strongest"] == "partial" and c["claim"] in core for c in claims):
        risk = "核心有交集，需验证剩余差异"
    else:
        risk = "所列来源尚未确认核心重合，不能据此推断首创"
    return dict(id=key, rev=note["rev"], review=[], scope=data["scope"], claims=claims, risk=risk,
                position=data["position"], finding=note["finding"], next_step=note["next_step"],
                compared_claims=sorted(core), single_paper_matches=matches,
                pending=[c["claim"] for c in claims if c["pending"]],
                decision={k: value[k] for k in FIELDS["value"]} if value else None,
                limit="按已登记的逐项判断汇总。单篇覆盖各项仍须核组合关系。未见覆盖不能证明首创。")


def normalize(text):
    return re.sub(r"[\s\-‐‑–—_]+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def scout(notes, check, payload, identity):
    """Independent lexical rankings for each query. Never substitute similarity for verification."""
    def valid(s):
        return isinstance(s, str) and bool(normalize(s))

    if not isinstance(payload, dict) or set(payload) - {"queries", "candidates", "limit"}:
        raise ValueError("Supply queries, optional candidates and limit")
    queries, extra, limit = payload.get("queries"), payload.get("candidates", []), payload.get("limit", 5)
    if not isinstance(queries, list) or not queries or not isinstance(extra, list) or type(limit) != int or limit < 1:
        raise ValueError("Use a nonempty queries list, candidates list and positive integer limit")
    corpus, excluded = [], []
    for key, note in notes.items():
        if note.get("card", {}).get("type") != "reading":
            continue
        if check(note):
            excluded.append(key)
            continue
        data = note["card"]["data"]
        snippets = [data["method"]] + [e[k] for e in data["evidence"] for k in ("claim", "observation")]
        corpus.append(dict(id=key, rev=note["rev"], title=data["title"], source=data["source"],
                           access=data["access"], snippet="\n".join(snippets)))
    for item in extra:
        if not isinstance(item, dict) or set(item) != {"title", "source", "snippet"} or not all(map(valid, item.values())):
            raise ValueError("Each candidate needs title, source and snippet")
        corpus.append(dict(item, id=None, access="unverified"))
    texts = [normalize(row["title"] + "\n" + row["snippet"]) for row in corpus]
    results = []
    for query in queries:
        if (not isinstance(query, dict) or set(query) != {"route", "domain", "terms"}
                or query["route"] not in ("direct", "analog", "return", "challenge") or not valid(query["domain"])):
            raise ValueError("Each query needs route (direct/analog/return/challenge), domain and terms")
        terms = query["terms"]
        if (not isinstance(terms, list) or not terms or
                not all(isinstance(g, list) and g and all(map(valid, g)) for g in terms)):
            raise ValueError("Use a list of nonempty synonym lists")
        patterns = [[(word, re.compile(r"(?<![a-z0-9])" + re.escape(normalize(word)) + r"(?![a-z0-9])"))
                     for word in group] for group in terms]
        hits = []
        for record, text in zip(corpus, texts):
            matched = [[w for w, pattern in group if pattern.search(text)] for group in patterns]
            if any(matched):
                hits.append(dict(record, matched=matched, matched_groups=sum(map(bool, matched))))
        hits.sort(key=lambda r: -r["matched_groups"])
        unique = {}
        for hit in hits:
            source = identity(hit["source"])
            if source in unique:
                unique[source]["also_found"].append(dict(id=hit["id"], source=hit["source"]))
            else:
                unique[source] = dict(hit, also_found=[])
        results.append(dict(**query, total=len(unique), complete=sum(h["matched_groups"] == len(terms)
                            for h in unique.values()), hits=list(unique.values())[:limit]))
    return dict(results=results, excluded=excluded, scope="仅检索有效精读记录及输入候选。词组命中用于排阅读顺序，不作创新性或价值结论。")
