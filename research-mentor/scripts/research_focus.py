"""Versioned task intentions and read-only clues for resolving a research request.

An intent describes the work. It never grants permissions, chooses a project or
creates a scientific evidence edge. Only explicit parent revisions inherit scope.
"""
import criteria
import inquiries
import routes
from guidance import public_work
from portfolio import bound_ideas, validate_targets

TEXT = {"subject", "purpose", "goal", "non_goals", "audience"}


def _text(value):
    return isinstance(value, str) and value.strip() not in {"", "?", "-"}


def _lineage(key, intent, read):
    """Return nearest parent first, following saved revisions even across edits."""
    seen = {key}
    parents = []
    while "parent" in intent:
        link = intent["parent"]
        if (not isinstance(link, dict) or link.keys() != {"id", "rev"}
                or not _text(link["id"]) or type(link["rev"]) is not int or link["rev"] < 1):
            raise ValueError("Specify a parent task id and positive revision")
        if link["id"] in seen:
            raise ValueError("Circular research scope")
        seen.add(link["id"])
        parent = read(link["id"], link["rev"])
        if parent["kind"] != "task" or not parent.get("intent"):
            raise ValueError("Only a task with recorded intent can supply scope")
        parents.append(parent)
        intent = parent["intent"]
    return parents


def _inherit(parents):
    scope = {}
    for parent in reversed(parents):
        scope.update(parent["intent"].get("scope", {}))
    return scope


def validate_intent(key, note, old, patch, read):
    intent = note.get("intent")
    if old.get("intent") and old["question"] != note["question"] and "intent" not in patch:
        raise ValueError("Recheck intent when changing the question. Resupply it or clear with {}")
    if not intent:
        return
    if "intent" not in patch and "card" in patch:
        if "inquiries" in intent and routes.changed_protocol(note, old):
            raise ValueError("Recheck inquiries after changing assumptions or protocol")
        if intent.keys() & {"targets", "inquiries"} and _card_focus(old, read) != _card_focus(note, read):
            raise ValueError("Recheck the card's targets and inquiries. Resupply intent or clear with {}")
    extra = {"origin", "at", "scope", "parent", "exceptions", "targets", "inquiries"}
    if note["kind"] != "task" or intent.keys() - TEXT - extra:
        raise ValueError("Use supported intent fields on a research task only")
    if intent.get("origin") not in ("researcher", "material") or not _text(intent.get("at")):
        raise ValueError("Attribute the stated intent to researcher or material with a location (at)")
    if any(not _text(intent[k]) for k in TEXT & intent.keys()):
        raise ValueError("Use nonempty text for known intent fields and omit unknowns")
    if "inquiries" in intent:
        inquiries.validate(key, intent["inquiries"], read)
    criteria.preserve(old.get("intent", {}).get("inquiries", {}), intent.get("inquiries", {}))
    if "targets" in intent:
        if "purpose" not in intent:
            raise ValueError("Describe what this work is for when specifying targets")
        validate_targets(intent["targets"], read)
    scope, exceptions = intent.get("scope", {}), intent.get("exceptions", {})
    for mapping in (scope, exceptions):
        if not isinstance(mapping, dict) or any(
                not _text(k) or k.strip() != k or not _text(v) for k, v in mapping.items()):
            raise ValueError("Use named scope axes and nonempty values or approval locations")
    if not (TEXT & intent.keys() or scope or "parent" in intent or "inquiries" in intent):
        raise ValueError("Specify at least one intent detail or parent task")
    parents = _lineage(key, intent, read)
    inherited = _inherit(parents)
    changed = {k for k in scope.keys() & inherited.keys() if scope[k] != inherited[k]}
    if changed != exceptions.keys():
        raise ValueError("Cite researcher approval in exceptions exactly for changed inherited axes")


