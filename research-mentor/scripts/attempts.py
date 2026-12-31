"""Read-only work reconstruction. A revision is not another run or a live job check."""
from collections import Counter, defaultdict
from decimal import Decimal

import cards
import checkpoint
import impact
from guidance import module, public_work


def _data(note):
    return note.get("card", {}).get("data", {})


def _revisions(note, read):
    """Keep substantive saved versions, skipping edits to the return point."""
    for rev in range(1, note["rev"] + 1):
        version = read(note["id"], rev)
        if version["basis"] == rev and public_work(version):
            yield version


def _review(note, graph):
    latest = graph.notes[note["id"]]
    if latest["basis"] != note["basis"]:
        return [f"{note['id']}: v{note['rev']} -> v{latest['rev']}"]
    return graph.check(latest)


def _run(note, graph, read):
    data = _data(note)
    plan = data["plan"]
    bound = note["depends"].get(plan)
    review = _review(note, graph)
    path = data["artifact"]
    if data["execution"] == "completed":
        if f"{path}: unavailable" in review:
            artifact_state = "unavailable"
        elif f"{path}: changed" in review:
            artifact_state = "changed"
        else:
            artifact_state = "recheck" if review else "fingerprint_matches"
    elif data["execution"] == "finished_unverified":
        artifact_state = "unverified"
    else:
        artifact_state = "no_completed_result"
    return dict(id=note["id"], rev=note["rev"], recorded=note["saved"],
                plan_rev=bound, plan_basis=read(plan, bound)["basis"] if bound else None,
                review=review, artifact_state=artifact_state, **data)


def _changes(note, read):
    """Show where to inspect earlier reports, without counting them as retries."""
    changes = []
    prior = {}
    for revision in _revisions(note, read):
        fields = _data(revision)
        changed = sorted(k for k in fields.keys() | prior.keys() if fields.get(k) != prior.get(k))
        entry = dict(rev=revision["rev"], recorded=revision["saved"], finding=revision["finding"],
                     location=revision["location"], files=list(revision["files"]), changed_fields=changed)
        if module(revision) == "run":
            entry.update(plan_rev=revision["depends"].get(fields["plan"]), **fields)
        changes.append(entry)
        prior = fields
    return changes


def _costs(limits, runs, incomplete):
    # Each run reports cumulative use, once per unit. Never sum its revisions.
    seen = Counter(r["job_id"] for r in runs if "job_id" in r)
    duplicates = {k for k, count in seen.items() if count > 1}
    ambiguous = {r["id"] for r in runs if r.get("job_id") in duplicates or
                 len({v["job_id"] for v in r["changes"] if "job_id" in v}) > 1}
    caps = {row["unit"]: row for row in limits}
    totals = defaultdict(Decimal)
    missing = []
    units = set(caps)
    for run in runs:
        amounts = run.get("usage", [])
        if not amounts:
            missing.append(run["id"])
        for row in amounts:
            units.add(row["unit"])
            if run["id"] not in ambiguous:
                totals[row["unit"]] += Decimal(row["amount"])
    rows = []
    for unit in sorted(units):
        unknown = [r["id"] for r in runs if r["id"] in ambiguous
                   or not any(v["unit"] == unit for v in r.get("usage", []))]
        cap = caps.get(unit)
        subtotal = totals.get(unit)
        difference = None
        if cap and subtotal is not None and not (incomplete or unknown):
            difference = str(Decimal(cap["amount"]) - subtotal)
        rows.append(dict(unit=unit, limit=cap, unknown=unknown,
                         known=str(subtotal) if subtotal is not None else None, difference=difference))
    return dict(by_unit=rows, without_usage=missing, duplicate_jobs=sorted(duplicates),
                ambiguous_ids=sorted(ambiguous))


def _other_versions(plan, graph, read):
    """One locator per displaced run and plan basis. Include reassigned run IDs."""
    key = plan["id"]
    other = {}
    for note in graph.notes.values():
        if module(note) != "run" or not public_work(note):
            continue
        for version in _revisions(note, read):
            data = _data(version)
            if module(version) != "run" or data["plan"] != key:
                continue
            bound = read(key, version["depends"][key])
            if (bound["basis"] == plan["basis"] and _data(note)["plan"] == key
                    and read(key, note["depends"][key])["basis"] == plan["basis"]):
                continue
            other[note["id"], bound["basis"]] = dict(
                id=note["id"], rev=version["rev"], plan_rev=bound["rev"], plan_basis=bound["basis"],
                arm=data["arm"], slot=data.get("slot", "-"), execution=data["execution"])
    return list(other.values())


