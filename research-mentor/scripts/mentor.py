#!/usr/bin/env python3
"""CLI for the ResearchMentor skill, Python 3.11+."""
import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path
from datetime import date

import audit
import cards
import guidance
import proposals
import research_profile
from paired import compare
from memory import Conflict, Notebook, encode, fingerprint
from project import discover, start, status, toggle


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, help="explicit project root instead of discovery")
    cli.add_argument("--window", default=os.getenv("CODEX_THREAD_ID") or os.getenv("CODEX_SESSION_ID"))
    sub = cli.add_subparsers(dest="command", required=True)
    for name in ("on", "off", "status", "back"):
        sub.add_parser(name)
    sub.add_parser("start", help="First explicit use: enable a new project and resume, respecting prior off")
    sub.add_parser("trails", help="Find resumable paths, optionally containing a task").add_argument("key", nargs="?")
    sub.add_parser("restore", help="Copy a path from trails into this window").add_argument("token")
    sub.add_parser("trace", help="Show sources, affected records and informal links").add_argument("key")
    sub.add_parser("matrix", help="Compare evidence from reading cards").add_argument("keys", nargs="+")
    sub.add_parser("audit", help="Inspect bound evidence and unresolved risks").add_argument("key")
    sub.add_parser("scout", help="Rank local readings and supplied candidates per query from JSON stdin")
    methods = sub.add_parser("methods", help="Recall methods from project readings without changing focus")
    methods.add_argument("--domain", required=True, help="Current target field, independent of the source field")
    methods.add_argument("--term", action="append", default=[], help="Relationship or operation, repeat for alternatives")
    methods.add_argument("--limit", type=int, default=5, help="Maximum rows per group")
    sub.add_parser("assess", help="View claim coverage and remaining research value").add_argument("key")
    sub.add_parser("portfolio", help="Review an idea pool and its decision history").add_argument("key")
    proposal = sub.add_parser("proposal", help="Review a proposed project without creating or executing it")
    proposal.add_argument("key", help="Idea card ID")
    proposal.add_argument("action", nargs="?", choices=proposals.ACTIONS, default="show")
    proposal.add_argument("--rev", type=int, help="Expected revision for writes or historical revision to read")
    sub.add_parser("impact", help="Review evidence changes and affected work").add_argument("key", nargs="?")
    sub.add_parser("checkpoint", help="Check plan coverage and primary prediction").add_argument("key")
    study = sub.add_parser("study", help="Inspect primary and supporting comparisons in one read-only snapshot")
    study.add_argument("--primary", nargs="+", action="extend", required=True, metavar="ID",
                       help="Plans or analyses needed for this claim")
    study.add_argument("--support", nargs="+", action="extend", default=[], metavar="ID",
                       help="Optional supporting plans or analyses")
    route = sub.add_parser("route", help="Inspect a proof, benchmark, or systematic review and its handoffs")
    route.add_argument("key")
    route.add_argument("--predictions", help="Compare exact-label predictions from a local CSV")
    route.add_argument("--split", default="test")
    panel = sub.add_parser("panel", help="Open, resume or adjudicate a bounded adversarial review")
    panel.add_argument("key")
    panel.add_argument("action", nargs="?", default="show",
                       choices=("show", "open", "packet", "attack", "judge", "revise", "recheck", "reopen",
                                "pause", "continue", "stop"))
    panel.add_argument("--rev", type=int, help="Required current panel revision, or historical version for show")
    resume = sub.add_parser("resume")
    resume.add_argument("key", nargs="?")
    resume.add_argument("--attempts", action="store_true", help="Recover recorded work for a research ID")
    resume.add_argument("--decisions", action="store_true", help="Inspect decision provenance for a research ID")
    resume.add_argument("--evidence", action="store_true", help="Trace recorded uses and their exact sources")
    resume.add_argument("--progress", action="store_true", help="Separate execution, checks and answers by question")
    resume.add_argument("--changes", action="store_true", help="Compare this window's saved position with current inputs")
    resume.add_argument("--materials", nargs="+", help="List file hints under project-relative paths")
    resume.add_argument("--offset", type=int, help="Continue a materials listing")
    sub.add_parser("focus").add_argument("key")
    sub.add_parser("search").add_argument("query", nargs="?", default="")
    sub.add_parser("fingerprint").add_argument("files", nargs="+")
    schema = sub.add_parser("schema")
    schema.add_argument("module", choices=cards.TITLES)
    schema.add_argument("--extended", action="store_true", help="Include optional verification fields")
    sub.add_parser("report").add_argument("key")
    sub.add_parser("brief", help="Audience-facing meeting outline").add_argument("key")
    coach = sub.add_parser("coach", help="Evidence for adjusting instruction")
    coach.add_argument("topic", nargs="?")
    coach.add_argument("--area", help="Restrict coaching to one research area")
    profile = sub.add_parser("profile", help="Review private, scoped evidence or plan participation for one action")
    profile.add_argument("topic", nargs="?")
    profile.add_argument("--area")
    profile.add_argument("--facet", choices=research_profile.CODES["facet"])
    profile.add_argument("--scope", help="Conditions under which this action was observed")
    profile.add_argument("--goal", choices=research_profile.GOALS)
    profile.add_argument("--request", choices=research_profile.REQUESTS)
    profile.add_argument("--changed", action="store_true", help="Recheck just the unfamiliar condition")
    background = profile.add_mutually_exclusive_group()
    background.add_argument("--summary", action="store_true", help="Emit a minimal one-step teaching cue for a live pipe")
    background.add_argument("--shared", action="store_true", help="Accept a matching research cue on stdin")
    background.add_argument("--personal", nargs=3, metavar=("SKILL", "CONTEXT", "ACTION"),
                            help="Accept matching PersonalMentor progress --require ACTION on stdin")
    sub.add_parser("board", help="Work since the previous retrospective").add_argument(
        "--since", type=date.fromisoformat, metavar="YYYY-MM-DD")
    settings = sub.add_parser("settings", help="Project-specific coaching and retrospective interval")
    settings.add_argument("--rev", type=int)
    settings.add_argument("--learning", choices=("on", "off"))
    settings.add_argument("--review-days", type=int)
    precision = sub.add_parser("precision", help="Check an inclusive effect target and optional precision scenario")
    precision.add_argument("--integrity", choices=("checked", "invalid", "unknown"), required=True)
    precision.add_argument("--target", choices=("at-least", "at-most"))
    for flag in ("lower", "upper", "threshold", "half-width"):
        precision.add_argument("--" + flag)
    for flag in ("n", "extra"):
        precision.add_argument("--" + flag, type=int)
    precision.add_argument("--iid-scaling", action="store_true", help="Assume stable independent-unit scaling")
    deadline = sub.add_parser("score-deadline", help="Check binary hits against a fixed time limit and manifest")
    deadline.add_argument("file")
    deadline.add_argument("--id", dest="unit", required=True)
    for flag in ("manifest", "status", "ms", "hit", "limit-ms"):
        deadline.add_argument("--" + flag, required=True)
    deadline.add_argument("--match", nargs="+", default=[], help="Required matching roster and log columns")
    deadline.add_argument("--carry", nargs="+", default=[], help="Additional verified roster columns to retain")
    deadline.add_argument("--candidate", help="Score a second log under the same protocol")
    deadline.add_argument("--group", help="Group in the assignment manifest or an independent mapping")
    deadline.add_argument("--mapping", help="Separate ID-to-group CSV, exact coverage required")
    deadline.add_argument("--probe", action="store_true", help="Check ordering, boundaries and corrupted copies in memory")
    deadline.add_argument("--out", help="Export scores and a receipt to a new folder, otherwise preview only")
    scan = sub.add_parser("scan-table", help="Inspect one raw CSV or TSV before computing results")
    scan.add_argument("file")
    scan.add_argument("--key", nargs="+", default=[], help="Columns identifying one expected observation")
    scan.add_argument("--number", nargs="+", default=[], help="Columns expected to contain finite numbers")
    scan.add_argument("--by", help="Low-cardinality column to report group coverage")
    scan.add_argument("--missing", action="append", default=[], help="Additional literal missing token, repeatable")
    pairing = argparse.ArgumentParser(add_help=False)
    pairing.add_argument("baseline")
    pairing.add_argument("candidate")
    pairing.add_argument("--id", dest="unit", required=True)
    pairing.add_argument("--metric", required=True)
    pairing.add_argument("--direction", choices=("higher", "lower"), required=True)
    pairing.add_argument("--scale", choices=("raw", "fraction"), required=True)
    pairing.add_argument("--match", nargs="+", default=[])
    contrast = sub.add_parser("compare", parents=[pairing], help="Describe paired outcomes in two CSV files")
    contrast.add_argument("--manifest", help="Check both ID sets against an independent project CSV with the --id column")
    contrast.add_argument("--group", help="Show results by a shared, pre-existing column")
    contrast.add_argument("--panel", nargs=2, metavar=("SUBJECT", "CONDITION"),
                          help="Also summarize equal-weight repeated observations within each subject")
    contrast.add_argument("--conditions", type=int, help="Expected number of conditions per subject")
    contrast.add_argument("--expect-change", help="Check printed mean change at the supplied decimal precision")
    plot = sub.add_parser("plot", parents=[pairing], help="Export a paired change plot with Matplotlib")
    plot.add_argument("--manifest", help="Frozen list of expected observations")
    plot.add_argument("--group", help="Add an equal-row versus equal-group change figure")
    plot.add_argument("--out", required=True, help="New directory relative to the project")
    plot.add_argument("--labels", nargs=2, metavar=("BASELINE", "CANDIDATE"), required=True)
    plot.add_argument("--lang", choices=("en", "zh"), default="en", help="Figure label language")
    plot.add_argument("--measure", required=True, help="Metric display name, include units for raw data")
    card = sub.add_parser("card", help="Read one complete study card as JSON from stdin")
    card.add_argument("module", choices=cards.TITLES)
    card.add_argument("key")
    card.add_argument("--rev", type=int, required=True)
    card.add_argument("--background", action="store_true")
    history = sub.add_parser("history")
    history.add_argument("key")
    history.add_argument("rev", type=int)
    history.add_argument("--evidence", action="store_true", help="Trace the sources cited by this revision")
    history.add_argument("--progress", action="store_true", help="Inspect recorded progress without later work")
    history.add_argument("--changes", action="store_true", help="Compare this revision with the current record and files")
    save = sub.add_parser("save")
    save.add_argument("key")
    save.add_argument("--rev", type=int, required=True)
    for name in ("question", "finding", "reason", "location", "state", "kind"):
        save.add_argument("--" + name)
    save.add_argument("--next", dest="next_step")
    save.add_argument("--json-stdin", action="store_true",
                      help="Read structured save options as a JSON object from stdin (PowerShell friendly)")
    save.add_argument("--files", type=json.loads, help="JSON object of file:sha256")
    save.add_argument("--related", type=json.loads, help="JSON list of navigational links, not evidence")
    save.add_argument("--decision", type=json.loads, default=argparse.SUPPRESS,
                      help="Optional decision provenance as JSON, separate from authority to act")
    save.add_argument("--depends", type=json.loads, help="JSON object of id:revision")
    save.add_argument("--intent", type=json.loads, default=argparse.SUPPRESS,
                      help="Optional sourced task intent as JSON. Replace in full, {} to clear")
    save.add_argument("--background", action="store_true")
    return cli


