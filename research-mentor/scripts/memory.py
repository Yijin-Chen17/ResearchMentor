"""Local, versioned research notebook. All writes compare revisions inside SQLite."""
import hashlib
import json
import os
import re
import sqlite3
import tempfile
from contextlib import closing, contextmanager
from functools import lru_cache
from pathlib import Path

import cards
import audit
import checkpoint
import discovery
import guidance
import impact
import inquiries
import panel
import portfolio
import proposals
import research_profile
import routes
from connections import Connections, summary
from navigation import LIVE, Navigation, stack_ids
from research_focus import bound_plans, focus_fields, participation, resolve_intent, validate_intent
from workspace_paths import internal_path, linked_directory, project_relative


class Conflict(Exception):
    """Re-read the affected record before reconciling a competing change."""


def fingerprint(root, relative):
    base = Path(root).resolve(strict=True)
    if not project_relative(Path(relative)):
        raise ValueError("Expected a source file inside this project")
    path = (base / relative).resolve(strict=True)
    if not path.is_relative_to(base) or not path.is_file() or internal_path(path.relative_to(base)):
        raise ValueError("Expected a source file inside this project")
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def file_state(root, relative, expected, digests):
    """Compare each historical binding to the same observed bytes within a view."""
    if relative not in digests:
        try:
            digests[relative] = fingerprint(root, relative)
        except (OSError, ValueError, RuntimeError):
            digests[relative] = None
    if digests[relative] is None:
        return "unavailable"
    return "matches" if digests[relative] == expected else "changed"


def encode(data):
    return json.dumps(data, ensure_ascii=False)


