"""Locate recorded uses of research material. Neither links nor prior judgments prove a claim."""
from collections import defaultdict, deque

from cards import source_identity
from guidance import module, public_work


# Keep original field names. In particular, a claim's support level, an analysis
# conclusion and a proof step are three different assertions by their authors.
FIELDS = {
    "idea": ("origin", "hypothesis", "rival", "test"),
    "reading": ("source", "version", "access", "evidence"),
    "overlap": ("comparisons",),
    "transfer": ("paper", "at", "mechanism", "breaks"),
    "plan": ("hypothesis", "split", "controls", "metric", "arms"),
    "run": ("plan", "arm", "slot", "inputs", "execution", "artifact"),
    "analysis": ("runs", "metric", "contrast", "quality", "test_role", "conclusion", "judgment", "limit"),
    "claim": ("statement", "basis", "support", "limit"),
    "figure": ("purpose", "source", "artifact", "caption"),
    "paper": ("sections", "boundary"),
    "revision": ("review_id", "responses"),
    "review": ("scope", "issues"),
    "signal": ("source_id", "target_id", "at", "relation", "why"),
    "theory": ("target", "boundary", "assumptions", "steps"),
    "benchmark": ("construct", "unit", "gold", "manifest", "blindspot"),
    "synthesis": ("entries", "inference", "limitations"),
}


def _ref(note):
    return dict(id=note["id"], rev=note["rev"])


def _questions(note):
    return note.get("intent", {}).get("inquiries", {})


def _inquiries(target, read):
    """Only expand the requested task's pointers. They never become depends."""
    result = {}
    for name, row in _questions(target).items():
        sources = row.get("sources", {})
        materials = []
        for item in row.get("materials", []):
            key = item.get("source")
            if key:
                ref = sources[key]
                source = read(key, ref["rev"])
                item = dict(item, source_rev=ref["rev"])
                if module(source) == "reading":
                    rows = source["card"]["data"]["evidence"]
                    # An absent or ambiguous match needs the original passage.
                    item["matching_rows"] = [i for i, r in enumerate(rows, 1) if r["at"] == item["at"]]
            materials.append(item)
        result[name] = dict(question=row["question"], sources=sources, materials=materials)
    return result


def _signals(targets, graph, read, file_state):
    """Separate current assessments of an input from what the original work cited."""
    rows, directions = [], defaultdict(lambda: defaultdict(list))
    for key in sorted({k for name in targets for k in graph.children.get(name, {})}):
        note = graph.notes[key]
        if module(note) != "signal" or not public_work(note):
            continue
        data = note["card"]["data"]
        target, source = data["target_id"], data["source_id"]
        if target not in targets:
            continue
        bound = read(target, note["depends"][target])
        origin = read(source, note["depends"][source])
        if not public_work(bound) or not public_work(origin):
            continue
        matches = bound["basis"] in targets[target]
        rows.append(dict(**_ref(note), **data, target_rev=bound["rev"], source_rev=origin["rev"],
                         same_target_basis=matches, source_current_rev=graph.notes[source]["rev"],
                         source_basis_changed=origin["basis"] != graph.notes[source]["basis"],
                         source_files={p: file_state(p, h) for p, h in origin["files"].items()}))
        if matches:
            directions[target, bound["basis"]][data["relation"]].append(key)
    compare = [dict(target_id=name, target_basis=basis, supports=d["supports"], contradicts=d["contradicts"])
               for (name, basis), d in directions.items() if "supports" in d and "contradicts" in d]
    return rows, compare


def _consumers(target, graph, read):
    """Find direct uses from the source side, without importing unrelated claims."""
    key = target["id"]
    result = []
    for other in graph.notes.values():
        if not public_work(other):
            continue
        pointers = {}
        for name, row in _questions(other).items():
            ref = row.get("sources", {}).get(key)
            if ref:
                uses = [m for m in row.get("materials", []) if m.get("source") == key and "use" in m]
                pointers[name] = dict(ref, uses=uses, same_basis=read(key, ref["rev"])["basis"] == target["basis"])
        rev = other["depends"].get(key)
        if not rev and not pointers:
            continue
        item = dict(**_ref(other), module=module(other), bound_rev=rev, pointers=pointers)
        if rev:
            item["same_basis"] = read(key, rev)["basis"] == target["basis"]
            data = other.get("card", {}).get("data", {})
            if module(other) == "analysis":
                item["observations"] = [r for r in data["runs"] if r["run"] == key]
            elif module(other) == "signal" and data["source_id"] == key:
                item["assessment"] = dict(data, target_rev=other["depends"][data["target_id"]])
        result.append(item)
    return result


def recover(target, graph, read, file_state):
    if not public_work(target):
        raise ValueError("Use a public research record, not private guidance")
    key = target["id"]
    questions = _inquiries(target, read)
    pending = deque([target])
    inputs, papers, files = defaultdict(list), defaultdict(list), defaultdict(list)
    for name, row in questions.items():
        for source, ref in row["sources"].items():
            pending.append(read(source, ref["rev"]))
            inputs[source, ref["rev"]].append(dict(inquiry=name, at=ref["at"]))

    records, visited, targets = [], set(), defaultdict(set)
    while pending:
        note = pending.popleft()
        name, rev = note["id"], note["rev"]
        if (name, rev) in visited or not public_work(note):
            continue
        visited.add((name, rev))
        targets[name].add(note["basis"])
        latest = graph.notes[name]
        kind = module(note)
        data = note.get("card", {}).get("data", {})
        recorded = {k: data[k] for k in FIELDS.get(kind, ()) if k in data}
        if kind == "reading":
            identity = source_identity(data["source"])
            if identity not in ("", "?", "-"):
                papers[identity].append(_ref(note))

        depends = {}
        for parent, version in note["depends"].items():
            upstream = read(parent, version)
            if public_work(upstream):
                depends[parent] = version
                inputs[parent, version].append(_ref(note))
                pending.append(upstream)
        states = {}
        for path, digest in note["files"].items():
            states[path] = file_state(path, digest)
            files[digest].append(dict(**_ref(note), path=path))
        records.append(dict(**_ref(note), module=kind, question=note["question"], location=note["location"],
                            finding=note["finding"], recorded=recorded, files=states, depends=depends,
                            current_rev=latest["rev"], basis=note["basis"],
                            basis_changed=note["basis"] != latest["basis"],
                            has_excluded_inputs=len(depends) != len(note["depends"])))

    # Reverse links reflect the current index, never the historical author's knowledge.
    signals, compare = _signals(targets, graph, read, file_state)
    latest = graph.notes[key]
    related = sorted(k for k in target.get("related", []) if public_work(graph.notes[k]))
    return dict(**_ref(target), records=records, inquiries=questions, related=related,
                current_related=sorted(k for k in graph.related.get(key, ()) if public_work(graph.notes[k])),
                inquiries_changed=_questions(target) != _questions(latest),
                shared_inputs=[dict(id=k, rev=v, references=refs) for (k, v), refs in inputs.items()
                               if len(refs) > 1],
                shared_sources=[r for r in papers.values() if len(r) > 1],
                shared_files=[r for r in files.values() if len(r) > 1],
                current_consumers=_consumers(target, graph, read), current_signals=signals, compare_signals=compare,
                scope="记录按引用版本展开。分问指针和导航不证明使用。另列当前反向引用与复核意见，"
                      "不倒填原稿。共用来源、相反意见和指纹只提示回查，不能代替原件或科学判断。")
