"""Read-only diagnostics for one raw result table, before selecting usable rows."""
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal, InvalidOperation

from memory import Conflict, fingerprint


class _Keys:
    """Track first occurrence and disagreement, without reporting raw business keys."""

    def __init__(self, key):
        self.key = key
        self.seen = {}
        self.repeated = set()
        self.conflicts = set()
        self.missing_rows = self.repeated_rows = 0
        self.examples = dict(missing_key=[], repeated_key=[], conflicting_key=[])

    def add(self, cells, absent, line):
        if absent.intersection(self.key):
            self.missing_rows += 1
            if self.missing_rows <= 3:
                self.examples["missing_key"].append(line)
            return
        identifier = tuple(cells[c] for c in self.key)
        signature = hashlib.sha256(json.dumps(list(cells.values())).encode()).digest()
        if identifier not in self.seen:
            self.seen[identifier] = line, signature
            return
        first, original = self.seen[identifier]
        self.repeated_rows += 1
        if identifier not in self.repeated:
            self.repeated.add(identifier)
            if len(self.repeated) <= 3:
                self.examples["repeated_key"].append([first, line])
        if original != signature and identifier not in self.conflicts:
            self.conflicts.add(identifier)
            if len(self.conflicts) <= 3:
                self.examples["conflicting_key"].append([first, line])

    def report(self):
        return dict(columns=list(self.key), missing_rows=self.missing_rows, distinct=len(self.seen),
                    repeated_rows=self.repeated_rows, repeated_keys=len(self.repeated),
                    conflicting_keys=len(self.conflicts), examples=self.examples)


def _observe(columns, numbers, cells, absent, line):
    for c in absent:
        col = columns[c]
        col["missing"] += 1
        if col["missing"] <= 3:
            col["missing_lines"].append(line)
    invalid = []
    for c in numbers:
        if c in absent:
            continue
        col = columns[c]
        try:
            value = Decimal(cells[c])
        except InvalidOperation:
            value = Decimal("NaN")
        if not value.is_finite() or "_" in cells[c]:
            invalid.append(c)
            col["invalid"] += 1
            if col["invalid"] <= 3:
                col["invalid_lines"].append(line)
            continue
        col["finite"] += 1
        if col["minimum"] is None or value < col["minimum"]:
            col["minimum"] = value
        if col["maximum"] is None or value > col["maximum"]:
            col["maximum"] = value
    return invalid


def scan(root, path, *, key=(), numbers=(), group=None, missing=()):
    """Report denominators and source locations. Never filter, fill or score."""
    digest = fingerprint(root, path)
    delimiter = "\t" if path.lower().endswith(".tsv") else ","
    markers = {"", *(value.strip() for value in missing)}
    if len(set(key)) != len(key) or len(set(numbers)) != len(numbers):
        raise ValueError("Specify each key or numeric column once")
    keys = _Keys(key) if key else None
    groups, count = {}, 0
    required = set(key) | set(numbers) | ({group} if group is not None else set())
    try:
        with (root / path).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True, delimiter=delimiter)
            header = next(reader, [])
            if not header or len(set(header)) != len(header) or not all(c.strip() for c in header):
                raise ValueError("Expected unique nonempty column names")
            if not required <= set(header):
                raise ValueError(f"Missing columns: {sorted(required-set(header))}")
            columns = {c: dict(missing=0, missing_lines=[]) for c in header}
            for c in numbers:
                columns[c].update(finite=0, invalid=0, invalid_lines=[], minimum=None, maximum=None)
            for row in reader:
                line = reader.line_num
                if len(row) != len(header):
                    raise ValueError(f"Expected {len(header)} fields at line {line}, got {len(row)}")
                count += 1
                cells = {c: v.strip() for c, v in zip(header, row)}
                absent = {c for c, v in cells.items() if v in markers}
                bad = _observe(columns, numbers, cells, absent, line)
                if keys:
                    keys.add(cells, absent, line)
                if group:
                    label = None if group in absent else cells[group]
                    if label not in groups:
                        if len(groups) >= 256:
                            raise ValueError("More than 256 groups. Omit --by or choose a coarser grouping")
                        groups[label] = dict(value=label, rows=0, missing=Counter(), invalid=Counter())
                    groups[label]["rows"] += 1
                    groups[label]["missing"].update(absent)
                    groups[label]["invalid"].update(bad)
    except csv.Error as error:
        raise ValueError(f"Invalid table: {error}") from error
    if fingerprint(root, path) != digest:
        raise Conflict("Table changed during scan")
    for c in numbers:
        for bound in ("minimum", "maximum"):
            if columns[c][bound] is not None:
                columns[c][bound] = str(columns[c][bound])
    result = dict(files={path: digest}, rows=count, columns=columns,
                  scope="All data records, trimmed fields. Locations are physical ending lines. "
                        "No manifest, scoring or independence check. No records removed.")
    if keys:
        result["keys"] = keys.report()
    if group:
        result.update(group=group, groups=list(groups.values()))
    return result
