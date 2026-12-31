"""Score binary time-limited responses against an independent request roster."""
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys

import benchmarks
from memory import Conflict, fingerprint

OUTPUTS = ("hit", "score_reason")
MISSING = {"", "?", "-"}


def _ms(value):
    if not re.fullmatch(r"[0-9]{1,14}(?:\.[0-9]{1,12})?", value):
        raise ValueError("Expected nonnegative decimal milliseconds")
    return Decimal(value)


def _judge(status, time, label, limit):
    if status not in {"ok", "timeout"} or label not in {"", "0", "1"}:
        raise ValueError("Expected ok or timeout and binary hit labels")
    elapsed = _ms(time) if time else None
    if status == "timeout":
        return "timeout"
    if elapsed is None or label == "":
        raise ValueError("An ok response needs latency and a binary hit label")
    if elapsed > limit:
        return "late"
    return "correct" if label == "1" else "miss"


def _index(rows, key, source):
    indexed = {}
    for row in rows:
        ident = row[key]
        if ident in MISSING or ident in indexed:
            raise ValueError(f"{source}: duplicate or missing {key} {ident!r}")
        indexed[ident] = row
    return indexed


def _score(root, args, files):
    limit = _ms(args.limit_ms)
    if limit <= 0:
        raise ValueError("Supply the positive inclusive time limit in milliseconds")
    retained = [args.unit, *args.match, *args.carry]
    raw = [args.status, args.ms, args.hit]
    columns = retained + raw
    if (len(set(columns)) != len(columns) or set(retained) & set(OUTPUTS)
            or any(c.strip() in MISSING or c != c.strip() for c in columns)):
        raise ValueError("Choose distinct inputs and unambiguous output names")
    roster, _ = benchmarks.rows(root, args.manifest, set(retained), files[args.manifest])
    source, _ = benchmarks.rows(root, args.file, {args.unit, *args.match}, files[args.file])
    if not set(raw) <= source[0].keys():
        raise ValueError(f"Missing log columns: {sorted(set(raw) - source[0].keys())}")
    scores = _evaluate(args, retained, raw, limit, roster, source)
    checks = {}
    if args.probe:
        checks = _probe(args, retained, raw, limit, roster, source, scores)
    if any(fingerprint(root, path) != sha for path, sha in files.items()):
        raise Conflict("Inputs changed while scoring")
    return scores, checks


def _evaluate(args, retained, raw, limit, roster, source):
    expected = _index(roster, args.unit, args.manifest)
    actual = _index(source, args.unit, args.file)
    if actual.keys() != expected.keys():
        missing, extra = expected.keys() - actual.keys(), actual.keys() - expected.keys()
        raise ValueError(f"Roster mismatch: missing {len(missing)} {sorted(missing)[:3]}, "
                         f"extra {len(extra)} {sorted(extra)[:3]}")
    scores = []
    for key, assigned in expected.items():
        row = actual[key]
        for name in retained:
            if assigned[name] in MISSING or (name in row and assigned[name] != row[name]):
                raise ValueError(f"Check {name} in the roster and response for {key!r}")
        try:
            reason = _judge(*(row[col] for col in raw), limit)
        except ValueError as exc:
            raise ValueError(f"{key!r}: {exc}") from exc
        scores.append(dict({col: assigned[col] for col in retained},
                           hit=int(reason == "correct"), score_reason=reason))
    return scores


def _probe(args, retained, raw, limit, roster, source, scores):
    """Exercise the exact scoring path on in-memory copies, never the original logs."""
    def run(rows):
        return _evaluate(args, retained, raw, limit, roster, rows)

    if run(source[::-1]) != scores:
        raise ValueError("Row order changed scoring")
    checks = {"reversed": "identical"}
    for label, rows, expected in (("drop", source[1:], "Roster mismatch: missing 1"),
                                  ("duplicate", source + source[:1], "duplicate or missing")):
        try:
            run(rows)
        except ValueError as exc:
            if expected not in str(exc):
                raise
            checks[label] = str(exc)
        else:
            raise ValueError("Failed to reject " + label)
    for name, delay, expected in (("boundary", limit, 1), ("late", limit + 1, 0)):
        row = {**source[0], args.status: "ok", args.ms: format(delay, "f"), args.hit: "1"}
        # The roster and the log need not share row order.
        trial = run([row, *source[1:]])
        sample = next(s for s in trial if s[args.unit] == row[args.unit])
        if sample["hit"] != expected:
            raise ValueError("Incorrect synthetic score for " + name)
        checks[name] = dict(id=row[args.unit], ms=row[args.ms], actual=sample["hit"], expected=expected)
    return checks


def _write(path, state):
    with path.open("x", encoding="utf-8") as out:
        json.dump(state, out, ensure_ascii=False, indent=2)
        out.write("\n")


def score(root, args):
    """Preview without writing. Requested exports get a new, non-reusable attempt folder."""
    config = {k: getattr(args, k) for k in
              ("file", "manifest", "unit", "status", "ms", "hit", "limit_ms", "match", "carry")}
    command = ["score-deadline", args.file, "--manifest", args.manifest, "--id", args.unit,
               "--status", args.status, "--ms", args.ms, "--hit", args.hit, "--limit-ms", args.limit_ms]
    if args.probe:
        command.append("--probe")
    for name in ("match", "carry"):
        if config[name]:
            command.extend(["--" + name, *config[name]])
    state = dict(config=config, files={}, replay_args=command, python=sys.version.split()[0],
                 implementation={name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                 for name in ("deadline.py", "benchmarks.py", "mentor.py")},
                 rule="ok and elapsed_ms <= limit_ms and binary label 1, per assigned ID")
    folder = None
    if args.out is not None:
        if not args.out or args.out.startswith(".") or Path(args.out).name != args.out:
            raise ValueError("Use a new non-hidden folder name in the project root")
        folder = root / args.out
        folder.mkdir(mode=0o700)
    try:
        for path in (args.manifest, args.file):
            state["files"][path] = fingerprint(root, path)
        if (root / args.file).samefile(root / args.manifest):
            raise ValueError("Use an independent assignment manifest")
        rows, probes = _score(root, args, state["files"])
        if probes:
            state["synthetic_checks"] = probes
        counts = Counter(r["score_reason"] for r in rows)
        state.update(total=len(rows), hits=counts["correct"], reasons=dict(counts),
                     examples=[next(row for row in rows if row["score_reason"] == k) for k in counts])
        if folder:
            path = folder / "scores.csv"
            with path.open("x", encoding="utf-8", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
            relative = str(path.relative_to(root))
            state["artifact"] = {relative: fingerprint(root, relative)}
            _write(folder / "receipt.json", state)
        return state
    except (ValueError, Conflict, OSError) as exc:
        if folder:
            _write(folder / "failure.json", dict(state, error=type(exc).__name__, detail=str(exc)))
        raise
