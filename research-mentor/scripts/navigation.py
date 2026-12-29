"""Conversation-local stacks. A frame references a note version, never a frozen verdict."""
import hashlib
import json


LIVE = {"open", "waiting"}

# Use the card's own terms. A recorded hypothesis, method or reader's question
# must never silently become the student's goal. Ordinary notes need no schema.
FOCUS_FIELDS = {
    "survey": ("scope",), "reading": ("title", "version"),
    "idea": ("hypothesis",), "overlap": ("scope",),
    "plan": ("hypothesis", "unit", "split", "metric"), "run": ("plan", "arm"),
    "analysis": ("contrast", "metric"), "diagnosis": ("symptom",),
    "improvement": ("bottleneck", "guardrail"), "claim": ("statement",),
    "paper": ("problem", "boundary"), "figure": ("purpose",),
    "review": ("scope",), "revision": ("review_id", "round"),
    "theory": ("object", "target", "goal"), "benchmark": ("construct", "unit"),
    "systematic": ("scope",), "synthesis": ("protocol", "grouping"),
}


def stack_ids(frames):
    return [key for key, _ in frames]


class Navigation:
    def __init__(self, db, window, read):
        self.db = db
        self.window = window
        self.read = read
        self.versioned = any(row[1] == "versions" for row in db.execute("PRAGMA table_info(focus)"))
        self.columns = "stack,versions" if self.versioned else "stack,NULL"

    @staticmethod
    def _decode(row):
        if not row:
            return []
        keys = json.loads(row[0])
        versions = json.loads(row[1]) if row[1] else [None] * len(keys)
        return list(zip(keys, versions, strict=True))

    def current(self):
        row = self.db.execute(f"SELECT {self.columns} FROM focus WHERE window=?",
                              (self.window,)).fetchone()
        return self._decode(row)

    def _store(self, frames):
        if not self.window:
            raise ValueError("Provide a conversation-specific --window for focus/back/restore")
        # Old projects stay read-only on resume. Old clients can still read the ID list.
        if not self.versioned:
            self.db.execute("ALTER TABLE focus ADD COLUMN versions TEXT")
            self.versioned = True
            self.columns = "stack,versions"
        self.db.execute("INSERT OR REPLACE INTO focus(window,stack,versions) VALUES(?,?,?)",
                        (self.window, json.dumps(stack_ids(frames)),
                         json.dumps([rev for _, rev in frames])))
        return frames

    def live(self, frames):
        # Older stacks have no bookmarks. Pin the first version we can actually see.
        return [(key, rev or self.read(key)["rev"]) for key, rev in frames
                if self.read(key)["state"] in LIVE]

    def enter(self, key, saved_rev=None):
        note = self.read(key)
        if note["kind"] != "task" or note["state"] not in LIVE:
            raise ValueError("Focus requires an open or waiting task. Inspect with resume ID.")
        frames = self.live(self.current())
        if saved_rev is None:
            # Returning by name should preserve the same bookmark as returning by back.
            saved_rev = next((rev for task, rev in reversed(frames) if task == key), note["rev"])
        if frames and frames[-1][0] == key:
            frames.pop()
        frames.append((key, saved_rev))
        return self._store(frames)

    def back(self):
        frames = self.live(self.current()[:-1])
        if not frames:
            raise ValueError("No previous open or waiting task in this window")
        return self._store(frames)

    def focus_fields(self, note):
        """Only surface the saved task's own scope and explicitly bound purpose."""
        card = note.get("card", {})
        module, data = card.get("type"), card.get("data", {})
        fields = {k: data[k] for k in FOCUS_FIELDS.get(module, ()) if k in data}
        if module != "run" or fields.get("plan", "?") == "?":
            return fields

        # A neighboring plan can already be on a different research question.
        key = fields["plan"]
        rev = note["depends"].get(key)
        if rev is None:
            return fields
        plan = self.read(key, rev)
        source = plan.get("card", {})
        if source.get("type") != "plan":
            return fields
        detail = source["data"]
        for arm in detail["arms"]:
            if arm["arm"] == fields.get("arm"):
                fields["bound_plan"] = dict(id=key, rev=rev, question=plan["question"],
                                            hypothesis=detail["hypothesis"],
                                            change=arm["change"], purpose=arm["purpose"])
                break
        return fields

    def _position(self, note):
        return dict(rev=note["rev"], location=note["location"], next_step=note["next_step"],
                    question=note["question"], module=note.get("card", {}).get("type"),
                    focus_fields=self.focus_fields(note))

    def point(self, frame, latest):
        key, rev = frame
        if rev is None or rev == latest["rev"]:
            return None
        old = self.read(key, rev)
        return dict(self._position(old), basis_changed=old["basis"] != latest["basis"])

    def routes(self, task=None):
        seen = set()
        for row in self.db.execute(f"SELECT {self.columns} FROM focus ORDER BY rowid DESC"):
            frames = self.live(self._decode(row))
            if not frames or (task and task not in stack_ids(frames)):
                continue
            token = hashlib.sha256(json.dumps(frames).encode()).hexdigest()[:16]
            if token not in seen:
                seen.add(token)
                yield token, frames

    def choices(self, latest):
        """One shared task can still have multiple unfinished locations."""
        # Keep different questions at the same file and step. Updating progress
        # alone must not prompt a question. Compare at most ten distinct points.
        def identity(point):
            return tuple(point[k] for k in ("location", "next_step", "question", "module", "focus_fields"))

        current = self._position(latest)
        seen = []
        choices = []
        for token, frames in self.routes(latest["id"]):
            if frames[-1][0] != latest["id"]:
                continue
            point = self.point(frames[-1], latest) or current
            position = identity(point)
            if position not in seen:
                seen.append(position)
                choices.append(dict(token=token, **point))
            if len(choices) == 10:
                break
        # Background writes can advance the shared record with no matching window.
        if len(seen) == 1 and seen[0] == identity(current):
            return []
        return choices

    def describe(self, task):
        paths, routes = [], []
        for token, frames in self.routes(task):
            ids = stack_ids(frames)
            if len(ids) > 1 and ids not in paths:
                paths.append(ids)
            points = []
            for key, rev in frames:
                note = self.read(key)
                point = self.point((key, rev), note) or self._position(note)
                points.append(dict(id=key, current_rev=note["rev"], **point))
            routes.append(dict(token=token, stack=ids, points=points))
            if len(routes) == 10:
                break
        return dict(trails=paths, routes=routes)

    def restore(self, token):
        for current, route in self.routes():
            if current != token:
                continue
            frames = self.live(self.current())
            # Import a copy, keeping this conversation's prior work. Repeating is idempotent.
            if frames[-len(route):] == route:
                return frames
            if frames and frames[-1] == route[0]:
                frames.pop()
            return self._store(frames + route)
        raise ValueError("This path is no longer available. Read trails again.")
