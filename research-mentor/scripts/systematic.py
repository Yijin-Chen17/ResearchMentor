"""Protocol-bound screening, record accounting and study-level evidence extraction."""
from collections import Counter, defaultdict
import re

from guidance import module, public_work
from impact import pending_queries

KINDS = {"screen": "evidence"}
ANCHORS = {"systematic": ("scope", "criteria", "review_mode", "synthesis_plan", "search", "seeds")}
TITLES = {"systematic": "系统综述协议", "screen": "筛选批次", "synthesis": "研究级证据综合"}
FIELDS = {
    "systematic": {"scope": "对象、比较、结局与时间", "search": "来源、追溯和截止日期",
                   "review_mode": "筛选方式", "synthesis_plan": "分组、偏倚、异质性和综合方法",
                   "seeds": "应找回的来源标识，逐行写或 -"},
    "screen": {"protocol": "协议 ID", "first": "第一筛选者", "second": "第二筛选者或 -",
               "arbiter": "裁决者或 -"},
    "synthesis": {"protocol": "协议 ID", "grouping": "比较对象、口径与不可合并的组",
                  "heterogeneity": "异质性和敏感性检查", "inference": "综合结论与不确定性",
                  "limitations": "偏倚、漏查及适用边界"},
}
TABLES = {
    "systematic": {"criteria": {"code": "排除码", "stage": "最早可判定阶段", "rule": "操作化排除标准"}},
    "screen": {"records": {"source": "与检索记录一致的标识", "ta_a": "题摘 A", "ta_b": "题摘 B",
                           "ta_final": "题摘冲突裁决", "ft_a": "全文 A", "ft_b": "全文 B",
                           "ft_final": "全文冲突裁决", "why": "判定或分歧理由", "study": "研究 ID 或 -",
                           "reading": "纳入精读 ID 或 -", "at": "证据定位或待取原因"}},
    "synthesis": {"entries": {"study": "独立研究 ID", "reading": "主报告精读 ID", "at": "提取位置",
                              "result": "效应方向、单位、分母与不确定性", "bias": "偏倚及理由",
                              "group": "可比组或不合并原因"}},
}
CODES = {"review_mode": ("single", "dual"), "stage": ("title", "fulltext")}
LABELS = {"single": "单人筛选", "dual": "双人筛选", "title": "题摘起可用", "fulltext": "仅限全文"}


def identity(source):
    from cards import source_identity
    key = source_identity(source)
    # Do not collapse different arXiv versions into one screening decision.
    if key.startswith("arxiv:"):
        version = re.search(r"v\d+(?:\.pdf)?$", source.strip(), re.I)
        if version:
            key += version[0].split(".")[0].lower()
    return key


def parents(note, read):
    return {key: read(key, rev) for key, rev in note["depends"].items()}


def corpus(protocol, read):
    found, pending = defaultdict(list), []
    surveys = []
    for key, note in parents(protocol, read).items():
        if module(note) != "survey" or not public_work(note):
            continue
        surveys.append(key)
        survey = note["card"]["data"]
        pending.extend(dict(q, survey=key) for q in pending_queries(survey))
        for row in survey["papers"]:
            found[identity(row["source"])].append(dict(survey=key, title=row["title"], source=row["source"]))
    return found, surveys, pending


def vote(row, prefix, rules, reviewers):
    a, b, final = (row[prefix+"_"+k] for k in ("a", "b", "final"))
    dual = reviewers["second"] != "-"
    allowed = {"in", "-", "?"} | {c for c, stage in rules.items() if prefix == "ft" or stage == "title"}
    if prefix == "ft":
        allowed.add("missing")
    if not {a, b, final} <= allowed or (not dual and b != "-"):
        raise ValueError("Check decision codes, review mode and full-text-only rules")
    if a == "-" or (dual and b == "-"):
        result = "pending"
    elif not dual or a == b:
        result = a
    elif prefix == "ta" and {a, b} == {"in", "?"}:
        result = "in"
    else:
        if final != "-" and reviewers["arbiter"] == "-":
            raise ValueError("Identify the adjudicator")
        return "conflict" if final == "-" else final
    if final != "-":
        raise ValueError("Do not override a missing or agreed decision")
    return result


