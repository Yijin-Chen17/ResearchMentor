"""Local experiment in versioned research notes. No Codex integration."""

import hashlib
import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path


class Conflict(Exception):
    """The caller should reread the note and reconcile the competing edits."""


def fingerprint(root, relative):
    base = Path(root).resolve(strict=True)
    path = (base / relative).resolve(strict=True)
    if (Path(relative).is_absolute() or not path.is_relative_to(base)
            or not path.is_file() or path.is_relative_to(base / ".research-mentor")):
        raise ValueError("Expected a source file inside this project")
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


class Notebook:
    """One local research workspace. Each note has its own revision counter."""

    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        folder = self.root / ".research-mentor"
        self.path = folder / "prototype.sqlite3"
        if folder.is_symlink() or self.path.is_symlink():
            raise ValueError("Do not share notebook paths via symlinks")
        folder.mkdir(mode=0o700, exist_ok=True)
        with self._transaction(write=True) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT NOT NULL, rev INTEGER NOT NULL,
                    saved TEXT DEFAULT CURRENT_TIMESTAMP,
                    body TEXT NOT NULL, PRIMARY KEY(id, rev)
                )
            """)

    @contextmanager
    def _transaction(self, write=False):
        with closing(sqlite3.connect(self.path, isolation_level=None)) as db:
            # Acquire the writer lock before checking expected revisions.
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            try:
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
        """Return reasons to recheck. A changed source alone cannot refute a claim."""
        key = note["id"]
        if key in cache:
            return cache[key]
        flags = []
        for relative, expected in note["files"].items():
            try:
                if fingerprint(self.root, relative) != expected:
                    flags.append(f"{relative}: changed")
            except (OSError, ValueError):
                flags.append(f"{relative}: unavailable")
        for dependency, expected in note["depends"].items():
            parent = self._read(db, dependency)
            if parent["rev"] != expected:
                flags.append(f"{dependency}: v{expected} -> v{parent['rev']}")
            elif self._check(db, parent, cache):
                flags.append(f"{dependency}: needs review")
        cache[key] = flags
        return flags

    def save(self, key, expected, *, question, finding, next_step, state="open",
             depends=None, files=None):
        """Append a full snapshot. Pass versions and digests observed during analysis."""
        if not all(isinstance(s, str) and s.strip() for s in (key, question, finding, next_step)):
            raise ValueError("Notes require an ID, question, finding and return point")
        if state not in {"open", "waiting", "parked", "closed"}:
            raise ValueError(state)
        note = dict(question=question, finding=finding, next_step=next_step,
                    state=state, depends=depends or {}, files=files or {})
        with self._transaction(write=True) as db:
            current = db.execute("SELECT COALESCE(MAX(rev),0) FROM notes WHERE id=?",
                                 (key,)).fetchone()[0]
            if current != expected:
                raise Conflict(f"{key}: expected v{expected}, found v{current}")
            if key in note["depends"]:
                raise ValueError("Use revision history for earlier versions of this note")
            flags = self._check(db, dict(id=key, **note), {})
            if flags:
                raise Conflict(flags)
            db.execute("INSERT INTO notes(id, rev, body) VALUES (?, ?, ?)",
                       (key, current + 1, json.dumps(note, ensure_ascii=False)))
            return current + 1

    def history_at(self, key, rev):
        """Return the original snapshot, without treating it as current evidence."""
        with self._transaction() as db:
            return self._read(db, key, rev)

    def resume(self, key=None):
        """Without a named focus return a choice of threads, never a global cursor."""
        with self._transaction() as db:
            if key is not None:
                note = self._read(db, key)
                return dict(note, review=self._check(db, note, {}))
            options, cache = [], {}
            for (name,) in db.execute("SELECT DISTINCT id FROM notes ORDER BY id"):
                note = self._read(db, name)
                flags = self._check(db, note, cache)
                if note["state"] != "closed" or flags:
                    options.append(dict(id=name, rev=note["rev"], state=note["state"],
                                        question=note["question"], next_step=note["next_step"],
                                        review=flags))
            return options
