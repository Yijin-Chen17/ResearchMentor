"""Read-only reconstruction. Execution, checks and answers have different scopes."""
from collections import Counter, deque
from functools import lru_cache

import checkpoint
import impact
import inquiries
import panel
import routes
import verification
from guidance import module, public_work
from research_focus import resolve_intent


def _data(note):
    return note.get("card", {}).get("data", {})


def _execution(note, read):
    """Keep what ran even if its evidence has since changed."""
    kind, data = module(note), _data(note)
    if kind == "run":
        return dict(state=data["execution"], artifact=data["artifact"], arm=data["arm"],
                    plan=data["plan"], plan_rev=note["depends"].get(data["plan"]))
    if kind == "analysis":
        runs = []
        for row in data["runs"]:
            key = row["run"]
            run = read(key, note["depends"][key])
            runs.append(dict(id=key, rev=run["rev"], role=row["role"], **_execution(run, read)))
        return dict(state="analysis_recorded", runs=runs)
    if kind == "plan":
        return dict(state="planned", expected=len(verification.cells(data)))
    if kind == "survey":
        return dict(state="search_recorded", searches=Counter(map(impact.search_state, data["queries"])),
                    screening=Counter(r["decision"] for r in data["papers"]))
    if kind == "reading":
        return dict(state="reading_recorded", access=data["access"], version=data["version"],
                    locations=[e["at"] for e in data["evidence"] if e["level"] == "body"])
    if kind == "theory":
        return dict(state="steps_recorded", steps=Counter(r["proof_state"] for r in data["steps"]))
    if kind == "revision":
        return dict(state="responses_recorded", responses={r["issue"]: r["response_state"]
                                                           for r in data["responses"]})
    return dict(state="recorded" if kind else "unknown")


def _analysis(data, result, checks, answer):
    """Expose the measured rule separately from any scientific interpretation."""
    checks.update({k: result[k] for k in ("route", "blockers", "numbers", "unbound_numbers",
                  "thresholds", "prior_uses", "exposure", "plan", "plan_basis", "criterion") if k in result})
    blockers = set(result["blockers"])
    rules = result.get("thresholds", [])
    # An unplanned or mixed-plan comparison may return before checkpoint's
    # normal numerical gates. Never count an attempted replay as a match.
    if any(not row["matches"] for row in checks["numbers"]) and "number_mismatch" not in blockers:
        checks["blockers"] = [*checks["blockers"], "number_mismatch"]
        blockers.add("number_mismatch")
    if rules and all(r["met"] is not None for r in rules):
        checks["rules_met"] = all(r["met"] for r in rules)
    if (data["quality"] == "confounded" or data.get("integrity") == "invalid"
            or "number_mismatch" in blockers):
        checks["state"], answer["state"] = "failed", "withhold"
    elif result["route"] == "repair" or "verdict_conflict" in blockers:
        checks["state"], answer["state"] = "recheck", "withhold"
    elif data.get("integrity") != "checked" or checks.get("unbound_numbers") or "verify_evidence" in blockers:
        checks["state"] = "partial" if checks["numbers"] or rules else "unverified"
    elif blockers.intersection({"missing_cells", "omitted_cells", "incomplete"}):
        checks["state"], answer["state"] = "partial", "inconclusive"
    else:
        checks["state"] = "replayed" if checks["numbers"] or rules else "recorded_only"
        if result["route"] in {"review_support", "review_alternatives"} and not blockers:
            if checks["state"] == "recorded_only":
                answer["state"] = "check_originals"
            else:
                answer["state"] = "review_negative" if data["conclusion"] == "against" else "review_support"
        elif result["route"] in {"explore", "narrow"}:
            answer["state"] = "limited"
        elif "uncertain" in blockers:
            answer["state"] = "inconclusive"
        else:
            answer["state"] = "withhold"


def _record(note, read, graph, evaluate, root, historical, alerts, reviews):
    key, kind, data = note["id"], module(note), _data(note)
    latest = graph.notes[key]
    changed = latest["basis"] != note["basis"]
    flags = ["basis_changed"] if changed else graph.check(latest)
    checks = dict(state="unverified", review=flags)
    answer = dict(state="unestablished")
    row = dict(id=key, rev=note["rev"], current_rev=latest["rev"], module=kind,
               question=note["question"], location=note["location"], files=sorted(note["files"]),
               execution=_execution(note, read), verification=checks, answer=answer)
    if kind == "run":
        checks["recorded"] = data["checks"]
    elif kind == "analysis":
        checks["recorded"] = {k: data[k] for k in ("quality", "integrity", "test_role", "precision", "protection")
                              if k in data}
        answer.update(recorded=data["conclusion"], judgment=data.get("judgment"), limit=data["limit"],
                      contrast=data["contrast"], uncertainty=data["uncertainty"])
    elif kind == "claim":
        answer.update(recorded=data["support"], statement=data["statement"], limit=data["limit"])
    if flags or historical:
        checks["state"] = "recheck" if flags else "not_replayed"
        answer["state"] = "withhold" if flags else "historical"
        return row

    if kind == "analysis":
        _analysis(data, evaluate(key), checks, answer)
    elif kind in routes.NAMES:
        from memory import Conflict
        try:
            view = routes.inspect(key, graph, read, root)
            checks.update(state="partial" if view["blockers"] else "structural",
                          blockers=view["blockers"], next=view["next"])
        except (ValueError, OSError, Conflict) as error:
            checks.update(state="recheck", review=[str(error)])
    elif data.get("numbers"):
        numbers = verification.replay(root, note)
        unbound = verification.uncovered(kind, data)
        checks.update(state="partial" if unbound else "replayed", numbers=numbers, unbound_numbers=unbound)
        if not all(n["matches"] for n in numbers):
            checks["state"], answer["state"] = "failed", "withhold"
    if alerts or reviews:
        checks.update(alerts=alerts, objections=reviews)
        answer["state"] = "withhold"
    return row


