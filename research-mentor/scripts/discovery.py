"""Keep prior-art evidence, transfer hypotheses and investment judgments separate."""
from collections import defaultdict
import re
import unicodedata

KINDS = {"transfer": "evidence", "value": "decision"}
QUERY_FIELDS = {"search_route": "检索路线", "search_domain": "实际检索方向"}
OPTIONAL = {"transfer": {"return_domain": "回查的目标方向，与检索行使用同一方向名"},
            "value": {"value_goal": "本轮投入服务的成果", "inconclusive": "分不开或精度不足时的行动"}}
METHOD = {"at": "正文位置", "domain": "来源方向", "purpose": "用途和可检索的关系",
          "unit": "对象、观测与匹配单位", "operation": "原文操作和输出口径",
          "assumptions": "成立前提", "limits": "限制和未说明处"}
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
CODES = {"priority": ("core", "secondary"), "search_route": ("direct", "analog", "return", "challenge"),
         "value_goal": ("method", "replication", "diagnostic", "finding", "other"),
         "treatment": ("retain", "reframe", "replicate", "withdraw", "unresolved")}
LABELS = {"direct": "本域", "analog": "类比", "return": "回查", "challenge": "反证",
          "method": "新方法", "replication": "复核", "diagnostic": "诊断", "finding": "实证发现", "other": "其他",
          "core": "核心", "secondary": "次要", "retain": "保留差异", "reframe": "改问新问题",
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
        if "return_domain" in data and normalize(data["return_domain"]) in {"", "?"}:
            raise ValueError("Supply the target field for the return search")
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
        if data.get("value_goal") == "method" and not any(r["treatment"] == "retain" for r in core):
            raise ValueError("Replication alone cannot support continued investment in a new method")
        if not any(r["treatment"] in {"retain", "replicate"}
                   and statuses[r["claim"].strip()] != {"unknown"} for r in core):
            raise ValueError("No supported core remains. Recheck the new question or use a pilot.")
        if any("unknown" in statuses[r["claim"].strip()] for r in core if r["treatment"] == "retain"):
            raise ValueError("Resolve unknown core comparisons before recommending full investment")


def comparison_sources(data, parents):
    """Check judgments at the cited edition. Shared identifiers alone never prove coverage."""
    from cards import source_identity

    missing = {"?", "-", "未知", "待核", "unknown", "n/a"}
    editions = {}
    sources = defaultdict(list)
    for key in sorted({r["paper"] for r in data["comparisons"]} - {"?"}):
        reading = parents[key]["card"]["data"]
        source, version = reading["source"].strip(), reading["version"].strip()
        editions[key] = (key,)
        if source.casefold() in missing:
            continue
        sources[source_identity(source)].append(key)
        if version.casefold() not in missing:
            editions[key] = (source_identity(source, keep_version=True), version)

    groups = defaultdict(list)
    for row in data["comparisons"]:
        if row["paper"] != "?" and row["verdict"] != "unknown":
            groups[row["claim"].strip(), editions[row["paper"]]].append(row)
    result = []
    for (claim, _), rows in groups.items():
        by_location = defaultdict(set)
        for row in rows:
            by_location[row["at"].strip()].add(row["verdict"])
        if any(len(states) > 1 for states in by_location.values()) or (
                {"same", "different"} <= {r["verdict"] for r in rows}):
            papers = sorted({row["paper"] for row in rows})
            result.append(dict(claim=claim, paper=papers[0], papers=papers, locations=[
                dict(at=at, verdicts=sorted(states)) for at, states in by_location.items()]))
    return result, [ids for ids in sources.values() if len(ids) > 1]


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
    readings = {k: read(k, comparison["depends"][k])
                for k in {r["paper"] for r in data["comparisons"]} - {"?"}}
    disputed, shared = comparison_sources(data, readings)
    uncertain = {(c["claim"], k) for c in disputed for k in c["papers"]}
    groups = defaultdict(list)
    covered = defaultdict(set)
    for row in data["comparisons"]:
        claim, paper = row["claim"].strip(), row["paper"]
        entry = dict(row)
        if paper != "?":
            rev = comparison["depends"][paper]
            source = readings[paper]["card"]["data"]
            entry.update(rev=rev, title=source["title"], source=source["source"], version=source["version"])
            if (claim, paper) in uncertain:
                entry["conflict"] = True
            elif row["verdict"] == "same":
                covered[paper].add(claim)
        groups[claim].append(entry)

    claims = []
    for claim, rows in groups.items():
        states = {"unknown" if r.get("conflict") else r["verdict"] for r in rows}
        strongest = next(v for v in ("same", "partial", "different", "unknown") if v in states)
        claims.append(dict(claim=claim, strongest=strongest, pending="unknown" in states,
                           comparisons=rows, residual=residuals.get(claim)))
    core = {k for k, r in residuals.items() if r["priority"] == "core"} or set(groups)
    matches = sorted(p for p, cs in covered.items() if core <= cs)
    union = set().union(*covered.values())
    if any(c["claim"] in core for c in disputed):
        risk = "同版原文对同一核心主张的判断冲突，先核条件和位置。其他来源单独列出。"
    elif matches:
        risk = "单篇覆盖所列核心项，优先核查组合与适用条件"
    elif any(core <= {c for k in ids for c in covered.get(k, ())} for ids in shared):
        risk = "同源精读记录合计覆盖核心项，先核版本及组合是否在同一原文中成立"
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
                conflicts=disputed, shared_sources=shared,
                decision={k: value[k] for k in (*FIELDS["value"], *OPTIONAL["value"]) if k in value}
                if value and not disputed else None,
                limit="按已登记的逐项判断汇总。单篇覆盖各项仍须核组合关系。未见覆盖不能证明首创。")


