"""Cross-route handoffs over versioned research notes, without a second focus stack."""
import benchmarks
import systematic
import theory
from guidance import module, public_work

EXTENSIONS = (theory, benchmarks, systematic)


def _registry(extensions):
    """Register only bundled code. A card type must have one explicit owner."""
    owners = {}
    for ext in extensions:
        if not all(callable(getattr(ext, op, None)) for op in ("validate_route", "inspect_route")):
            raise ValueError(f"Missing route handlers in {ext.__name__}")
        if (not ext.TITLES or ext.TITLES.keys() != ext.FIELDS.keys()
                or ext.TITLES.keys() != ext.TABLES.keys()
                or not ext.ANCHORS.keys() <= ext.TITLES.keys()
                or not getattr(ext, "KINDS", {}).keys() <= ext.TITLES.keys()):
            raise ValueError(f"Inconsistent route schemas in {ext.__name__}")
        if any(value not in ext.LABELS for options in ext.CODES.values() for value in options):
            raise ValueError(f"Missing route labels in {ext.__name__}")
        for name in ext.TITLES:
            if name in owners:
                raise ValueError(f"Duplicate route type: {name}")
            fields = ext.FIELDS[name].keys() | ext.TABLES[name].keys()
            # Shared verification consumes these names as paired CSV recipes.
            if fields & {"numbers", "rules"} or ext.FIELDS[name].keys() & ext.TABLES[name].keys():
                raise ValueError(f"Reserved or ambiguous route fields for {name}")
            if not set(ext.ANCHORS.get(name, ())) <= fields:
                raise ValueError(f"Unknown protocol field for {name}")
            owners[name] = ext
    return owners


OWNERS = _registry(EXTENSIONS)
NAMES = frozenset(OWNERS)
KINDS = {name: kind for ext in EXTENSIONS for name, kind in getattr(ext, "KINDS", {}).items()}
FOCUS_TYPES = NAMES - {name for name, kind in KINDS.items() if kind == "evidence"}
ANCHORS = {name: fields for ext in EXTENSIONS for name, fields in ext.ANCHORS.items()}


def changed_protocol(note, old):
    name = module(note)
    return name in ANCHORS and module(old) == name and any(
        note["card"]["data"][k] != old["card"]["data"][k] for k in ANCHORS[name])


def validate(note, old, key, graph, read):
    name = module(note)
    if name not in NAMES:
        return
    if not public_work(note) or (name in KINDS and note["kind"] != KINDS[name]):
        raise ValueError("Use research records and keep background evidence separate")
    if changed_protocol(note, old) and (not note["reason"].strip() or note["reason"] == old["reason"]):
        raise ValueError("Explain the revised target, assumptions or protocol in reason")
    OWNERS[name].validate_route(note, old, key, graph, read)


def inspect(key, graph, read, root, predictions=None, split="test"):
    note = graph.notes[key]
    name = module(note)
    if name not in NAMES:
        raise ValueError("Use a research route ID: " + ", ".join(OWNERS))
    if predictions is not None and name != "benchmark":
        raise ValueError("Predictions are supported for benchmarks only")
    result = dict(id=key, rev=note["rev"], module=name, review=graph.check(note))
    if result["review"]:
        return dict(result, next="recheck_sources", blockers=["stale"])
    view = OWNERS[name].inspect_route(key, graph, read, root, predictions, split)
    if (not isinstance(view, dict) or result.keys() & view.keys()
            or view.keys() & {"root", "enabled", "window_bound", "routes", "alerts", "panels", "handoff"}
            or not isinstance(view.get("blockers"), list) or not view.get("next")):
        raise ValueError(f"Invalid route view for {name}")
    return dict(result, **view)


def compact(view):
    first = view["next"]
    if isinstance(first, dict) and "ids" in first:
        first = dict(first, ids=first["ids"][:3])
    return dict(next=first, blockers=len(view["blockers"]))


def benchmark_hint(root, note):
    """Keep the resume view small. Only reuse after verifying the bound digest."""
    try:
        return compact(benchmarks.inspect(root, note))
    except (ValueError, OSError):
        return dict(next="check_format", blockers=1)


def briefs(keys, graph, read, root, *, resume=False):
    from memory import Conflict
    result = []
    for key in keys:
        note = graph.notes[key]
        if module(note) not in FOCUS_TYPES:
            continue
        try:
            if resume and module(note) == "benchmark" and "benchmark_hint" in note and not graph.check(note):
                result.append(dict(id=key, module="benchmark", rev=note["rev"], review=[],
                                   **note["benchmark_hint"]))
                continue
            view = inspect(key, graph, read, root)
            result.append(dict(id=key, module=module(note), rev=note["rev"],
                               review=view["review"], **compact(view)))
        except (ValueError, OSError, Conflict) as error:
            result.append(dict(id=key, module=module(note), rev=note["rev"], next="check_format",
                               blockers=1, review=[str(error)]))
    return result


def reconcile_pending(audit):
    """A search can also be used independently or by another, incomplete review."""
    # Only reconcile using a bound synthesis. A historical protocol on its own
    # does not identify which screening decisions informed a manuscript.
    syntheses = {row["id"] for row in audit["routes"]
                 if row["module"] == "synthesis" and not row["blockers"]}
    protocols = {key for record in audit["records"]
                 if record["id"] in syntheses for key in record["depends"]}
    complete = {row["id"] for row in audit["routes"]
                if row["id"] in protocols and row["module"] == "systematic" and not row["blockers"]}
    if not complete:
        return
    consumers = {}
    for record in audit["records"]:
        for key, rev in record.get("depends", {}).items():
            consumers.setdefault((key, rev), set()).add(record["id"])

    def resolved(item):
        users = consumers.get((item["id"], item["rev"]))
        return item["code"] == "screen" and users and users <= complete

    audit["findings"] = [item for item in audit["findings"] if not resolved(item)]