def resolve_intent(note, read):
    """Preserve the bound scope. Never silently adopt a parent's new conditions."""
    intent = note["intent"]
    parents = _lineage(note["id"], intent, read)
    if not parents:
        return intent
    chain = []
    for parent in parents:
        latest = read(parent["id"])
        entry = dict(id=parent["id"], rev=parent["rev"], question=parent["question"])
        source = parent["intent"]
        if "non_goals" in source:
            entry["non_goals"] = source["non_goals"]
        if "purpose" in source or "goal" in source:
            entry.update({k: source[k] for k in ("purpose", "goal", "origin", "at") if k in source})
        if (parent["question"], parent["intent"]) != (latest["question"], latest.get("intent")):
            entry["review_rev"] = latest["rev"]
        chain.append(entry)
    return dict(intent, scope={**_inherit(parents), **intent.get("scope", {})}, lineage=chain)


def inquiry_review(bound, name, read, check):
    """Check the bound question and shared scope without pulling in unrelated siblings."""
    def relevant(intent):
        if not name:
            return intent
        row = intent.get("inquiries", {}).get(name)
        return dict(intent, inquiries={name: row})

    if relevant(bound.get("intent", {})) != relevant(read(bound["id"]).get("intent", {})):
        return ["inquiry_changed"]
    if bound.get("intent"):
        focused = relevant(resolve_intent(bound, read))
        view = inquiries.inspect(bound, focused, read, check)
        if view["changed_parents"] or any(row["material_state"] == "recheck"
                                          for row in view["inquiries"].values()):
            return ["inquiry_needs_review"]
    return []


def participation(note, read, check):
    """Resume one private decision without publishing the student's answer."""
    data = note["card"]["data"]
    task = data["task"]
    rev = note["depends"][task]
    name = data.get("inquiry")
    review = list(check(note))
    review.extend(inquiry_review(read(task, rev), name, read, check))
    if review:
        turn = "recheck"
    elif data["answer_shown"] == "shown":
        turn = "revisit"
    elif "unknown" in (data["answer_shown"], data["hint_level"]):
        turn = "clarify"
    elif data["participation"] == "hint_only":
        turn = "hint_only"
    elif "student_attempt" in data:
        turn = "compare"
    else:
        turn = "invite"
    return dict(task_rev=rev, inquiry=name, participation=data["participation"], turn=turn, review=review)


# Keep the card's own terms. A hypothesis or a figure's purpose is not a user decision.
FOCUS_FIELDS = {
    "survey": ("scope",), "reading": ("title", "source", "version"),
    "idea": ("hypothesis",), "overlap": ("scope",),
    "plan": ("hypothesis", "prediction", "rival", "unit", "split", "metric", "controls", "criterion",
             "success", "stop", "dataset", "exposure", "rules", "arms", "contrasts"),
    "analysis": ("contrast", "metric", "test_role"),
    "diagnosis": ("symptom",), "improvement": ("bottleneck", "guardrail"),
    "claim": ("statement",), "paper": ("problem", "boundary", "reader"), "figure": ("purpose",),
    "review": ("scope",), "revision": ("review_id", "round"),
    "theory": ("object", "target", "goal"), "benchmark": ("construct", "unit"),
    "systematic": ("scope",), "synthesis": ("protocol", "grouping"),
}


def _run_purpose(run, read):
    data = run["card"]["data"]
    key = data["plan"]
    fields = dict(plan=key, arm=data["arm"])
    if key == "?" or key not in run["depends"] or not public_work(run):
        return fields
    plan = read(key, run["depends"][key])
    if not public_work(plan):
        return fields
    detail = plan["card"]["data"]
    for arm in detail["arms"]:
        if arm["arm"] == data["arm"]:
            fields["bound_plan"] = dict(id=key, rev=plan["rev"], question=plan["question"],
                                        hypothesis=detail["hypothesis"], rival=detail["rival"],
                                        controls=detail["controls"],
                                        change=arm["change"], purpose=arm["purpose"])
            break
    return fields