def decide(row, data, protocol):
    spec = protocol["card"]["data"]
    rules = {r["code"]: r["stage"] for r in spec["criteria"]}
    ta = vote(row, "ta", rules, data)
    if ta not in {"in", "?"}:
        if any(row[k] != "-" for k in ("ft_a", "ft_b", "ft_final")):
            raise ValueError("Resolve title/abstract eligibility before entering full-text votes")
        return ("ta_excluded", ta) if ta in rules else ("ta_"+ta, None)
    ft = vote(row, "ft", rules, data)
    if ft in rules:
        return "ft_excluded", ft
    return {"in": "included", "?": "ft_unclear", "missing": "not_retrieved"}.get(ft, "ft_"+ft), None


def validate(note, read):
    kind = module(note)
    data = note["card"]["data"]
    if kind == "systematic":
        codes = [r["code"] for r in data["criteria"]]
        if len(set(codes)) != len(codes) or any(not re.fullmatch(r"E[1-9][0-9]*", c) for c in codes):
            raise ValueError("Use distinct exclusion codes E1, E2, ...")
        return
    bound = parents(note, read)
    protocol = bound.get(data["protocol"], {})
    if module(protocol) != "systematic":
        raise ValueError("Bind the protocol revision")
    if kind == "synthesis":
        batches = [b for b in bound.values() if module(b) == "screen"]
        if any(b["card"]["data"]["protocol"] != protocol["id"] or
               read(protocol["id"], b["depends"][protocol["id"]])["basis"] != protocol["basis"] for b in batches):
            raise ValueError("Use batches screened under this protocol")
        view = flow(protocol, batches, read)
        if view["blockers"]:
            raise ValueError("Resolve screening before synthesis: " + str(view["blockers"][:3]))
        studies = view["studies"]
        if len(data["entries"]) != len(studies) or {r["study"] for r in data["entries"]} != studies.keys():
            raise ValueError("Extract each independent study exactly once")
        for r in data["entries"]:
            if not any(item["reading"] == r["reading"] and item["at"] == r["at"] for item in studies[r["study"]]):
                raise ValueError("Use a located included report for that study")
        return

    names = [data[k].strip().casefold() for k in ("first", "second", "arbiter")]
    if names[0] in {"-", "?"} or (names[1] != "-") != (protocol["card"]["data"]["review_mode"] == "dual"):
        raise ValueError("Provide the stipulated reviewer roster")
    actual = [s for s in names if s != "-"]
    if len(set(actual)) != len(actual) or "?" in actual or any(data[k] != data[k].strip() for k in ("first","second","arbiter")):
        raise ValueError("Use distinct reviewer identifiers")
    found = corpus(protocol, read)[0]
    seen = set()
    for row in data["records"]:
        source = identity(row["source"])
        if source not in found or source in seen:
            raise ValueError("Use each source in the bound search corpus at most once")
        seen.add(source)
        status, _ = decide(row, data, protocol)
        if status == "included":
            paper = bound.get(row["reading"], {})
            if (module(paper) != "reading" or not public_work(paper) or
                    not re.fullmatch(r"[\w.-]+", row["study"]) or row["study"] == "-"):
                raise ValueError("Bind an included reading and supply a study ID")
            d = paper["card"]["data"]
            if (identity(d["source"]) != source or d["access"] != "full" or
                    not any(e["level"] == "body" and e["at"] == row["at"] for e in d["evidence"])):
                raise ValueError("Verify full-text identity and evidence location")
        elif row["reading"] != "-" or row["study"] != "-":
            raise ValueError("Only included reports have extraction IDs")
        if status in {"ft_excluded", "included", "not_retrieved"} and row["at"].strip() in {"?", "-"}:
            raise ValueError("Record the location or retrieval attempt")