def execute(args):
    root = args.root.resolve(strict=True) if args.root else discover(Path.cwd())
    cmd = args.command
    if cmd == "schema":
        return cards.template(args.module, args.extended)
    if cmd == "on":
        return dict(root=str(root), **toggle(root, True))
    book = Notebook(root, window=args.window)
    if cmd == "start":
        info = start(book)
    elif cmd == "off" and book.path.exists():
        info = toggle(root, False)
    else:
        info = status(book)
    result = dict(root=str(root), window_bound=bool(args.window), **info)
    if cmd == "start" and info["enabled"]:
        result.update(book.resume())
    if cmd in ("status", "off", "start"):
        return result
    if not info["enabled"]:
        if cmd == "resume":
            return result
        raise ValueError("ResearchMentor is off")
    if cmd == "report":
        return cards.report(book.resume(args.key), book.history_at)
    if cmd == "brief":
        return guidance.brief(book.resume(args.key))
    if cmd == "proposal":
        data = None if args.action == "show" else json.load(sys.stdin)
        return book.proposal(args.key, args.action, args.rev, data)
    if cmd == "panel":
        data = None if args.action in {"show", "packet", "continue", "recheck"} else json.load(sys.stdin)
        # Deliberately omit project path, window metadata and unrelated notebook state.
        return book.panel(args.key, args.action, args.rev, data)
    if cmd == "scout":
        result.update(book.scout(json.load(sys.stdin)))
    elif cmd == "methods":
        result.update(book.methods(args.domain, args.term, args.limit))
    elif cmd == "route":
        result.update(book.research_view(cmd, args.key, args.predictions, args.split))
    elif cmd == "study":
        result.update(book.research_view(cmd, None, primary=args.primary, support=args.support))
    elif cmd in {"impact", "assess", "audit", "checkpoint", "portfolio"}:
        result.update(book.research_view(cmd, args.key))
    elif cmd == "matrix":
        result.update(book.evidence_view(audit.matrix, args.keys))
    elif cmd == "coach":
        result.update(book.coach(args.topic, args.area))
    elif cmd == "profile":
        return book.profile(args, sys.stdin)
    elif cmd == "settings":
        result["settings"] = book.configure(args.rev, args.learning, args.review_days)
    elif cmd == "board":
        result.update(book.board(args.since))
    elif cmd == "precision":
        import precision
        result.update(precision.inspect(args))
    elif cmd == "score-deadline":
        from deadline import score
        result.update(score(root, args))
    elif cmd == "scan-table":
        from table_scan import scan
        result.update(scan(root, args.file, key=args.key, numbers=args.number,
                           group=args.by, missing=args.missing))
    elif cmd in ("compare", "plot"):
        result.update(compare(root, args.baseline, args.candidate, args.unit, args.metric,
                              args.direction, args.scale, args.match, series=cmd == "plot",
                              manifest=getattr(args, "manifest", None),
                              group=getattr(args, "group", None), expected=getattr(args, "expect_change", None),
                              panel=getattr(args, "panel", None), conditions=getattr(args, "conditions", None)))
        if cmd == "plot":
            from figures import export
            result.update(export(root, args, result.pop("series"), result))
    elif cmd == "card":
        payload = json.load(sys.stdin)
        required = {"question", "finding", "next_step", "data"}
        allowed = required | {"location", "reason", "kind", "state", "depends", "files", "related",
                              "intent", "decision"}
        if not isinstance(payload, dict) or not required <= payload.keys() <= allowed:
            raise ValueError("Check JSON keys with schema " + args.module)
        payload["card"] = {"type": args.module, "data": payload.pop("data")}
        rev = book.save(args.key, args.rev, background=args.background, **payload)
        result.update(id=args.key, rev=rev, module=args.module)
    elif cmd == "save":
        fields = ("question", "finding", "reason", "next_step", "location", "state",
                  "kind", "files", "depends", "related")
        patch = {field: getattr(args, field) for field in fields if getattr(args, field) is not None}
        for field in ("intent", "decision"):
            if hasattr(args, field):
                patch[field] = getattr(args, field)
        if args.json_stdin:
            options = json.load(sys.stdin)
            allowed = {"files", "related", "decision", "depends", "intent"}
            if not isinstance(options, dict) or not options or not options.keys() <= allowed:
                raise ValueError("Expected structured save options: " + ", ".join(sorted(allowed)))
            if options.keys() & patch.keys():
                raise ValueError("Do not supply the same save option twice")
            patch.update(options)
        rev = book.save(args.key, args.rev, background=args.background, **patch)
        result.update(id=args.key, rev=rev)
    elif cmd == "resume":
        if args.changes:
            if (not args.key or args.progress or args.evidence or args.attempts or args.decisions
                    or args.materials is not None or args.offset is not None):
                raise ValueError("Use resume ID --changes without other views")
            result["changes"] = book.changes(args.key)
        elif args.progress:
            if (not args.key or args.evidence or args.attempts or args.decisions
                    or args.materials is not None or args.offset is not None):
                raise ValueError("Use resume ID --progress without other views")
            result["progress"] = book.research_view("progress", args.key)
        elif args.evidence:
            if not args.key or args.decisions or args.attempts or args.materials is not None or args.offset is not None:
                raise ValueError("Use resume ID --evidence without other views")
            result["evidence"] = book.evidence(args.key)
        elif args.decisions:
            if not args.key or args.attempts or args.materials is not None or args.offset is not None:
                raise ValueError("Use resume ID --decisions without other views")
            result["decisions"] = book.decisions(args.key)
        elif args.attempts:
            if not args.key or args.materials is not None or args.offset is not None:
                raise ValueError("Use resume ID --attempts without listing options")
            result["attempts"] = book.attempts(args.key)
        elif args.materials is not None or args.offset is not None:
            from intake import inventory
            if args.key or not args.materials or (args.offset or 0) < 0:
                raise ValueError("Use resume --materials PATH... [--offset N] without a task ID, N >= 0")
            result["materials"] = inventory(root, args.materials, args.offset or 0)
        elif args.key:
            result.update(book.detail(args.key))
        else:
            result.update(book.resume())
    elif cmd in ("focus", "back", "restore"):
        target = args.key if cmd == "focus" else args.token if cmd == "restore" else None
        result.update(book.navigate(cmd, target))
    elif cmd == "trace":
        result.update(book.trace(args.key))
    elif cmd == "history":
        if args.changes:
            if args.progress or args.evidence or not 0 < args.rev < 2**63:
                raise ValueError("Use history ID REV --changes with a positive revision and no other views")
            result["changes"] = book.changes(args.key, args.rev)
        elif args.progress:
            if args.evidence:
                raise ValueError("Use history ID REV --progress without other views")
            result["progress"] = book.research_view("progress", args.key, rev=args.rev)
        elif args.evidence:
            result["evidence"] = book.evidence(args.key, args.rev)
        else:
            result.update(book.detail(args.key, args.rev))
    elif cmd == "search":
        result["matches"] = book.search(args.query)
    elif cmd == "trails":
        result.update(book.trails(args.key))
    elif cmd == "fingerprint":
        result["files"] = {p: fingerprint(root, p) for p in args.files}
    return result


if __name__ == "__main__":
    # PowerShell and Codex may pipe JSON through a non-UTF-8 Windows code page.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if stream is not None and not stream.isatty():
            stream.reconfigure(encoding="utf-8-sig" if stream is sys.stdin else "utf-8")
    try:
        output = execute(parser().parse_args())
        print(output if isinstance(output, str) else encode(output))
    except (Conflict, KeyError, ValueError, OSError, sqlite3.Error) as error:
        print(encode(dict(error=type(error).__name__, detail=str(error))), file=sys.stderr)
        sys.exit(3 if isinstance(error, Conflict) else 1)