def normalize(text):
    return re.sub(r"[\s\-‐‑–—_]+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def _term_pattern(word):
    return re.compile(r"(?<![a-z0-9])" + re.escape(normalize(word)) + r"(?![a-z0-9])")


def validate_methods(data):
    body = {row["at"] for row in data["evidence"] if row["level"] == "body"}
    seen = set()
    for row in data.get("methods", []):
        if row["at"] not in body or row["at"].strip() == "?":
            raise ValueError("A reusable method must cite an exact body evidence location")
        for key in ("domain", "purpose", "unit", "operation"):
            if not normalize(row[key]) or row[key].strip() == "?":
                raise ValueError("A method needs a specific " + key)
        identity = tuple(row[k].strip() for k in METHOD)
        if identity in seen:
            raise ValueError("Repeated method row")
        seen.add(identity)


def methods(notes, check, domain, terms, limit):
    """Retrieve located operations, never infer applicability or merge paper versions."""
    target = normalize(domain)
    if not target or target == "?" or limit < 1 or any(not normalize(t) for t in terms):
        raise ValueError("Supply a target domain, nonblank search terms and a positive limit")
    words = {_term_pattern(t): t for t in terms}
    groups = {key: [] for key in ("same", "other", "legacy", "leads")}
    excluded = []

    def add(bucket, record, fields):
        text = normalize("\n".join(fields))
        matches = [original for term, original in words.items() if term.search(text)]
        if matches or not words:
            groups[bucket].append(dict(record, matched=matches))

    for key, note in notes.items():
        if note.get("card", {}).get("type") != "reading":
            continue
        if check(note):
            excluded.append(key)
            continue
        data = note["card"]["data"]
        ref = dict(id=key, rev=note["rev"], title=data["title"], source=data["source"],
                   version=data["version"], access=data["access"], bound_files=list(note["files"]))
        if "methods" in data:
            for index, row in enumerate(data["methods"], 1):
                bucket = "same" if normalize(row["domain"]) == target else "other"
                add(bucket, dict(ref, row=index, method=row), row.values())
        else:
            body = [e for e in data["evidence"] if e["level"] == "body"]
            fields = [data["title"], data["method"]]
            fields.extend(v for e in data["evidence"] for v in e.values())
            add("legacy" if body else "leads",
                dict(ref, locations=[e["at"] for e in body], summary=data["method"]), fields)
    result = {}
    for name, rows in groups.items():
        rows.sort(key=lambda row: (-len(row["matched"]), row["id"]))
        result[name] = dict(total=len(rows), hits=rows[:limit])
    return dict(target=domain, groups=result, excluded=excluded,
                scope="仅本课题有效精读卡。方向按名称匹配，其余按词项召回。逐条回原文核对条件后再选用。")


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
                or query["route"] not in CODES["search_route"] or not valid(query["domain"])):
            raise ValueError("Each query needs route (direct/analog/return/challenge), domain and terms")
        terms = query["terms"]
        if (not isinstance(terms, list) or not terms or
                not all(isinstance(g, list) and g and all(map(valid, g)) for g in terms)):
            raise ValueError("Use a list of nonempty synonym lists")
        patterns = [[(word, _term_pattern(word)) for word in group] for group in terms]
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