def flow(protocol, batches, read):
    found, surveys, pending = corpus(protocol, read)
    spec = protocol["card"]["data"]
    votes, studies = defaultdict(list), defaultdict(list)
    exclusions = {"ta": Counter(), "ft": Counter()}
    queue, blockers, stages, unavailable = [], [], Counter(), []
    agreement = {stage: dict(pairs=0, same=0) for stage in ("ta", "ft")}
    if not surveys or pending:
        blockers.append("search_incomplete")
    for batch in batches:
        data = batch["card"]["data"]
        for row in data["records"]:
            votes[identity(row["source"])].append((batch["id"], data, row))
    seeds = {identity(s) for s in spec["seeds"].splitlines() if s.strip() and s.strip() != "-"}
    seed_check = sorted(seeds - found.keys())
    for key, sources in found.items():
        items = votes[key]
        if len(items) != 1:
            status = "duplicate_batch" if items else "unscreened"
        else:
            batch, data, row = items[0]
            status, code = decide(row, data, protocol)
            for stage, counts in agreement.items():
                a, b = row[stage + "_a"], row[stage + "_b"]
                if "-" not in (a, b):
                    counts["pairs"] += 1
                    counts["same"] += a == b
            if code:
                exclusions[status[:2]][code] += 1
                if key in seeds:
                    seed_check.append(key)
            if status == "included":
                studies[row["study"]].append(dict(batch=batch, source=key, reading=row["reading"], at=row["at"]))
            if status == "not_retrieved":
                unavailable.append(dict(batch=batch, source=key, attempt=row["at"]))
        stages[status] += 1
        if status not in {"included", "ta_excluded", "ft_excluded", "not_retrieved"}:
            queue.append(dict(source=key, stage=status, batches=[item[0] for item in items]))
    if seed_check:
        blockers.append("check_seeds")
    if queue:
        blockers.append("screening_pending")
    raw = sum(map(len, found.values()))
    counts = dict(identified=raw, duplicates=raw-len(found), unique=len(found),
                  fulltext_sought=sum(v for k, v in stages.items() if k.startswith("ft_") or k in {"included","not_retrieved"}),
                  included_reports=stages["included"], included_studies=len(studies), by_status=dict(stages))
    counts["title_resolved"] = stages["ta_excluded"] + counts["fulltext_sought"]
    counts["fulltext_resolved"] = stages["ft_excluded"] + stages["included"]
    counts["not_retrieved"] = len(unavailable)
    return dict(counts=counts, agreement=agreement, exclusions=exclusions, studies=dict(studies), queue=queue,
                unavailable=unavailable,
                searches=surveys, pending_queries=pending, seed_check=seed_check,
                duplicates={k: v for k, v in found.items() if len(v)>1}, blockers=blockers,
                next=queue[0] if queue else (blockers[0] if blockers else
                                            ("synthesize" if studies else "report_empty")),
                scope="计数仅覆盖 survey 卡中登记的记录。未取回单列。筛选者身份和研究归并需人工复核。")


def validate_route(note, old, key, graph, read):
    validate(note, read)
    name = module(note)
    data = note["card"]["data"]
    if name == "screen":
        protocol = data["protocol"]
        if module(old) == "screen":
            original = old["card"]["data"]["protocol"]
            if original != protocol:
                raise ValueError("Use a new batch ID for a different protocol")
            if (read(protocol, old["depends"][protocol])["basis"] != graph.notes[protocol]["basis"]
                    and (not note["reason"].strip() or note["reason"] == old["reason"])):
                raise ValueError("Re-screen and document the protocol change in reason")
        sources = {identity(r["source"]) for r in data["records"]}
        for sibling in graph.children.get(protocol, {}):
            other = graph.notes[sibling]
            if sibling == key or module(other) != "screen" or graph.check(other):
                continue
            batch = other["card"]["data"]
            if batch["protocol"] == protocol and any(identity(r["source"]) in sources
                                                      for r in batch["records"]):
                raise ValueError(f"Record already assigned to batch {sibling}")


def screening(key, graph, read):
    batches, stale = [], []
    for child in sorted(graph.children.get(key, {})):
        note = graph.notes[child]
        if module(note) != "screen" or note["card"]["data"]["protocol"] != key:
            continue
        if graph.check(note):
            stale.append(child)
        else:
            batches.append(note)
    result = flow(graph.notes[key], batches, read)
    return dict(result, batches=[b["id"] for b in batches], stale_batches=stale)


def inspect_route(key, graph, read, root, predictions, split):
    note = graph.notes[key]
    name = module(note)
    data = note["card"]["data"]
    if name == "synthesis":
        bound = parents(note, read)
        view = flow(bound[data["protocol"]], [b for b in bound.values() if module(b) == "screen"], read)
        view.update(entries=data["entries"], inference=data["inference"],
                    next="check_heterogeneity" if data["entries"] else "report_empty")
    else:
        protocol = key if name == "systematic" else data["protocol"]
        view = screening(protocol, graph, read)
        view["protocol"] = protocol
        if name == "screen":
            view["batch_pending"] = [r for r in view["queue"] if key in r["batches"]]
            view["next"] = view["batch_pending"][0] if view["batch_pending"] else "review_batch"
    return view