def _plan(plan, graph, read, selected):
    key = plan["id"]
    spec = _data(plan)
    table = checkpoint.grid(plan, graph, read, selected)
    runs = []
    for cell in table:
        attempts = []
        for entry in cell["attempts"]:
            note = graph.notes[entry["id"]]
            run = _run(note, graph, read)
            run["changes"] = _changes(note, read)
            run["used_revisions"] = sorted(selected.get(note["id"], ()))
            attempts.append(run)
        runs.extend(attempts)
        cell["attempts"] = attempts
        cell["record"] = "recorded" if attempts else "no_record"
        # Whether an analysis used this exact version is shown separately.
        del cell["included"]
    other = _other_versions(plan, graph, read)
    review = _review(plan, graph)
    # Repeated snapshots of one job, pending charges and a different plan scope
    # all require an actual receipt check before discussing remaining budget.
    incomplete = bool(review or other or any(not c["attempts"] for c in table)
                      or any(r["execution"] in ("queued", "running") or r["review"] for r in runs))
    return dict(id=key, rev=plan["rev"], basis=plan["basis"], review=review, split=spec["split"],
                controls=spec["controls"], arms=spec["arms"], budget=spec["budget"], cells=table,
                contrasts=spec.get("contrasts"), other_versions=other,
                recorded_statuses=Counter(r["execution"] for r in runs),
                costs=_costs(spec.get("limits", []), runs, incomplete))


def _reading(note, graph):
    paper = _data(note)
    review = _review(note, graph)
    claims = [e for e in paper["evidence"] if e["level"] == "body"
              and all(e[k].strip() not in {"?", "-"} for k in ("at", "claim", "observation"))]
    return dict(id=note["id"], rev=note["rev"], source=paper["source"], version=paper["version"],
                access=paper["access"], review=review, body_entries=[] if review else claims)


def _survey(note, graph):
    data = _data(note)
    sources = defaultdict(list)
    for reading in graph.notes.values():
        if module(reading) != "reading" or not public_work(reading):
            continue
        paper = _data(reading)
        sources[cards.source_identity(paper["source"])].append(reading)
    papers = []
    for candidate in data["papers"]:
        identity = cards.source_identity(candidate["source"])
        matches = sources.get(identity, []) if identity not in {"", "?", "-"} else []
        papers.append(dict(candidate, matching_readings=[_reading(r, graph) for r in matches]))
    return dict(id=note["id"], rev=note["rev"], review=_review(note, graph), papers=papers,
                queries=[dict(q, search_state=impact.search_state(q)) for q in data["queries"]])


def recover(key, graph, read):
    """Follow explicit scientific bindings, including superseded analysis inputs."""
    target = read(key)
    if not public_work(target):
        raise ValueError("Use a public research record, not private guidance")
    pending = [target]
    seen = set()
    plans, selected = {}, defaultdict(set)
    records, surveys, readings, bound_runs = [], [], [], []
    while pending:
        note = pending.pop()
        name = module(note)
        ref = note["id"], note["rev"]
        if ref in seen or not public_work(note):
            continue
        seen.add(ref)
        records.append(dict(id=note["id"], rev=note["rev"], module=name, state=note["state"],
                            review=_review(note, graph), changes=_changes(note, read)))
        if name == "plan":
            plans.setdefault((note["id"], note["basis"]), note)
        elif name == "analysis":
            for row in _data(note)["runs"]:
                selected[row["run"]].add(note["depends"][row["run"]])
        elif name == "run":
            bound_runs.append(_run(note, graph, read))
        elif name == "survey":
            surveys.append(_survey(note, graph))
        elif name == "reading":
            readings.append(_reading(note, graph))
        for source, rev in note["depends"].items():
            pending.append(read(source, rev))
    return dict(id=key, records=records, surveys=surveys, readings=readings, bound_runs=bound_runs,
                plans=[_plan(plan, graph, read, selected) for plan in plans.values()],
                scope="仅登记记录与绑定版本。状态为保存时的报告，材料、用量及表外尝试需回查。")
