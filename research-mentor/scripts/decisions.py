"""Recover recorded choices and source boundaries. No history grants permission."""
from datetime import date

from guidance import module, public_work
from research_focus import inquiry_review


REQUIRED = {"status", "source", "at", "scope", "proposed_by"}
OPTIONAL = {"target", "decided_at", "alternative", "affects", "revisit", "limit"}
PERSONAL = {"confirmed", "paused", "rejected", "withdrawn"}
RESOLVED = PERSONAL | {"delegated"}
SOURCES = {"user_turn", "user_record", "mentor", "report", "artifact"}


def _text(value):
    return isinstance(value, str) and value.strip() not in {"", "?", "-"}


def _data(note):
    return note.get("card", {}).get("data", {})


def _choice(note):
    """Distinguish a new choice from routine edits such as updated spending."""
    data = _data(note)
    if module(note) == "contract":
        return {k: data[k] for k in ("primary", "problem", "criterion", "comparator", "cap", "resource")}
    if module(note) == "direction":
        return {k: data[k] for k in ("choice", "objective", "verdict_next", "stop_rule", "resources")}
    return {"question": note["question"], "finding": note["finding"]}


def _target(key, ref, read):
    if (not isinstance(ref, dict) or not {"id", "rev"} <= ref.keys() <= {"id", "rev", "inquiry"}
            or not _text(ref["id"]) or ref["id"] == key or type(ref["rev"]) is not int
            or not 0 < ref["rev"] < 2**63):
        raise ValueError("Point to a separate research record and revision")
    bound = read(ref["id"], ref["rev"])
    if not public_work(bound):
        raise ValueError("Private coaching and meeting records cannot be decision targets")
    if "inquiry" in ref and (not _text(ref["inquiry"])
                             or ref["inquiry"] not in bound.get("intent", {}).get("inquiries", {})):
        raise ValueError("Use the exact inquiry on the referenced version")


def validate(key, note, old, patch, read):
    if note["kind"] != "decision" or module(note) not in (None, "contract", "direction"):
        raise ValueError("Use a decision note, contract or direction for decision provenance")
    item = note["decision"]
    if (not REQUIRED <= item.keys() <= REQUIRED | OPTIONAL
            or not all(_text(item[k]) for k in item.keys() - {"target"})):
        raise ValueError("Provide status, source, at, scope and proposed_by. Omit unknown optional fields")
    status = item["status"]
    if (status not in RESOLVED | {"advice", "intent", "unresolved", "conflict"}
            or item["source"] not in SOURCES
            or item["proposed_by"] not in {"mentor", "researcher", "other", "unknown"}):
        raise ValueError("Unknown decision status, source or proposer")
    if status in RESOLVED | {"intent"} and item["source"] not in {"user_turn", "user_record"}:
        raise ValueError("Locate the researcher's own words before attributing a choice or intent")
    if status == "advice" and item["source"] != "mentor":
        raise ValueError("Use the original mentor recommendation or leave attribution unresolved")
    if status == "delegated" and "limit" not in item:
        raise ValueError("Record the explicit boundary of the delegated choice")
    if "decided_at" in item:
        date.fromisoformat(item["decided_at"])
    if "target" in item:
        _target(key, item["target"], read)
    if any(not public_work(read(k, rev)) for k, rev in note["depends"].items()):
        raise ValueError("Use public research evidence for decision provenance")
    if module(note):
        allowed = {"advice": {"advice"}, "delegated": {"delegated"}, "researcher": {"confirmed"}}
        if status not in allowed[_data(note)["authority"]]:
            raise ValueError("Match the card authority. Keep other states in a separate decision note")

    prior = old.get("decision")
    if not prior:
        return
    before, after = prior.get("target", {}), item.get("target", {})
    if before and any(before.get(k) != after.get(k) for k in ("id", "inquiry")):
        raise ValueError("Keep the decision target and inquiry or start a separate record")
    if prior["status"] in RESOLVED and status not in RESOLVED | {"conflict"}:
        raise ValueError("Keep the prior choice. Record a new suggestion separately")
    changed = _choice(old) != _choice(note) or any(
        prior.get(k) != item.get(k) for k in ("status", "scope", "target", "limit"))
    if module(note) == "contract":
        primary = _data(note)["primary"]
        if primary in old["depends"]:
            original = read(primary, old["depends"][primary])
            changed |= original["basis"] != read(primary, note["depends"][primary])["basis"]
    if changed and "decision" not in patch:
        raise ValueError("Recheck attribution and scope when the choice changes")
    if changed and status in RESOLVED and prior["at"].strip() == item["at"].strip():
        raise ValueError("Locate the distinct decision for this change. Never carry the earlier approval forward")


