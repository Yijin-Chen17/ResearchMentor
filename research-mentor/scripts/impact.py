"""Rebuild local evidence alerts in one snapshot. No external requests or writes."""
import re
from collections import defaultdict

from discovery import normalize
from guidance import module, public_work


def search_state(query):
    """Legacy rows have only prose. Preserve explicit zero-hit outcomes, fail soft otherwise."""
    outcome = normalize(query["outcome"])
    state = query.get("search_state")
    if state in ("planned", "failed", "partial"):
        return state
    if re.search(r"未执行|尚未检索|未检索|未查询|待检索|待查|仅计划|not (?:run|executed)|planned", outcome):
        return "planned"
    if re.search(r"失败|超时|未访问|不可用|无权限|failed|timeout", outcome):
        return "failed"
    if outcome in {"未命中", "无匹配", "零命中", "0 hits", "no hits", "未检出"}:
        return "searched"
    return state or "unknown"


def pending_queries(data):
    return [dict(q, search_state=search_state(q)) for q in data["queries"] if search_state(q) != "searched"]


def matches(comparison, papers, identity):
    """Retrieve candidates, never decide equivalence from a string match."""
    rows = comparison["card"]["data"]["comparisons"]
    used = {row["paper"] for row in rows}
    known = {identity(papers[k][0]["source"]) for k in used if k in papers}
    for key, (paper, text) in papers.items():
        if key in used:
            continue
        same_source = identity(paper["source"]) in known
        hits = []
        for row in rows:
            terms = []
            for field in ("claim", "shared", "delta"):
                phrase = normalize(row[field])
                if (len(phrase) >= 2 and phrase not in {"未知", "待核", "相同", "不同", "无差异", "无已知增量"}
                        and re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text)):
                    terms.append(phrase)
            if terms:
                hits.append(dict(claim=row["claim"], terms=terms))
        if same_source or hits:
            yield key, dict(same_source=same_source, hits=hits, title=paper["title"], access=paper["access"])


def scan(graph):
    from cards import source_identity

    papers, signals, alerts = {}, defaultdict(list), []
    for key, note in graph.notes.items():
        name = module(note)
        if name not in {"reading", "signal"} or not public_work(note):
            continue
        d = note["card"]["data"]
        if name == "reading":
            if graph.check(note):
                continue
            parts = [d["title"], d["method"]] + [e[f] for e in d["evidence"] for f in ("claim", "observation")]
            papers[key] = d, normalize(" ".join(parts))
        else:
            if not graph.check(note):
                signals[d["source_id"], d["target_id"]].append(dict(d, id=key, rev=note["rev"]))
            elif graph.notes[d["target_id"]]["basis"] <= note["depends"][d["target_id"]]:
                # A replaced source must not silently clear a manual challenge to an unchanged decision.
                signals[d["source_id"], d["target_id"]].append(
                    dict(source_id=d["source_id"], target_id=d["target_id"], relation="investigate",
                         id=key, rev=note["rev"], review=graph.check(note)))

    def add(source, target, reason, **details):
        affected, queue = {target}, [target]
        while queue:
            for child in graph.children.get(queue.pop(), {}):
                n = graph.notes[child]
                if child not in affected and public_work(n) and module(n) != "signal":
                    affected.add(child)
                    queue.append(child)
        alerts.append(dict(source=source, source_rev=graph.notes[source]["rev"], target=target,
                           target_rev=graph.notes[target]["rev"], reason=reason,
                           affected=sorted(affected), **details))

    for (source, target), edges in signals.items():
        if any(e["relation"] not in {"supports", "unrelated"} for e in edges):
            add(source, target, "evidence_change", edges=edges)
    for key, note in graph.notes.items():
        if module(note) not in {"overlap", "transfer"} or not public_work(note) or graph.check(note):
            continue
        if module(note) == "overlap":
            for source, evidence in matches(note, papers, source_identity):
                if (source, key) not in signals:
                    add(source, key, "possible_overlap", **evidence)
        else:
            source = note["card"]["data"]["backsearch"]
            if source == "?":
                add(key, key, "missing_return")
            else:
                pending = pending_queries(graph.notes[source]["card"]["data"])
                if pending:
                    add(source, key, "unfinished_search", queries=pending)
    return dict(alerts=alerts, relations=[edge for rows in signals.values() for edge in rows],
                scope="仅本地材料。词组或同源命中只提示复核，异名可能漏检。来源变更的关系须重新定位。")


def select(view, key):
    return dict(view, alerts=[a for a in view["alerts"] if a["source"] == key or key in a["affected"]],
                relations=[r for r in view["relations"] if key in (r["source_id"], r["target_id"])])


def search_history(graph, key):
    """Return the actual search strings and gaps for an incremental rerun, never assert recall."""
    keys = set(graph.notes) if key is None else {key}
    if key is not None:
        keys.update(edge["parent"] for edge in graph.trace(key)["upstream"])
    history = []
    for k in sorted(keys):
        note = graph.notes[k]
        if module(note) != "survey" or not public_work(note):
            continue
        data = note["card"]["data"]
        history.append(dict(id=k, rev=note["rev"], review=graph.check(note), scope=data["scope"],
                            gaps=data["gaps"], queries=[dict(q, search_state=search_state(q)) for q in data["queries"]]))
    return history


def holds(view, key):
    return [a for a in view["alerts"] if key in a["affected"]]