def _card_focus(note, read, *, compact=False):
    card = note.get("card", {})
    module, data = card.get("type"), card.get("data", {})
    fields = {k: data[k] for k in FOCUS_FIELDS.get(module, ()) if k in data}
    if module == "run":
        fields.update(_run_purpose(note, read))
    elif module == "analysis" and not compact:
        # A comparison may combine runs of different plans. Use both bound edges.
        runs = []
        for row in data["runs"]:
            key = row["run"]
            rev = note["depends"][key]
            runs.append(dict(run=key, rev=rev, role=row["role"], **_run_purpose(read(key, rev), read)))
        fields["run_purposes"] = runs
    if compact:
        # Do not expand every arm and evidence chain on a multi-task landing.
        fields.pop("arms", None)
        fields.pop("rules", None)
        fields.pop("contrasts", None)
    return fields


def bound_plans(note, read, check):
    """Expand only plans used by these runs, once per saved plan revision."""
    name = note.get("card", {}).get("type")
    if name not in {"analysis", "run"}:
        return []
    focus = note.get("focus_fields") or _card_focus(note, read)
    plans = {}
    for run in focus.get("run_purposes", [focus]):
        link = run.get("bound_plan")
        if not link:
            continue
        key, rev = link["id"], link["rev"]
        if (key, rev) not in plans:
            plan, latest = read(key, rev), read(key)
            data = plan["card"]["data"]
            current = latest["card"]["data"]
            changed = sorted(k for k in data.keys() | current.keys() if data.get(k) != current.get(k))
            if plan["question"] != latest["question"]:
                changed.append("question")
            if plan.get("intent") != latest.get("intent"):
                changed.append("intent")
            review = check(latest) if plan["basis"] == latest["basis"] else [f"{key}: v{rev} -> v{latest['rev']}"]
            item = dict(id=key, rev=rev, current_rev=latest["rev"], question=plan["question"],
                        changed=changed, review=review, runs=[], **data)
            if plan.get("intent", {}).get("inquiries"):
                item["inquiry"] = inquiries.inspect(plan, resolve_intent(plan, read), read, check)
            plans[key, rev] = item
        plans[key, rev]["runs"].append(dict(id=run.get("run", note["id"]), rev=run.get("rev", note["rev"]),
                                           arm=run["arm"]))
    return list(plans.values())


def focus_fields(note, read, *, compact=False):
    fields = _card_focus(note, read, compact=compact)
    if not compact and note["kind"] == "task":
        ideas = bound_ideas(note, read)
        if ideas:
            fields["idea_links"] = sorted(ideas)
    if note.get("intent"):
        intent = resolve_intent(note, read)
        if compact and "inquiries" in intent:
            rows = {name: {k: v for k, v in row.items() if k in {"question", "route", "role"}}
                    for name, row in intent["inquiries"].items()}
            intent = dict(intent, inquiries=rows)
        fields["intent"] = intent
    return fields


def differences(previous, current):
    """Only report what differs. Deciding whether it matters is up to the mentor."""
    changed = [k for k in ("question", "module", "location", "next_step") if previous[k] != current[k]]
    old, new = previous["focus_fields"], current["focus_fields"]
    for key in sorted(old.keys() | new.keys()):
        if old.get(key) == new.get(key):
            continue
        if key != "intent":
            changed.append(key)
            continue
        before, after = old.get(key, {}), new.get(key, {})
        changed.extend(f"intent.{k}" for k in sorted(before.keys() | after.keys())
                       if k not in {"scope", "inquiries"} and before.get(k) != after.get(k))
        a, b = before.get("inquiries", {}), after.get("inquiries", {})
        changed.extend(f"intent.inquiries.{k}" for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k))
        a, b = before.get("scope", {}), after.get("scope", {})
        changed.extend(f"intent.scope.{k}" for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k))
    return changed
