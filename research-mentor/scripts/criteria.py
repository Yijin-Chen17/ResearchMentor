"""Recover stated criteria by question and target. Never infer them from outcomes."""
from datetime import date

from guidance import module, public_work


FACTS = {
    "problem", "motivation", "bottleneck", "contribution", "boundary", "non_goals", "constraints",
    "observation", "hypothesis", "rival", "prediction", "rival_prediction", "comparator", "conditions",
    "primary_metric", "secondary_metric", "success", "refutation", "uncertain", "protection", "stop",
    "rationale", "proposition", "assumptions", "eligibility", "exclusion",
}
CORE = ("problem", "hypothesis", "prediction", "comparator", "success", "stop")
SPECIAL = {"theory": ("proposition", "assumptions"),
           "systematic": ("problem", "eligibility", "exclusion")}
REQUIRED = {"kind", "origin", "at", "applies_to", "timing", "facts"}
OPTIONAL = {"basis", "decided_at", "seen_at", "reason", "affects", "ref"}


def _text(value):
    return isinstance(value, str) and value.strip() not in {"", "?", "-"}


def validate(key, events, read):
    if not isinstance(events, list) or not events:
        raise ValueError("Omit criteria when no original or later records are available")
    for e in events:
        if (not isinstance(e, dict) or not REQUIRED <= e.keys() or e.keys() - REQUIRED - OPTIONAL
                or any(not _text(e[k]) for k in e.keys() - {"facts", "ref"})):
            raise ValueError("Each criteria record needs kind, origin, at, applies_to, timing and facts")
        facts = e["facts"]
        if (not isinstance(facts, dict) or not facts or facts.keys() - FACTS
                or any(not _text(v) for v in facts.values())):
            raise ValueError("Supply known criteria fields only. Omit missing facts")
        kind, timing = e["kind"], e["timing"]
        if kind not in ("original", "amendment", "proposal", "finding"):
            raise ValueError("Separate original records, amendments, proposals and findings")
        if (e["origin"] not in ("researcher", "material", "mentor")
                or (e["origin"] == "mentor" and kind != "proposal")):
            raise ValueError("Mentor advice can only be a proposal")
        if e["applies_to"].strip() != e["applies_to"]:
            raise ValueError("Use an unpadded, stable target name")
        if kind == "amendment" and not {"reason", "affects"} <= e.keys():
            raise ValueError("Record the amendment reason and affected work")
        if timing not in ("before", "during", "after", "unknown", "conflict"):
            raise ValueError("Specify timing relative to first access to the target result")
        if timing != "unknown" and "basis" not in e:
            raise ValueError("Cite the order of events or the conflicting accounts in basis")
        if kind == "finding" and timing == "before":
            raise ValueError("A finding is not a prediction for the result that produced it")
        dates = {k: date.fromisoformat(e[k]) for k in ("decided_at", "seen_at") if k in e}
        if len(dates) == 2:
            decided, seen = dates["decided_at"], dates["seen_at"]
            if (timing == "before" and decided > seen) or (timing == "after" and decided < seen):
                raise ValueError("Timing contradicts dates. Recheck the source or record a conflict")
        if "ref" in e:
            ref = e["ref"]
            if (not isinstance(ref, dict) or ref.keys() != {"id", "rev"} or not _text(ref["id"])
                    or ref["id"] == key or type(ref["rev"]) is not int or not 0 < ref["rev"] < 2**63
                    or not public_work(read(ref["id"], ref["rev"]))):
                raise ValueError("Cite a separate public research record and its revision")


def preserve(previous, rows):
    """Old statements stay available even when the underlying rules change."""
    for name, row in previous.items():
        prior = row.get("criteria")
        if prior and rows.get(name, {}).get("criteria", [])[:len(prior)] != prior:
            raise ValueError("Keep earlier criteria on their question. Append corrections or amendments")


def changes(previous, latest):
    """Locate additions after a window's bookmark, without choosing a new objective."""
    old = previous.get("intent", {}).get("inquiries", {})
    new = latest.get("intent", {}).get("inquiries", {})
    changed = {}
    for name in sorted(old.keys() | new.keys()):
        before = old.get(name, {}).get("criteria", [])
        after = new.get(name, {}).get("criteria", [])
        if before != after:
            if before != after[:len(before)]:
                changed[name] = {"recheck_history": True}
            else:
                changed[name] = {"added": [dict(kind=e["kind"], applies_to=e["applies_to"],
                                                fields=sorted(e["facts"])) for e in after[len(before):]]}
    return changed


def _warnings(event, note, source):
    """Look for reasons to check the record, not evidence that a timing claim is true."""
    warnings = []
    if event["timing"] == "conflict":
        warnings.append("timing_conflict")
    if event["timing"] == "before":
        if "decided_at" in event and event["decided_at"] == event.get("seen_at"):
            warnings.append("same_day_check_order")
        for plan in (note, source):
            if module(plan) == "plan":
                data = plan["card"]["data"]
                if data.get("dataset") == event["applies_to"] and data.get("exposure") == "seen":
                    warnings.append("plan_reports_prior_access")
                    break
    if module(source) == "contract" and source["card"]["data"]["authority"] == "advice":
        if event["kind"] in ("original", "amendment"):
            warnings.append("unconfirmed_contract")
    return warnings


def inspect(row, note, read, pointer, review):
    """Return source records and a conservative index, never a pass/fail verdict."""
    targets = {}
    for index, e in enumerate(row["criteria"], 1):
        target = targets.setdefault(e["applies_to"], dict(records=[], amendments=[]))
        item = dict(e, index=index)
        source = note
        if "ref" in e:
            source = read(e["ref"]["id"], e["ref"]["rev"])
            item["source"] = pointer(e["ref"], e["at"])
        item["review"] = _warnings(e, note, source) + item.get("source", {}).get("review", [])
        target["records"].append(item)
        if e["kind"] == "amendment":
            target["amendments"].append(dict(index=index, fields=sorted(e["facts"])))

    for target in targets.values():
        original = [e for e in target["records"] if e["kind"] == "original"]
        before, conflicts, recheck = {}, [], []
        for field in sorted({k for e in original for k in e["facts"]}):
            entries = [e for e in original if field in e["facts"]]
            values = {e["facts"][field] for e in entries}
            times = {e["timing"] for e in entries} - {"unknown"}
            if len(values) > 1 or len(times) > 1 or "conflict" in times:
                conflicts.append(field)
            elif review or any(e["review"] for e in entries):
                recheck.append(field)
            elif times == {"before"}:
                before[field] = next(iter(values))
        expected = SPECIAL.get(row.get("route"), CORE)
        target.update(original_before=before, conflicts=conflicts, recheck=recheck,
                      unestablished=[k for k in expected if k not in before])
    return targets