class Notebook:
    """An isolated checkout, append-only snapshots and per-conversation focus."""

    def __init__(self, root, *, create=False, window=None):
        self.root = Path(root).resolve(strict=True)
        self.window = window
        folder = self.root / ".research-mentor"
        self.path = folder / "memory.sqlite3"
        if linked_directory(folder) or self.path.is_symlink():
            raise ValueError("Refusing a linked memory directory or database")
        if create:
            with self.initialize():
                pass

    @contextmanager
    def initialize(self):
        """Keep first-use activation and project-row creation under the same lock."""
        folder = self.path.parent
        folder.mkdir(mode=0o700, exist_ok=True)
        ignore = folder / ".gitignore"
        if not ignore.exists():
            # Publish complete bytes without replacing a competing window's file.
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
                source = Path(tmp.name)
                tmp.write(b"*\n")
            try:
                # Windows rename refuses to replace an existing file, including on exFAT.
                if os.name == "nt":
                    source.rename(ignore)
                else:
                    ignore.hardlink_to(source)
            except FileExistsError:
                pass
            finally:
                source.unlink(missing_ok=True)
        if ignore.is_symlink():
            raise ValueError("Linked ignore file")
        if ignore.read_text(encoding="utf-8").strip() != "*":
            raise ValueError("Check .research-mentor/.gitignore before enabling")
        with self.transaction(write=True, control=True, init=True) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS project (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1), root TEXT,
                enabled INTEGER DEFAULT 0, entry TEXT, created INTEGER)""")
            insert = db.execute("INSERT OR IGNORE INTO project(singleton,root) VALUES(1,?)",
                                (str(self.root),))
            db.execute("""CREATE TABLE IF NOT EXISTS notes (
                id TEXT NOT NULL, rev INTEGER NOT NULL,
                saved TEXT DEFAULT CURRENT_TIMESTAMP,
                body TEXT NOT NULL, PRIMARY KEY(id, rev))""")
            db.execute("""CREATE TABLE IF NOT EXISTS focus (
                window TEXT PRIMARY KEY, stack TEXT NOT NULL)""")
            if db.execute("SELECT root FROM project").fetchone()[0] != str(self.root):
                raise ValueError("Project path changed. Check the original workspace.")
            yield db, insert.rowcount == 1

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

    def _check(self, db, note, cache, digests=None):
        """A progress-only edit does not invalidate a scientific result."""
        key = note["id"]
        if key in cache:
            if cache[key] is None:
                raise ValueError(f"Circular evidence dependency at {key}")
            return cache[key]
        cache[key] = None
        flags = []
        if digests is None:
            digests = {}
        for relative, expected in note["files"].items():
            state = file_state(self.root, relative, expected, digests)
            if state != "matches":
                flags.append(f"{relative}: {state}")
        for dependency, expected in note["depends"].items():
            parent = self._read(db, dependency)
            previous = self._read(db, dependency, expected)
            if parent["basis"] != previous["basis"]:
                flags.append(f"{dependency}: v{expected} -> v{parent['rev']}")
            elif self._check(db, parent, cache, digests):
                flags.append(f"{dependency}: needs review")
        cache[key] = flags
        return flags

    def _navigation(self, db):
        read = lru_cache(maxsize=None)(lambda key, rev=None: self._read(db, key, rev))
        return Navigation(db, self.window, read)

    def navigate(self, action, target=None):
        """Move and read the destination in one transaction, including on back."""
        with self.transaction(write=True) as db:
            nav = self._navigation(db)
            if action == "back":
                frames = nav.back()
            elif action == "restore":
                frames = nav.restore(target)
            else:
                frames = nav.enter(target)
            note = nav.read(frames[-1][0])
            return dict(stack=stack_ids(frames), note=dict(note, review=self._check(db, note, {}),
                                                         focus_fields=focus_fields(note, nav.read)),
                        return_point=nav.point(frames[-1], note))

    def trails(self, task=None):
        with self.transaction() as db:
            return self._navigation(db).describe(task)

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
            if not current and "card" in patch and patch["card"]["type"] in cards.DEFAULT_KINDS:
                patch.setdefault("kind", cards.DEFAULT_KINDS[patch["card"]["type"]])
            note = dict(question="", finding="", next_step="", state="open",
                        depends={}, related=[], files={}, reason="", location="", kind="task", card={})
            for field in ("intent", "decision"):
                if field in patch or field in old:
                    note[field] = {}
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
            if "decision" in note and note["decision"] != old.get("decision") and "reason" not in patch:
                note["reason"] = ""
            if any(type(v) is not int or v < 1 for v in note["depends"].values()):
                raise ValueError("Dependencies require positive revisions")
            if key in note["depends"]:
                raise ValueError("A task cannot depend on itself")
            links = note["related"]
            if (not all(isinstance(item, str) for item in links)
                    or key in links or len(set(links)) != len(links)):
                raise ValueError("Related IDs must be distinct existing records other than this one")
            for item in links:
                self._read(db, item)
            flags = self._check(db, dict(id=key, **note), {})
            material = ("question", "finding", "depends", "files", "reason", "kind", "decision")
            changed = (any(note.get(k) != old.get(k) for k in material)
                       or note["card"] != old.get("card", {}))
            if flags and (changed or "card" in patch):
                raise Conflict(flags)
            if old.get("card") and changed:
                if patch.get("card", {}).get("type") != old["card"]["type"]:
                    raise ValueError("Update substantive card content with the same card type")
            if "card" in patch:
                cards.validate(note["card"], note["depends"],
                               lambda source, rev: self._read(db, source, rev), note["files"], self.root)
                if guidance.module(note) in routes.NAMES:
                    routes.validate(note, old, key, self._index(db), lambda k, rev: self._read(db, k, rev))
            if "intent" in note:
                # Comparing an updated card's purpose requires validated rows and bindings.
                validate_intent(key, note, old, patch, self._navigation(db).read)
                if not note["intent"]:
                    del note["intent"]
            if guidance.module(note) in guidance.PRACTICE and guidance.settings(db)["learning"] == "off" and changed:
                raise ValueError("Learning observations are disabled for this project")
            if guidance.module(note) in discovery.KINDS:
                discovery.validate(note, lambda key, rev: self._read(db, key, rev))
            if guidance.module(note) in portfolio.KINDS:
                portfolio.validate(note, old, lambda key, rev: self._read(db, key, rev))
            if "decision" in note:
                import decisions
                decisions.validate(key, note, old, patch, self._navigation(db).read)
            if guidance.module(note) in guidance.KINDS:
                read = self._navigation(db).read
                def review_exercise(exercise):
                    return participation(exercise, read, lambda n: self._check(db, n, {}))["review"]

                guidance.validate(note, read, old, lambda: self._index(db).notes.values(), review_exercise)
                if guidance.module(note) == "milestone" and note["state"] == "closed" and flags:
                    raise ValueError("Review changed evidence before closing this milestone")
            if note["card"].get("type") == "revision" and note["state"] == "closed":
                if flags or any(item["response_state"] in {"open", "in_progress"}
                                for item in note["card"]["data"]["responses"]):
                    raise ValueError("Resolve outstanding review items before closing, or park the task")
            if guidance.module(note) == "benchmark":
                if not changed and "benchmark_hint" in old:
                    note["benchmark_hint"] = old["benchmark_hint"]
                elif not flags:
                    note["benchmark_hint"] = routes.benchmark_hint(self.root, note)
            note["basis"] = current + 1 if changed else old["basis"]
            db.execute("INSERT INTO notes(id, rev, body) VALUES (?, ?, ?)",
                       (key, current + 1, encode(note)))
            if self.window and not background and note["kind"] == "task" and note["state"] in LIVE:
                self._navigation(db).enter(key, current + 1)
            return current + 1

    def history_at(self, key, rev):
        with self.transaction() as db:
            return self._read(db, key, rev)

    def _index(self, db, *, digests=None):
        rows = db.execute("""SELECT n.id,n.rev,n.saved,n.body FROM notes AS n
            JOIN (SELECT id, MAX(rev) AS rev FROM notes GROUP BY id) AS latest
            USING (id,rev) ORDER BY n.id""")
        notes = {k: dict(id=k, rev=v, saved=t, **json.loads(body)) for k, v, t, body in rows}
        cache = {}
        if digests is None:
            digests = {}
        return Connections(notes, lambda note: self._check(db, note, cache, digests))

    def trace(self, key):
        with self.transaction() as db:
            return self._index(db).trace(key)

    def scout(self, payload):
        with self.transaction() as db:
            graph = self._index(db)
            return discovery.scout(graph.notes, graph.check, payload, cards.source_identity)

    def methods(self, domain, terms, limit):
        with self.transaction() as db:
            graph = self._index(db)
            return discovery.methods(graph.notes, graph.check, domain, terms, limit)

    def proposal(self, key, action, expected, data):
        with self.transaction(write=action != "show") as db:
            return proposals.run(self, db, key, action, expected, data)

    def evidence_view(self, view, target):
        with self.transaction() as db:
            read = lru_cache(maxsize=None)(lambda key, rev=None: self._read(db, key, rev))
            cache, digests = {}, {}
            return view(target, read, lambda current: self._check(db, current, cache, digests))

    def panel(self, key, action, expected, data):
        with self.transaction(write=action not in {"show", "packet"}) as db:
            return panel.run(self, db, key, action, expected, data)

    def research_view(self, command, key, predictions=None, split="test", *, rev=None, primary=(), support=()):
        """One read transaction for evidence, candidate alerts and the exact versions cited."""
        with self.transaction() as db:
            graph = self._index(db)
            read = lru_cache(maxsize=None)(lambda k, rev=None: self._read(db, k, rev))
            @lru_cache(maxsize=None)
            def brief(k):
                return routes.briefs([k], graph, read, self.root)

            def summaries(ids):
                return [row for k in sorted(ids) for row in brief(k)]

            @lru_cache(maxsize=None)
            def evaluate(k):
                result = checkpoint.evaluate(k, graph, read, db, self.root)
                result["routes"] = summaries({k} | {e["parent"] for e in graph.trace(k)["upstream"]})
                for row in result["routes"]:
                    if row["blockers"]:
                        result["blockers"].append("route_attention:" + row["id"])
                        if result["route"] in {"review_support", "review_alternatives"}:
                            result["route"] = "recheck"
                return result

            if command == "progress":
                from progress import recover
                return recover(read(key, rev), graph, read, evaluate, db, self.root, historical=rev is not None)
            if key is not None:
                read(key)
            changes = impact.scan(graph)
            if command == "impact":
                view = impact.select(changes, key) if key is not None else changes
                return dict(view, searches=impact.search_history(graph, key))
            alerts = impact.holds(changes, key)
            reviews = panel.summaries(db, graph, graph.notes.keys())

            def related_reviews(ids):
                return [p for p in reviews if p["target"] in ids]

            if command == "study":
                def inspect(k):
                    sources = {k} | {edge["parent"] for edge in graph.trace(k)["upstream"]}
                    return dict(evaluate(k), alerts=impact.holds(changes, k), panels=related_reviews(sources))

                return checkpoint.study(primary, support, read, inspect)
            if command == "route":
                result = routes.inspect(key, graph, read, self.root, predictions, split)
                result["handoff"] = graph.nearby(key)
            elif command == "portfolio":
                result = portfolio.portfolio(read(key), read, graph.check)
                for candidate in result["candidates"]:
                    values = []
                    for child in sorted(graph.children.get(candidate["idea"], {})):
                        n = graph.notes[child]
                        if guidance.module(n) != "value" or n["card"]["data"]["idea"] != candidate["idea"]:
                            continue
                        sources = {child} | {edge["parent"] for edge in graph.trace(child)["upstream"]}
                        needs_review = bool(graph.check(n) or impact.holds(changes, child) or candidate["review"]
                                            or any(p["blocking"] for p in related_reviews(sources)))
                        values.append(dict(id=child, rev=n["rev"], review=needs_review, state=n["state"],
                                           value_goal=n["card"]["data"].get("value_goal"),
                                           advice=None if needs_review else n["card"]["data"]["verdict_next"]))
                    candidate["assessments"] = values
            elif command == "checkpoint":
                result = evaluate(key)
            elif command == "assess":
                result = discovery.assess(key, read, graph.check)
                if alerts:
                    message = ("复核同一来源的矛盾判断" if any(a["reason"] == "comparison_conflict" for a in alerts)
                               else "复核新增证据或回查范围")
                    result.update(decision=None, review=[*result["review"], message])
            elif command == "audit":
                result = audit.audit(key, read, graph.check, evaluate, self.root)
            else:
                raise ValueError("Unknown view")
            targets = {key}
            if command == "audit":
                targets.update(r["id"] for r in result["records"] if not r.get("private"))
            else:
                targets.update(edge["parent"] for edge in graph.trace(key)["upstream"])
            panels = related_reviews(targets)
            if command == "route":
                result["routes"] = summaries(targets - {key})
            elif command == "audit":
                # Never substitute a newer proof or dataset for the version used in a draft.
                replaced = {r["id"] for r in result["findings"] if r["code"] == "superseded"}
                result["routes"] = summaries(targets - replaced)
                routes.reconcile_pending(result)
                for summary in result["routes"]:
                    if summary["blockers"]:
                        result["findings"].append(dict(id=summary["id"], rev=summary["rev"],
                            code="route_attention", action="回到专项路线核对未决项。", items=[summary["next"]]))
            if command == "assess" and any(p["blocking"] for p in panels):
                result.update(decision=None, review=[*result["review"], "复核尚未解决的主要异议"])
            return dict(result, alerts=alerts, panels=panels)

    def configure(self, expected, learning, days):
        change = learning is not None or days is not None
        with self.transaction(write=change) as db:
            current = guidance.settings(db)
            if not change:
                return current
            if expected != current["rev"]:
                raise Conflict("Re-read settings and provide the current --rev")
            if days is not None and not 0 <= days <= 3650:
                raise ValueError("Review days must be 0 (disabled) to 3650")
            db.execute("""CREATE TABLE IF NOT EXISTS guidance (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1), rev INTEGER, learning TEXT, days INTEGER)""")
            db.execute("INSERT OR REPLACE INTO guidance VALUES(1,?,?,?)",
                       (expected+1, learning or current["learning"],
                        current["review_days"] if days is None else days))
            return guidance.settings(db)

    def board(self, since=None):
        with self.transaction() as db:
            return guidance.Progress(db, self._index(db)).board(db, since)

    def coach(self, topic=None, area=None):
        with self.transaction() as db:
            progress = guidance.Progress(db, self._index(db))
            return dict(settings=progress.prefs, **progress.coach(topic, area))

    def profile(self, args, stream):
        with self.transaction() as db:
            if guidance.settings(db)["learning"] == "off":
                return research_profile.query(None, {}, args, stream)
            return research_profile.query(self._index(db), research_profile.first_observations(db), args, stream)

    def decisions(self, key):
        from decisions import recover
        with self.transaction() as db:
            return recover(key, self._index(db), self._navigation(db).read)

    def attempts(self, key):
        from attempts import recover
        with self.transaction() as db:
            return recover(key, self._index(db), self._navigation(db).read)

    def evidence(self, key, rev=None):
        from evidence import recover
        with self.transaction() as db:
            read = self._navigation(db).read
            digests = {}
            return recover(read(key, rev), self._index(db), read,
                           lambda path, expected: file_state(self.root, path, expected, digests))

    def changes(self, key, rev=None):
        from changes import compare
        with self.transaction() as db:
            nav = self._navigation(db)
            digests = {}
            return compare(key, rev, nav, self._index(db, digests=digests), db,
                           lambda path, expected: file_state(self.root, path, expected, digests))

    def detail(self, key, rev=None):
        """Keep derived research guidance separate from the original record."""
        def view(target, read, check):
            note = read(target, rev)
            if rev is None:
                if note["kind"] == "task" or guidance.module(note) in {"run", "analysis"}:
                    note = dict(note, focus_fields=focus_fields(note, read))
                result = dict(note=dict(note, review=check(note)))
                if guidance.module(note) == "exercise" and "participation" in note["card"]["data"]:
                    result["participation"] = participation(note, read, check)
            else:
                result = dict(historical=note)
            if note.get("intent", {}).get("inquiries"):
                intent = note["focus_fields"]["intent"] if rev is None else resolve_intent(note, read)
                result["inquiry"] = inquiries.inspect(note, intent, read, check)
            plans = bound_plans(note, read, check)
            if plans:
                result["plans"] = plans
            return result
        return self.evidence_view(view, key)

    def resume(self, key=None):
        """All reads in this view observe a single SQLite snapshot."""
        if key:
            return self.detail(key)["note"]
        with self.transaction() as db:
            nav = self._navigation(db)
            graph = self._index(db)
            progress = guidance.Progress(db, graph)
            stack = nav.current()
            live = nav.live(stack)
            options, profiles, running, exercises = [], [], [], []
            for note in graph.notes.values():
                flags = graph.check(note)
                card = note.get("card", {})
                if card.get("type") in guidance.PRACTICE:
                    if (card["type"] == "exercise" and note["state"] in LIVE
                            and progress.prefs["learning"] == "on"):
                        data = card["data"]
                        item = dict(id=note["id"], rev=note["rev"], task=data["task"],
                                    area=data.get("area"), answer_shown=data.get("answer_shown", "unknown"),
                                    hint_level=data.get("hint_level", "unknown"), topic=data["topic"], review=flags)
                        if "participation" in data:
                            item.update(participation(note, nav.read, graph.check))
                        item["question"] = None if item["review"] else note["question"]
                        exercises.append(item)
                    continue
                if card.get("type") == "run" and card["data"]["execution"] == "running":
                    data = card["data"]
                    running.append(dict(summary(note, flags), plan=data["plan"], arm=data["arm"],
                                        artifact=data["artifact"], recorded=note["saved"]))
                if note["state"] == "closed" and not flags:
                    continue
                if note["kind"] == "profile":
                    profiles.append(dict(note, review=flags))
                elif note["kind"] == "task" or flags:
                    options.append(summary(note, flags))
            ids = [n["id"] for n in options if n["kind"] == "task" and n["state"] in LIVE]
            if live:
                selected, source = live[-1][0], "window"
            elif len(ids) == 1:
                selected, source = ids[0], "only_task"
            else:
                selected, source = None, "multiple_tasks" if ids else "none"
                if ids:
                    for option in options:
                        if option["kind"] == "task" and option["state"] in LIVE:
                            option["focus_fields"] = focus_fields(graph.notes[option["id"]], nav.read, compact=True)
            active, point, nearby = None, None, {}
            if selected:
                note = graph.notes[selected]
                active = dict(note, review=graph.check(note), focus_fields=focus_fields(note, nav.read))
                active["module"] = active.pop("card", {}).get("type")
                if live:
                    point = nav.point(live[-1], note)
                nearby = graph.nearby(selected)
                if not live:
                    nearby["return_choices"] = nav.choices(note)
            coaching = progress.coach()
            signals = guidance.coaching_signals(coaching["skills"], graph.notes, selected)
            bookmarks = [point] if point else nearby.get("return_choices", [])
            contracts = [portfolio.task_context(n, nav.read, graph.check(n), active, bookmarks)
                         for n in graph.notes.values()
                         if guidance.module(n) == "contract" and n["state"] in LIVE]
            alerts = impact.scan(graph)["alerts"]
            alerts.sort(key=lambda a: selected not in a["affected"])
            reminders = [{k: a[k] for k in ("source", "target", "reason")} for a in alerts[:8]]
            open_routes = [k for k, n in graph.notes.items() if guidance.module(n) in routes.FOCUS_TYPES
                           and n["state"] in LIVE]
            open_routes.sort(key=lambda k: k != selected)
            return dict(stack=stack_ids(stack), active=active, active_source=source,
                        options=options, profiles=profiles,
                        routes=routes.briefs(open_routes[:8], graph, nav.read, self.root, resume=True),
                        route_count=len(open_routes),
                        contracts=contracts, proposals=proposals.summaries(db, graph, alerts),
                        evidence_alerts=reminders, evidence_alert_count=len(alerts),
                        panels=panel.summaries(db, graph),
                        management=progress.overview(), coaching=signals, exercises=exercises,
                        return_point=point, recorded_running=running, **nearby)

    def search(self, query):
        with self.transaction() as db:
            graph = self._index(db)
            return [graph.item(key) for key, note in graph.notes.items()
                    if query.casefold() in encode(note).casefold()]
