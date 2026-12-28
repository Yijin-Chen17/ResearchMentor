"""Read-only navigation across evidence dependencies and informal research links."""
from collections import defaultdict, deque

import guidance


def summary(note, review):
    fields = ("id", "rev", "question", "state", "kind", "location", "next_step")
    return dict({name: note[name] for name in fields}, review=review,
                module=note.get("card", {}).get("type"))


class Connections:
    def __init__(self, notes, check):
        self.notes = notes
        self.check = check
        self.children = defaultdict(dict)
        self.related = defaultdict(set)
        for key, note in notes.items():
            for parent, rev in note["depends"].items():
                self.children[parent][key] = rev
            for other in note.get("related", []):
                self.related[key].add(other)
                self.related[other].add(key)

    def item(self, key):
        note = self.notes[key]
        return summary(note, self.check(note))

    def nearby(self, key):
        # Keep the automatic handoff compact. Full directions and versions are in trace.
        neighbors = set(self.notes[key]["depends"]) | set(self.children[key]) | self.related[key]
        neighbors = {k for k in neighbors if guidance.module(self.notes[k]) not in guidance.PRACTICE}
        ordered = sorted(neighbors, key=lambda k: (not self.check(self.notes[k]),
                                                   self.notes[k]["state"] == "closed", k))
        return dict(context=[self.item(k) for k in ordered[:8]], context_count=len(ordered))

    def trace(self, key):
        def walk(upstream):
            queue = deque([key])
            seen = {key}
            result = []
            while queue:
                source = queue.popleft()
                edges = self.notes[source]["depends"] if upstream else self.children[source]
                for other, bound in sorted(edges.items()):
                    if other not in seen:
                        seen.add(other)
                        queue.append(other)
                    # Every edge retains its own bound revision, even on converging paths.
                    parent, child = (other, source) if upstream else (source, other)
                    result.append(dict(parent=parent, child=child, bound_rev=bound,
                                       current_rev=self.notes[parent]["rev"],
                                       basis_changed=bound < self.notes[parent]["basis"]))
            return result, seen

        upstream, parents = walk(True)
        downstream, children = walk(False)
        linked = sorted(self.related[key])
        nodes = parents | children | set(linked)
        return dict(id=key, records=[self.item(k) for k in sorted(nodes)], upstream=upstream,
                    downstream=downstream, related=linked)