def _target_review(ref, read, check):
    original = read(ref["id"], ref["rev"])
    latest = read(ref["id"])
    if original["basis"] != latest["basis"]:
        return ["target_changed"]
    return list(check(latest)) + inquiry_review(original, ref.get("inquiry"), read, check)


def _snapshot(note, graph, read):
    """Present the recorded attribution separately from the current evidence check."""
    data = _data(note)
    item = note.get("decision")
    row = dict(rev=note["rev"], saved=note["saved"], question=note["question"],
               finding=note["finding"], reason=note["reason"] or None, location=note["location"],
               evidence={k: v for k, v in note["depends"].items() if public_work(read(k, v))},
               files=list(note["files"]))
    if module(note) == "contract":
        primary = data["primary"]
        row["contract"] = dict(_choice(note), change=data["change"], seen=data["seen"],
                               primary_basis=read(primary, note["depends"][primary])["basis"],
                               spent=data["spent"], candidates=data["candidates"])
    if module(note) == "direction":
        row["direction"] = dict(_choice(note), alternatives=data["alternatives"],
                                evidence=data["evidence"], checkpoint=data["checkpoint"])
    if "authority" in data:
        row["declared_authority"] = data["authority"]
    if not item:
        # Never derive personal confirmation from a closed task or a legacy label.
        row.update(status="advice" if data.get("authority") == "advice" else "unverified",
                   decided_by=None, provenance=None)
    else:
        status = item["status"]
        actor = "researcher" if status in PERSONAL else "mentor" if status == "delegated" else None
        row.update(status=status, decided_by=actor, provenance=item)
        if "target" in item:
            row["target_review"] = _target_review(item["target"], read, graph.check)
    return row


def _history(note, graph, read, bound):
    timeline = []
    previous = {}
    for rev in range(1, note["rev"] + 1):
        version = read(note["id"], rev)
        if version["basis"] != rev or not public_work(version):
            continue
        row = _snapshot(version, graph, read)
        fields = dict(_choice(version), reason=row["reason"], evidence=row["evidence"],
                      files=version["files"], **version.get("decision", {}))
        if "contract" in row:
            fields.update(row["contract"])
        if "direction" in row:
            fields.update(alternatives=row["direction"]["alternatives"],
                          assessment=row["direction"]["evidence"])
        if "declared_authority" in row:
            fields["authority"] = row["declared_authority"]
        row["changed"] = sorted(k for k in fields.keys() | previous.keys()
                                if previous and fields.get(k) != previous.get(k))
        # An updated receipt or revised rationale is not a new personal choice.
        choice_fields = _choice(version).keys() | {"authority", "primary_basis", "status", "scope", "target", "limit"}
        row["choice_changed"] = bool(choice_fields.intersection(row["changed"]))
        timeline.append(row)
        previous = fields
    review = list(graph.check(note))
    review.extend(timeline[-1].get("target_review", []))
    bindings = []
    for rev in sorted(bound):
        source = read(note["id"], rev)
        bindings.append(dict(rev=rev, basis=source["basis"], changed=source["basis"] != note["basis"]))
    return dict(id=note["id"], rev=note["rev"], module=module(note), state=note["state"],
                review=review, bound=bindings, timeline=timeline)


def recover(key, graph, read):
    """Inspect just this question and its direct references, not the whole decision graph."""
    target = read(key)
    if not public_work(target):
        raise ValueError("Use a public research record")
    targets = target.get("intent", {}).get("targets", {})
    records = []
    for other, note in graph.notes.items():
        if note["kind"] != "decision" or not public_work(note):
            continue
        links = []
        bound = set()
        if other == key:
            links.append("self")
        if other in target["depends"]:
            links.append("dependency")
            bound.add(target["depends"][other])
        if other in targets:
            links.append("contract")
            bound.add(targets[other]["rev"])
        if note.get("decision", {}).get("target", {}).get("id") == key:
            links.append("target")
        if other in graph.related.get(key, ()):
            links.append("related")
        if key in note["depends"]:
            links.append("cites")
        if links:
            records.append(dict(_history(note, graph, read, bound), links=links))
    # Exact matches are prompts to compare originals, never a winner by write order.
    groups = {}
    for record in records:
        last = record["timeline"][-1]
        item = last["provenance"] or {}
        ref = item.get("target")
        if ref:
            group = (ref["id"], ref.get("inquiry"), item["scope"], last["question"])
            groups.setdefault(group, []).append(record["id"])
    return dict(id=key, rev=target["rev"], review=graph.check(target), records=records,
                compare=[ids for ids in groups.values() if len(ids) > 1],
                scope="只读归属线索。登记、关联、执行和保存时间均不证明本人确认或当前授权。")
