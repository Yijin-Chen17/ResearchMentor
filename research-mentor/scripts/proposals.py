"""A local proposal review is not project creation or an experiment authorization."""
import json

import impact
import panel
from guidance import module

ACTIONS = ("show", "open", "discuss", "recheck", "confirm", "pause", "decline", "withdraw")
PLAN = {"question", "contribution", "evidence", "alternative", "objection", "first_step", "budget", "stop"}
RESPONSE = {"source", "at", "quote"}
PERSONAL = {"discuss", "confirm", "pause", "decline", "withdraw"}


def _exists(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='proposals'").fetchone()


def _fields(data, keys, *, extra=()):
    if not isinstance(data, dict) or set(data) != keys | set(extra):
        raise ValueError("Expected proposal fields: " + ", ".join(sorted(keys | set(extra))))
    for k in keys:
        if not isinstance(data[k], str) or data[k].strip() in {"", "?", "-"}:
            raise ValueError("Missing proposal detail: " + k)


def _issues(state, graph, alerts, panels):
    value = graph.notes[state["plan"]["value"]]
    issues = list(graph.check(value))
    if value["basis"] != state["basis"]:
        issues.append("value_changed")
    if value["state"] in {"parked", "closed"} or graph.notes[state["idea"]]["state"] in {"parked", "closed"}:
        issues.append("inactive_candidate")
    for alert in alerts:
        if value["id"] in alert["affected"]:
            issues.append(alert["reason"])
    for review in panels:
        if review["target"] in state["sources"] and (review["blocking"] or review["pending"]):
            issues.append("panel:" + review["id"])
    return list(dict.fromkeys(issues))


def _view(state, graph, alerts, panels, current=True):
    issues = _issues(state, graph, alerts, panels)
    phase = state["phase"]
    return dict(idea=state["idea"], rev=state["rev"], phase=phase, plan_rev=state["plan_rev"],
                value=state["plan"]["value"], review=issues, current=current,
                can_handoff=bool(current and not issues and phase == "confirmed"))


def summaries(db, graph, alerts):
    if not _exists(db):
        return []
    rows = db.execute("""SELECT body FROM proposals JOIN
        (SELECT idea,MAX(rev) AS rev FROM proposals GROUP BY idea) USING(idea,rev)
        ORDER BY proposals.rowid DESC""")
    panels = panel.summaries(db, graph, graph.notes.keys())
    return [_view(json.loads(body), graph, alerts, panels) for body, in rows]


def _start(key, rev, data, graph):
    _fields(data, PLAN | {"value"}, extra={"value_rev"})
    value = graph.notes[data["value"]]
    if module(value) != "value" or value["card"]["data"]["idea"] != key:
        raise ValueError("Bind the value assessment for this exact idea")
    if type(data["value_rev"]) is not int or value["rev"] != data["value_rev"]:
        raise ValueError("Use the current value revision")
    edges = graph.trace(value["id"])["upstream"]
    sources = {value["id"]} | {edge["parent"] for edge in edges}
    return dict(idea=key, phase="discussion", plan=data, plan_rev=rev, basis=value["basis"],
                bindings=[{k: edge[k] for k in ("child", "parent", "bound_rev")} for edge in edges],
                sources={k: graph.notes[k]["rev"] for k in sorted(sources)})


def _respond(state, action, data, replies):
    extra = {"discuss": {"effect"}, "confirm": {"reply_to", "decision"}}.get(action, set())
    _fields(data, RESPONSE | extra)
    if data["source"] not in {"user_turn", "user_record"}:
        raise ValueError("Use a direct, located researcher response")
    if data["at"].strip() in replies:
        raise ValueError("This response was already recorded. Use a separate researcher turn.")
    if action == "confirm":
        if (state["phase"] != "confirmation" or data["reply_to"] != state.get("request")
                or data["decision"] != "confirm_project"):
            raise ValueError("Confirmation must answer the current post-review request")
        state.update(phase="confirmed", confirmation=data)
    elif action == "discuss":
        if state["phase"] != "discussion":
            raise ValueError("Open a revised proposal before a new discussion")
        state.update(phase="recheck", discussion=data)
    else:
        if (action == "withdraw") != (state["phase"] == "confirmed"):
            raise ValueError("Withdraw only a prior confirmation")
        if state["phase"] in {"paused", "declined", "withdrawn"}:
            raise ValueError("This review has already stopped")
        state.update(phase={"pause": "paused", "decline": "declined", "withdraw": "withdrawn"}[action],
                     response=data)


def _recheck(state, data, graph, rev):
    _fields(data, {"outcome", "check", "resolution", "risk", "mode", "change"})
    if state["phase"] != "recheck" or data["outcome"] not in {"pass", "revise", "hold"}:
        raise ValueError("Review only after the researcher discussion. Use pass, revise or hold.")
    if data["mode"] not in {"self", "external"} or data["change"] not in {"same_scope", "new_scope"}:
        raise ValueError("Identify review mode and changes in scope")
    if data["outcome"] == "pass":
        value = graph.notes[state["plan"]["value"]]["card"]["data"]
        if data["change"] != "same_scope" or value["verdict_next"] != "continue":
            raise ValueError("Reassess changes and discuss a viable plan before requesting confirmation")
        state["request"] = f"{state['idea']}@{state['plan_rev']}/review@{rev}"
        state["phase"] = "confirmation"
    else:
        state["phase"] = data["outcome"]
    state["recheck"] = data


def run(book, db, key, action, expected, data):
    from memory import Conflict, encode

    if action != "show" and (type(expected) is not int or expected < 0):
        raise ValueError("Supply the current proposal revision with --rev")
    if not _exists(db):
        if action != "open":
            raise KeyError(key)
        db.execute("""CREATE TABLE proposals (
            idea TEXT NOT NULL, rev INTEGER NOT NULL, action TEXT NOT NULL,
            saved TEXT DEFAULT CURRENT_TIMESTAMP, body TEXT NOT NULL, PRIMARY KEY(idea,rev))""")
    events = db.execute("SELECT rev,action,saved,body FROM proposals WHERE idea=? ORDER BY rev", (key,)).fetchall()
    current = len(events)
    graph = book._index(db)
    alerts = impact.scan(graph)["alerts"]
    panels = panel.summaries(db, graph, graph.notes.keys())
    if action == "show":
        rev = current if expected is None else expected
        if not 1 <= rev <= current:
            raise KeyError((key, rev))
        state = json.loads(events[rev-1][3])
        result = _view(state, graph, alerts, panels, current=rev == current)
        result.update(snapshot=state, history=[dict(rev=r, action=a, saved=t) for r, a, t, _ in events])
        return result
    if current != expected:
        raise Conflict(f"Proposal {key}: expected v{expected}, found v{current}")
    if not current and action != "open":
        raise ValueError("Start with an initial review")
    state = json.loads(events[-1][3]) if events else {}
    issues = _issues(state, graph, alerts, panels) if current else []
    if action == "open":
        if current and state["phase"] == "confirmed" and not issues:
            raise ValueError("This proposal is already confirmed")
        state = _start(key, current + 1, data, graph)
        issues = _issues(state, graph, alerts, panels)
    elif action in PERSONAL:
        used = {json.loads(body)["reply_at"] for _, a, _, body in events if a in PERSONAL}
        _respond(state, action, data, used)
        state["reply_at"] = data["at"].strip()
    elif action == "recheck":
        _recheck(state, data, graph, current + 1)
    else:
        raise ValueError("Unknown proposal action")
    if issues and action not in {"pause", "decline", "withdraw"}:
        raise Conflict(issues)
    state["rev"] = current + 1
    db.execute("INSERT INTO proposals(idea,rev,action,body) VALUES(?,?,?,?)",
               (key, state["rev"], action, encode(state)))
    return dict(_view(state, graph, alerts, panels), snapshot=state)
