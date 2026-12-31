"""Compare a window's actual bookmark with today's bindings without moving it."""
from collections import defaultdict
from functools import lru_cache

import criteria
import impact
import inquiries
import panel
from guidance import module, public_work
from research_focus import resolve_intent


def _diff(old, new):
    return sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))


def _point(note):
    return {k: note[k] for k in ("rev", "location", "next_step", "question", "state")}


def _edits(old, new):
    """Positions and links are not scientific bindings. Intent has its own revision semantics."""
    fields = ("question", "finding", "reason", "decision")
    changes = [k for k in fields if old.get(k) != new.get(k)]
    for field in ("files", "depends"):
        changes.extend(field + "." + k for k in _diff(old[field], new[field]))
    if module(old) != module(new):
        changes.append("module")
    before, after = (n.get("card", {}).get("data", {}) for n in (old, new))
    changes.extend("card." + k for k in _diff(before, after))
    return changes


def _context(note):
    return {k: v for k, v in note.get("intent", {}).items() if k != "inquiries"}


def _questions(note):
    return note.get("intent", {}).get("inquiries", {})


def _baseline(key, rev, nav):
    if rev is not None:
        return "explicit", nav.read(key, rev)
    # A suspended frame is usable even while another task is on top. A legacy
    # frame has no revision. Never substitute a different window or rev - 1.
    for task, saved in reversed(nav.current()):
        if task == key:
            if saved is None:
                return "unversioned", None
            return "window", nav.read(key, saved)
    return "bindings_only", None


def compare(key, rev, nav, graph, db, file_state):
    read = nav.read
    source, old = _baseline(key, rev, nav)
    latest = read(key)
    records = {}
    alerts, objections = defaultdict(list), defaultdict(list)
    signals = impact.scan(graph)
    for item in signals["alerts"]:
        # Walk the actual pinned edges below, not today's downstream closure.
        alert = dict(source=item["source"], reason=item["reason"])
        if "edges" in item:
            alert["relations"] = [e["relation"] for e in item["edges"]]
        alerts[item["target"]].append(alert)
    for item in signals["relations"]:
        if item["relation"] == "supports" and alerts.get(item["target_id"]):
            alerts[item["target_id"]].append(dict(source=item["source_id"], reason="support_on_record"))
    for review in panel.summaries(db, graph):
        if review["blocking"] or review["pending"] or review["review"]:
            fields = ("id", "version", "blocking", "pending", "review")
            objections[review["target"]].append({k: review[k] for k in fields})

    @lru_cache(maxsize=None)
    def inspect(task, version):
        """Record direct discrepancies once. Carry their locations up each cited path."""
        bound, now = read(task, version), read(task)
        if not public_work(bound) or not public_work(now):
            raise ValueError("Private records cannot supply a research comparison")
        ref = f"{task}@{version}"
        files = {p: file_state(p, h) for p, h in bound["files"].items()}
        edits = _edits(bound, now)
        row = dict(id=task, rev=version, current_rev=now["rev"], module=module(bound),
                   location=bound["location"], edits=edits, files=files,
                   basis_changed=bound["basis"] != now["basis"], depends=bound["depends"])
        if bound.get("intent") != now.get("intent"):
            row["context_edits"] = _diff(_context(bound), _context(now))
            row["question_edits"] = _diff(_questions(bound), _questions(now))
        records[ref] = row
        if module(bound) == "run":
            row["execution"] = bound["card"]["data"]["execution"]
        # Alerts and reviews describe current work, never the old author's knowledge.
        if alerts[task]:
            row["current_alerts"] = alerts[task]
        if objections[task]:
            row["current_reviews"] = objections[task]
        reasons = set()
        if (edits or row["basis_changed"] or row.get("context_edits") or alerts[task] or objections[task]
                or any(state != "matches" for state in files.values())):
            reasons.add(ref)
        for parent, pinned in bound["depends"].items():
            reasons.update(inspect(parent, pinned))
        return sorted(reasons)

    def binding(task, pointer):
        version = pointer["rev"]
        return dict(id=task, rev=version, review=inspect(task, version))

    def questions(note):
        if not _questions(note):
            return {}
        context = inquiries.inspect(note, resolve_intent(note, read), read, graph.check)
        result = {}
        for name, row in _questions(note).items():
            checks, leads, pending = [], [], []
            materials = row.get("materials", [])
            for task, pointer in row.get("sources", {}).items():
                link = dict(binding(task, pointer), source_at=pointer["at"])
                uses = [m for m in materials if m.get("source") == task and "use" in m]
                if not uses:
                    leads.append(link)
                for use in uses:
                    bucket = leads if use["use"] == "inspired_by" else checks
                    bucket.append(dict(link, **{k: use[k] for k in ("use", "use_at", "claim", "at")}))
            for entry in row.get("criteria", []):
                if "ref" in entry:
                    checks.append(dict(binding(entry["ref"]["id"], entry["ref"]), use="criterion",
                                       at=entry["at"], applies_to=entry["applies_to"]))
            for m in materials:
                if m["origin"] == "pending":
                    pending.append(dict(at=m["at"], detail=m["detail"]))
            warnings = {}
            for target, facts in context["inquiries"][name].get("criteria", {}).items():
                flags = [r["review"] for r in facts["records"] if r["review"]]
                if facts["conflicts"] or flags:
                    warnings[target] = dict(conflicts=facts["conflicts"], review=flags)
            result[name] = dict(question=row["question"], uses=checks, leads=leads, pending=pending,
                                criteria_review=warnings,
                                review=sorted({ref for item in checks for ref in item["review"]}))
        return result

    def snapshot(note):
        shared = inspect(key, note["rev"])
        scope = []
        if note.get("intent"):
            for entry in resolve_intent(note, read).get("lineage", []):
                parent = entry["id"]
                link = binding(parent, entry)
                if "review_rev" in entry:
                    link["scope_now"] = entry["review_rev"]
                scope.append(link)
            for target, pointer in note["intent"].get("targets", {}).items():
                scope.append(dict(binding(target, pointer), ideas=pointer["ideas"]))
        return dict(point=_point(note), shared_review=shared, scope_sources=scope, questions=questions(note))

    current = snapshot(latest)
    out = dict(id=key, baseline=source, current=current, records=records,
               scope="原停点和当前绑定均对照今天的原件。变化只提示复核，文件指纹无法还原原文或判断语义。"
                     "共同依据另核适用范围。启发与未标用途的线索不自动影响结论。")
    if old is None:
        return out
    a, b = _questions(old), _questions(latest)
    diff = {name: ("added" if name not in a else "removed" if name not in b else _diff(a[name], b[name]))
            for name in _diff(a, b)}
    out.update(previous=_point(old),
               edits=dict(position=[k for k in ("location", "next_step", "state", "related")
                                    if old.get(k) != latest.get(k)],
                          record=_edits(old, latest), context=_diff(_context(old), _context(latest)),
                          questions=diff, criteria=criteria.changes(old, latest)))
    if old["rev"] != latest["rev"]:
        previous = snapshot(old)
        out["previous_review"] = previous["shared_review"]
        out["previous_questions"] = {name: previous["questions"][name] for name in diff if name in a}
        if previous["scope_sources"] != current["scope_sources"]:
            out["previous_scope"] = previous["scope_sources"]
    return out
