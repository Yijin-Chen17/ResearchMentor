"""Conversation-local stacks. A frame references a note version, never a frozen verdict."""
import hashlib
import json

import criteria
from research_focus import differences, focus_fields

LIVE = {"open", "waiting"}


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

    def _position(self, note):
        return dict(rev=note["rev"], location=note["location"], next_step=note["next_step"],
                    question=note["question"], module=note.get("card", {}).get("type"),
                    focus_fields=focus_fields(note, self.read))

    def point(self, frame, latest):
        key, rev = frame
        if rev is None or rev == latest["rev"]:
            return None
        old = self.read(key, rev)
        point = self._position(old)
        changes = criteria.changes(old, latest)
        if changes:
            point["criteria_changes"] = changes
        return dict(point, basis_changed=old["basis"] != latest["basis"],
                    changed_focus=differences(point, self._position(latest)))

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
        current = self._position(latest)
        choices = []
        for token, frames in self.routes(latest["id"]):
            if frames[-1][0] != latest["id"]:
                continue
            point = self.point(frames[-1], latest) or current
            if all(differences(point, other) for other in choices):
                choices.append(dict(token=token, **point))
            if len(choices) == 10:
                break
        # Background writes can advance the shared record with no matching window.
        if len(choices) == 1 and not differences(choices[0], current):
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