def _followups(plan, graph, read):
    """Results of later work on this exact plan, never part of an old snapshot."""
    cells = checkpoint.grid(plan, graph, read, {})
    analyses = set()
    for cell in cells:
        for attempt in cell["attempts"]:
            for key in graph.children.get(attempt["id"], {}):
                other = graph.notes[key]
                if module(other) != "analysis" or not public_work(other):
                    continue
                if not any(r["run"] == attempt["id"] for r in _data(other)["runs"]):
                    continue
                bound = read(attempt["id"], other["depends"][attempt["id"]])
                if public_work(bound) and bound["basis"] == graph.notes[attempt["id"]]["basis"]:
                    analyses.add(key)
    # completed in checkpoint.grid counts readable inputs. Report execution
    # independently, including attempts whose artifacts have since disappeared.
    for cell in cells:
        cell["reported_completed"] = [r["id"] for r in cell["attempts"] if r["status"] == "completed"]
        cell["readable"] = cell.pop("completed")
        del cell["included"]
        for attempt in cell["attempts"]:
            del attempt["selected"]
    covered = sum(bool(c["reported_completed"]) for c in cells)
    return dict(cells=cells, covered=covered, analyses=sorted(analyses))


def _questions(target, graph, read, records, historical):
    if not target.get("intent", {}).get("inquiries"):
        return {}
    context = inquiries.inspect(target, resolve_intent(target, read), read, graph.check)
    result = {}
    for name, row in context["inquiries"].items():
        links = []
        for key, pointer in row["sources"].items():
            source = records[key, pointer["rev"]]
            uses = [m for m in row.get("materials", []) if m.get("source") == key and "use" in m]
            link = dict(id=key, rev=pointer["rev"], at=pointer["at"], uses=uses,
                        execution=source["execution"]["state"], verification=source["verification"]["state"])
            if any(m["use"] == "tested_by" for m in uses):
                link["source_answer"] = source["answer"]["state"]
            links.append(link)
        # Even an explicitly registered test is only a lead for this question.
        directions = {link["source_answer"] for link in links if "source_answer" in link}
        state = "check_scope" if directions else "no_test_link"
        if row["material_state"] == "recheck" or "withhold" in directions:
            state = "recheck"
        elif historical:
            state = "historical"
        elif {"review_support", "review_negative"} <= directions:
            state = "compare_tests"
        elif directions and directions <= {"unestablished", "inconclusive", "limited"}:
            state = "limited" if "limited" in directions else "inconclusive"
        result[name] = dict(**row["stated"], sources=links, answer=state,
                            other_materials=[m for m in row.get("materials", []) if "use" not in m],
                            criteria=row.get("criteria", {}), material_state=row["material_state"])
    return result


def recover(target, graph, read, evaluate, db, root, *, historical=False):
    """Follow versioned bindings; no transitive transfer of acceptance or answers."""
    @lru_cache(maxsize=None)
    def visible(key, rev):
        note = read(key, rev)
        return public_work(note) and all(visible(k, v) for k, v in note["depends"].items())

    if not visible(target["id"], target["rev"]):
        raise ValueError("Use research records without private guidance dependencies")
    pending = deque([target])
    for row in target.get("intent", {}).get("inquiries", {}).values():
        for key, ref in row.get("sources", {}).items():
            pending.append(read(key, ref["rev"]))
    result = dict(id=target["id"], rev=target["rev"], historical=historical)
    if not historical and module(target) == "plan":
        result["current_work"] = _followups(target, graph, read)
        pending.extend(read(key) for key in result["current_work"]["analyses"])

    selected = {}
    while pending:
        note = pending.popleft()
        ref = note["id"], note["rev"]
        if ref in selected:
            continue
        if not visible(*ref):
            raise ValueError("Private material cannot supply progress evidence")
        selected[ref] = note
        pending.extend(read(k, v) for k, v in note["depends"].items())

    changes = impact.scan(graph) if not historical else None
    reviews = panel.summaries(db, graph, {k for k, _ in selected}) if not historical else []

    @lru_cache(maxsize=None)
    def upstream(key, rev):
        return {key}.union(*(upstream(k, v) for k, v in read(key, rev)["depends"].items()))

    records = {}
    for ref, note in selected.items():
        key = note["id"]
        alerts = [dict(source=a["source"], reason=a["reason"]) for a in impact.holds(changes, key)] if changes else []
        objections = [dict(id=p["id"], target=p["target"], blocking=p["blocking"], pending=p["pending"])
                      for p in reviews if (p["blocking"] or p["pending"]) and p["target"] in upstream(*ref)]
        records[ref] = _record(note, read, graph, evaluate, root, historical, alerts, objections)
    if "current_work" in result:
        work = result["current_work"]
        execution = records[target["id"], target["rev"]]["execution"]
        execution.update(state="runs_reported" if work["covered"] == execution["expected"] else "coverage_open",
                         covered=work["covered"])
    return dict(result, records=list(records.values()), questions=_questions(target, graph, read, records, historical),
                scope="执行取自当时记录。复算仅覆盖列出的判据和数字。答案按原问与原件另核，"
                      "分问不继承来源结论。历史查询不补入后来分析或验收。")
