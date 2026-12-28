"""Local, versioned research notebook. All writes compare revisions inside SQLite."""
import hashlib
import json
import re
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

import cards


class Conflict(Exception):
    """Re-read the affected record before reconciling a competing change."""


def fingerprint(root, relative):
    base = Path(root).resolve(strict=True)
    path = (base / relative).resolve(strict=True)
    if (Path(relative).is_absolute() or not path.is_relative_to(base)
            or not path.is_file() or path.is_relative_to(base / ".research-mentor")
            or ".git" in path.relative_to(base).parts):
        raise ValueError("Expected a source file inside this project")
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def encode(data):
    return json.dumps(data, ensure_ascii=False)


class Notebook:
    """An isolated checkout, append-only snapshots and per-conversation focus."""

    def __init__(self, root, *, create=False, window=None):
        self.root = Path(root).resolve(strict=True)
        self.window = window
        folder = self.root / ".research-mentor"
        self.path = folder / "memory.sqlite3"
        if folder.is_symlink() or self.path.is_symlink():
            raise ValueError("Refusing a linked memory directory or database")
        if create:
            folder.mkdir(mode=0o700, exist_ok=True)
            ignore = folder / ".gitignore"
            if ignore.is_symlink():
                raise ValueError("Linked ignore file")
            if not ignore.exists():
                ignore.write_text("*\n", encoding="utf-8")
            elif ignore.read_text(encoding="utf-8").strip() != "*":
                raise ValueError("Check .research-mentor/.gitignore before enabling")
            with self.transaction(write=True, control=True, init=True) as db:
                db.execute("""CREATE TABLE IF NOT EXISTS project (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1), root TEXT,
                    enabled INTEGER DEFAULT 0, entry TEXT, created INTEGER)""")
                db.execute("INSERT OR IGNORE INTO project(singleton,root) VALUES(1,?)",
                           (str(self.root),))
                db.execute("""CREATE TABLE IF NOT EXISTS notes (
                    id TEXT NOT NULL, rev INTEGER NOT NULL,
                    saved TEXT DEFAULT CURRENT_TIMESTAMP,
                    body TEXT NOT NULL, PRIMARY KEY(id, rev))""")
                db.execute("""CREATE TABLE IF NOT EXISTS focus (
                    window TEXT PRIMARY KEY, stack TEXT NOT NULL)""")

    @contextmanager
    def transaction(self, write=False, control=False, init=False):
        mode = "rwc" if init else ("rw" if write else "ro")
        with closing(sqlite3.connect(self.path.as_uri() + "?mode=" + mode,
                                     uri=True, isolation_level=None)) as db:
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            try:
                if not init:
                    root, enabled = db.execute("SELECT root,enabled FROM project").fetchone()
                    if root != str(self.root):
                        raise ValueError("Project path changed. Check the original workspace.")
                    if not control and not enabled:
                        raise ValueError("ResearchMentor is off")
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise

    @staticmethod
    def _read(db, key, rev=None):
        row = db.execute("""
            SELECT rev, saved, body FROM notes
            WHERE id = ? AND (? IS NULL OR rev = ?) ORDER BY rev DESC LIMIT 1
        """, (key, rev, rev)).fetchone()
        if row is None:
            raise KeyError((key, rev))
        return dict(id=key, rev=row[0], saved=row[1], **json.loads(row[2]))

    def _check(self, db, note, cache):
        """A progress-only edit does not invalidate a scientific result."""
        key = note["id"]
        if key in cache:
            if cache[key] is None:
                raise ValueError(f"Circular evidence dependency at {key}")
            return cache[key]
        cache[key] = None
        flags = []
        for relative, expected in note["files"].items():
            try:
                if fingerprint(self.root, relative) != expected:
                    flags.append(f"{relative}: changed")
            except (OSError, ValueError):
                flags.append(f"{relative}: unavailable")
        for dependency, expected in note["depends"].items():
            parent = self._read(db, dependency)
            previous = self._read(db, dependency, expected)
            if parent["basis"] != previous["basis"]:
                flags.append(f"{dependency}: v{expected} -> v{parent['rev']}")
            elif self._check(db, parent, cache):
                flags.append(f"{dependency}: needs review")
        cache[key] = flags
        return flags

    def _stack(self, db):
        row = db.execute("SELECT stack FROM focus WHERE window=?", (self.window,)).fetchone()
        return json.loads(row[0]) if row else []

    def _focus(self, db, key):
        if not self.window:
            raise ValueError("Provide a conversation-specific --window for focus/back")
        stack = self._stack(db)
        if key is None:
            if len(stack) < 2:
                raise ValueError("No previous task in this window")
            stack.pop()
        else:
            if self._read(db, key)["kind"] != "task":
                raise ValueError("Only tasks may become the focus. Use resume ID to inspect evidence.")
            stack = [item for item in stack if item != key] + [key]
        db.execute("INSERT OR REPLACE INTO focus VALUES(?,?)",
                   (self.window, encode(stack)))
        return stack

    def focus(self, key=None):
        with self.transaction(write=True) as db:
            return self._focus(db, key)

    def trails(self):
        """Offer prior switch paths without leaking window IDs or picking a winner."""
        with self.transaction() as db:
            paths = []
            for (value,) in db.execute("SELECT stack FROM focus ORDER BY rowid DESC"):
                stack = json.loads(value)
                if len(stack) > 1 and stack not in paths:
                    paths.append(stack)
                if len(paths) == 10:
                    break
            return paths

    def save(self, key, expected, *, background=False, **patch):
        """Merge a patch with a full snapshot. Preserve unmentioned evidence links."""
        if not re.fullmatch(r"[\w.-]{1,80}", key):
            raise ValueError("Use letters, digits, dots, dashes or underscores in an ID")
        with self.transaction(write=True) as db:
            current = db.execute("SELECT COALESCE(MAX(rev),0) FROM notes WHERE id=?",
                                 (key,)).fetchone()[0]
            if current != expected:
                raise Conflict(f"{key}: expected v{expected}, found v{current}")
            old = self._read(db, key) if current else {}
            note = dict(question="", finding="", next_step="", state="open",
                        depends={}, files={}, reason="", location="", kind="task", card={})
            if not patch or patch.keys() - note.keys():
                raise ValueError("Provide valid fields to save")
            for field, default in note.items():
                value = patch.get(field, old.get(field, default))
                if not isinstance(value, type(default)):
                    raise ValueError(f"Invalid {field}")
                note[field] = value
            if any(not note[k].strip() for k in ("question", "finding", "next_step")):
                raise ValueError("Require question, finding and next_step")
            if note["state"] not in {"open", "waiting", "parked", "closed"}:
                raise ValueError("Invalid state")
            if note["kind"] not in {"task", "evidence", "decision", "profile"}:
                raise ValueError("Invalid kind")
            if current and old["kind"] != note["kind"]:
                raise ValueError("Keep the original record type or use a distinct ID")
            if any(type(v) is not int or v < 1 for v in note["depends"].values()):
                raise ValueError("Dependencies require positive revisions")
            if key in note["depends"]:
                raise ValueError("A task cannot depend on itself")
            flags = self._check(db, dict(id=key, **note), {})
            material = ("question", "finding", "depends", "files", "reason", "kind")
            changed = (any(note[k] != old.get(k) for k in material)
                       or note["card"] != old.get("card", {}))
            if flags and (changed or "card" in patch):
                raise Conflict(flags)
            if old.get("card") and changed:
                if patch.get("card", {}).get("type") != old["card"]["type"]:
                    raise ValueError("Update substantive card content with the same card type")
            if "card" in patch:
                cards.validate(note["card"], note["depends"],
                               lambda source, rev: self._read(db, source, rev), note["files"], self.root)
            if note["card"].get("type") == "revision" and note["state"] == "closed":
                if flags or any(item["response_state"] in {"open", "in_progress"}
                                for item in note["card"]["data"]["responses"]):
                    raise ValueError("Resolve outstanding review items before closing, or park the task")
            note["basis"] = current + 1 if changed else old["basis"]
            db.execute("INSERT INTO notes(id, rev, body) VALUES (?, ?, ?)",
                       (key, current + 1, encode(note)))
            if self.window and not background and note["kind"] == "task":
                self._focus(db, key)
            return current + 1

    def history_at(self, key, rev):
        with self.transaction() as db:
            return self._read(db, key, rev)

    def resume(self, key=None):
        """All reads in this view observe a single SQLite snapshot."""
        with self.transaction() as db:
            cache = {}
            stack = self._stack(db)
            if key:
                note = self._read(db, key)
                return dict(note, review=self._check(db, note, cache))
            options, profiles = [], []
            for (name,) in db.execute("SELECT DISTINCT id FROM notes ORDER BY id"):
                note = self._read(db, name)
                flags = self._check(db, note, cache)
                if note["state"] == "closed" and not flags:
                    continue
                if note["kind"] == "profile":
                    profiles.append(dict(note, review=flags))
                elif note["kind"] == "task" or flags:
                    options.append(dict(id=name, rev=note["rev"], state=note["state"],
                                        question=note["question"], next_step=note["next_step"],
                                        review=flags, kind=note["kind"],
                                        module=note.get("card", {}).get("type")))
            ids = [n["id"] for n in options if n["kind"] == "task"]
            selected = stack[-1] if stack and stack[-1] in ids else None
            if not selected and len(ids) == 1:
                selected = ids[0]
            active = self._read(db, selected) if selected else None
            if active:
                active["review"] = cache[selected]
                # Keep automatic session restore small even for a long bibliography.
                active["module"] = active.pop("card", {}).get("type")
            return dict(stack=stack, active=active, options=options, profiles=profiles)

    def search(self, query):
        with self.transaction() as db:
            hits = []
            for (key,) in db.execute("SELECT DISTINCT id FROM notes ORDER BY id"):
                note = self._read(db, key)
                if query.casefold() in encode(note).casefold():
                    hits.append({k: note[k] for k in ("id", "rev", "question", "state", "kind")})
            return hits
