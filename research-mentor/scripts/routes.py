"""Cross-route handoffs over versioned research notes, without a second focus stack."""
import benchmarks
import systematic
import theory
from guidance import module, public_work

EXTENSIONS = (theory, benchmarks, systematic)
KINDS = {"screen": "evidence"}
NAMES = set().union(*(extension.TITLES for extension in EXTENSIONS))
ANCHORS = {"theory": ("target", "object", "goal", "assumptions"),
           "systematic": ("scope", "criteria", "review_mode", "synthesis_plan", "search", "seeds"),
           "benchmark": ("construct", "unit", "gold", "metric", "quotas", "sampling", "rubric")}


def changed_protocol(note, old):
    name = module(note)
    return name in ANCHORS and module(old) == name and any(
        note["card"]["data"][k] != old["card"]["data"][k] for k in ANCHORS[name])


def validate(note, old, key, graph, read):
    name = module(note)
    if name not in NAMES:
        return
    data = note["card"]["data"]
    if not public_work(note) or (name == "screen" and note["kind"] != "evidence"):
        raise ValueError("Use research records. Screening batches are background evidence.")
    if changed_protocol(note, old) and (not note["reason"].strip() or note["reason"] == old["reason"]):
        raise ValueError("Explain the revised target, assumptions or protocol in reason")
    if name == "theory":
        theory.validate(note, read)
    elif name == "benchmark":
        benchmarks.validate(data, note["files"])
    else:
        systematic.validate(note, read)
    if name == "screen":
        protocol = data["protocol"]
        if module(old) == "screen":
            original = old["card"]["data"]["protocol"]
            if original != protocol:
                raise ValueError("Use a new batch ID for a different protocol")
            if (read(protocol, old["depends"][protocol])["basis"] != graph.notes[protocol]["basis"]
                    and (not note["reason"].strip() or note["reason"] == old["reason"])):
                raise ValueError("Re-screen and document the protocol change in reason")
        sources = {systematic.identity(r["source"]) for r in data["records"]}
        for sibling in graph.children.get(protocol, {}):
            other = graph.notes[sibling]
            if sibling == key or module(other) != "screen" or graph.check(other):
                continue
            batch = other["card"]["data"]
            if batch["protocol"] == protocol and any(systematic.identity(r["source"]) in sources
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
    result = systematic.flow(graph.notes[key], batches, read)
    return dict(result, batches=[b["id"] for b in batches], stale_batches=stale)


def inspect(key, graph, read, root, predictions=None, split="test"):
    note = graph.notes[key]
    name = module(note)
    if name not in NAMES:
        raise ValueError("Use a theory, benchmark, systematic, screen or synthesis ID")
    if predictions is not None and name != "benchmark":
        raise ValueError("Predictions are supported for benchmarks only")
    result = dict(id=key, rev=note["rev"], module=name, review=graph.check(note))
    if result["review"]:
        return dict(result, next="recheck_sources", blockers=["stale"])
    data = note["card"]["data"]
    if name == "theory":
        view = theory.inspect(data)
    elif name == "benchmark":
        view = benchmarks.inspect(root, note, predictions, split)
    elif name == "synthesis":
        bound = systematic.parents(note, read)
        view = systematic.flow(bound[data["protocol"]], [b for b in bound.values() if module(b) == "screen"], read)
        view.update(entries=data["entries"], inference=data["inference"],
                    next="check_heterogeneity" if data["entries"] else "report_empty")
    else:
        protocol = key if name == "systematic" else data["protocol"]
        view = screening(protocol, graph, read)
        view["protocol"] = protocol
        if name == "screen":
            view["batch_pending"] = [r for r in view["queue"] if key in r["batches"]]
            view["next"] = view["batch_pending"][0] if view["batch_pending"] else "review_batch"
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
        if module(note) not in NAMES or module(note) == "screen":
            continue
        try:
            if resume and "benchmark_hint" in note and not graph.check(note):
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
