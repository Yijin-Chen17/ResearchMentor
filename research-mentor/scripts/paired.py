"""Read-only descriptive comparison of two aligned per-unit CSV files."""
import csv
import math
import re
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from statistics import mean, median, stdev

import benchmarks
from memory import Conflict, fingerprint


def _read(path, unit, metric, controls, scale):
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        header = rows.fieldnames or []
        if not header or len(set(header)) != len(header):
            raise ValueError(f"{path.name}: missing or duplicate header")
        required = {unit, metric, *controls}
        missing = required.difference(header)
        if missing:
            raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
        for row in rows:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path.name} line {rows.line_num}: malformed row")
            key = row[unit].strip()
            if any(not row[k].strip() for k in required):
                raise ValueError(f"{path.name} line {rows.line_num}: empty required value")
            if key in records:
                raise ValueError(f"{path.name}: duplicate {unit} {key}")
            try:
                value = Decimal(row[metric])
            except InvalidOperation as e:
                raise ValueError(f"{path.name}: nonnumeric {metric} at {key}") from e
            if not value.is_finite() or not math.isfinite(float(value)):
                raise ValueError(f"{path.name}: nonfinite {metric} at {key}")
            if value and not float(value):
                raise ValueError(f"{path.name}: metric too close to zero at {key}")
            if scale == "fraction" and not 0 <= value <= 1:
                raise ValueError(f"{path.name}: expected fraction in [0, 1] at {key}")
            records[key] = (value if value else Decimal(0), {c: row[c].strip() for c in controls})
    if not records:
        raise ValueError(f"{path.name}: no data")
    return records, sorted(set(header) - required)


def _printed_change(a, b, factor, expected):
    """Compare at the stated precision, rounding exact ties away from zero."""
    if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", expected):
        raise ValueError("Expected a signed or unsigned decimal without a unit")
    places = len(expected.partition(".")[2])
    total = sum(Fraction(b[k][0]) - Fraction(a[k][0]) for k in a)
    scaled = total * factor * 10**places / len(a)
    whole, remainder = divmod(abs(scaled.numerator), scaled.denominator)
    rounded = (whole + (2 * remainder >= scaled.denominator)) * (-1 if scaled < 0 else 1)
    digits = str(abs(rounded)).zfill(places + 1)
    printed = digits[:-places] + "." + digits[-places:] if places else digits
    return dict(expected=expected, calculated=("-" if rounded < 0 else "") + printed,
                matches=Fraction(expected) * 10**places == rounded, rounding="half away from zero")


def _panel(rows, changes, sign, subject, condition, expected):
    """Summarize complete repeated measurements without counting rows as subjects."""
    subjects = defaultdict(dict)
    levels = set()
    for key, (_, fields) in rows.items():
        who, level = fields[subject], fields[condition]
        if level in subjects[who]:
            raise ValueError(f"Duplicate {condition}={level} for {subject}={who}")
        subjects[who][level] = changes[key]
        levels.add(level)
    if len(levels) < 2 or (expected is not None and len(levels) != expected):
        raise ValueError(f"Check expected repeated conditions. Found {len(levels)} distinct {condition} values")
    deltas = []
    affected = dict(win=0, tie=0, loss=0)
    examples = []
    for who in sorted(subjects):
        values = subjects[who]
        if values.keys() != levels:
            raise ValueError(f"Incomplete panel for {subject}={who}. Missing {sorted(levels-values.keys())[:5]}")
        delta = mean(values.values())
        deltas.append(delta)
        worse = sorted(level for level, change in values.items() if change * sign < 0)
        if worse:
            outcome = "win" if delta * sign > 0 else "loss" if delta * sign < 0 else "tie"
            affected[outcome] += 1
            if outcome != "loss" and len(examples) < 3:
                examples.append(dict(subject=who, outcome=outcome, condition=worse[0],
                                     change=float(values[worse[0]])))
    local = dict(subjects=sum(affected.values()), by_net_outcome=affected,
                 hidden=affected["win"] + affected["tie"], hidden_examples=examples)
    return dict(subject=subject, condition=condition, count=len(deltas), levels=sorted(levels),
                mean_change=float(mean(deltas)), median_change=float(median(deltas)),
                paired_sample_sd=float(stdev(deltas)) if len(deltas) > 1 else None,
                wins=sum(x * sign > 0 for x in deltas), losses=sum(x * sign < 0 for x in deltas),
                ties=sum(x == 0 for x in deltas), local_losses=local,
                scope="Equal weight within subject. Top-level counts refer to rows. Independence not verified.")


def _check_manifest(root, manifest, digest, unit, baseline, candidate):
    """Check the planned population, including IDs lost from both outputs."""
    rows, _ = benchmarks.rows(root, manifest, {unit}, expected=digest)
    planned = set()
    for row in rows:
        key = row[unit]
        if key in {"", "?", "-"} or key in planned:
            raise ValueError(f"Manifest requires unique, nonempty {unit} IDs: {key!r}")
        planned.add(key)

    issues = []
    for arm, observed in (("baseline", baseline), ("candidate", candidate)):
        missing = planned - observed.keys()
        extra = observed.keys() - planned
        if missing or extra:
            issues.append(f"{arm}: missing {len(missing)} {sorted(missing)[:5]}, "
                          f"extra {len(extra)} {sorted(extra)[:5]}")
    if issues:
        raise ValueError(f"Manifest mismatch ({len(planned)} planned {unit} IDs). " + "; ".join(issues))
    return dict(manifest=manifest, id=unit, expected_count=len(planned))


def compare(root, baseline, candidate, unit, metric, direction, scale, controls, *,
            series=False, group=None, expected=None, panel=None, conditions=None, hits=False, minimum=None,
            manifest=None):
    if conditions is not None and (not panel or conditions < 2):
        raise ValueError("Use --conditions >= 2 with --panel")
    if panel:
        if panel[0] == panel[1]:
            raise ValueError("Choose distinct subject and condition columns")
        controls = [*controls, *(column for column in panel if column not in controls)]
    if group is not None and group not in controls:
        controls = [*controls, group]
    if len({unit, metric, *controls}) != 2 + len(controls):
        raise ValueError("Use distinct ID, metric and matching columns")
    paths = [baseline, candidate]
    files = {p: fingerprint(root, p) for p in paths}
    if (root / baseline).samefile(root / candidate):
        raise ValueError("Expected two distinct files")
    if manifest is not None:
        files[manifest] = fingerprint(root, manifest)
        if any((root / manifest).samefile(root / p) for p in paths):
            raise ValueError("Use an independent manifest, not a comparison input")
    try:
        (a, extra_a), (b, extra_b) = [
            _read(root / p, unit, metric, controls, scale) for p in paths
        ]
    except csv.Error as e:
        raise ValueError(f"Invalid CSV: {e}") from e
    if manifest is not None:
        coverage = _check_manifest(root, manifest, files[manifest], unit, a, b)
    if any(fingerprint(root, p) != digest for p, digest in files.items()):
        raise Conflict("File changed during comparison")
    if a.keys() != b.keys():
        raise ValueError(f"Unpaired IDs. Baseline only: {sorted(a.keys()-b.keys())[:5]}, "
                         f"candidate only: {sorted(b.keys()-a.keys())[:5]}")
    for key in a:
        for column in controls:
            if a[key][1][column] != b[key][1][column]:
                raise ValueError(f"Control mismatch at {unit}={key}, column {column}")
    return describe(a, b, baseline, candidate, files, unit, metric, direction, scale, controls,
                    extra_a=extra_a, extra_b=extra_b, coverage=coverage if manifest is not None else None,
                    expected=expected, minimum=minimum, hits=hits, panel=panel, conditions=conditions,
                    group=group, series=series)


def describe(a, b, baseline, candidate, files, unit, metric, direction, scale, controls, *,
             extra_a, extra_b, coverage=None, expected=None, minimum=None, hits=False,
             panel=None, conditions=None, group=None, series=False):
    """Summarize already matched, validated rows using the same units as compare."""
    factor = 100 if scale == "fraction" else 1
    changes = {k: (b[k][0] - a[k][0]) * factor for k in a}
    sign = 1 if direction == "higher" else -1
    gains = {k: v * sign for k, v in changes.items()}
    values = list(changes.values())
    wins = sum(g > 0 for g in gains.values())
    losses = sum(g < 0 for g in gains.values())

    def number(value):
        result = float(value)
        if not math.isfinite(result):
            raise ValueError("Metric magnitude out of range")
        return result

    def cases(reverse):
        keys = sorted(gains, key=lambda k: (-gains[k] if reverse else gains[k], k))
        return [dict(id=k, change=number(changes[k])) for k in keys[:3]
                if (gains[k] > 0 if reverse else gains[k] < 0)]

    result = dict(baseline=baseline, candidate=candidate, files=files, unit=unit, count=len(a),
                metric=metric, direction=direction, scale=scale, matched=controls,
                unchecked={baseline: extra_a, candidate: extra_b},
                baseline_mean=number(mean(v for v, _ in a.values())),
                candidate_mean=number(mean(v for v, _ in b.values())),
                change_unit="percentage points" if factor == 100 else "input units",
                mean_change=number(mean(values)), median_change=number(median(values)),
                paired_sample_sd=number(stdev(values)) if len(a) > 1 else None,
                wins=wins, losses=losses, ties=len(a)-wins-losses,
                improved_examples=cases(True), regressed_examples=cases(False),
                scope="Unweighted candidate minus baseline. Descriptive only. "
                      "Verify independence, controls, coverage and uncertainty separately.")
    if coverage is not None:
        result["coverage"] = coverage
    if expected is not None:
        result["change_check"] = _printed_change(a, b, factor, expected)
    if minimum is not None:
        gain = sum(Fraction(b[k][0]) - Fraction(a[k][0]) for k in a) * factor * sign / len(a)
        result["criterion_met"] = gain >= Fraction(minimum)
    if hits:
        for field, rows in (("baseline_hits", a), ("candidate_hits", b)):
            if any(v not in (0, 1) for v, _ in rows.values()):
                raise ValueError("Hit counts require binary observations")
            result[field] = f"{sum(int(v) for v, _ in rows.values())}/{len(rows)}"
    if panel:
        result["panel"] = _panel(a, changes, sign, *panel, conditions)
    if group is not None:
        groups = defaultdict(list)
        for key in a:
            groups[a[key][1][group]].append(key)
        result["group"] = group
        result["groups"] = [
            dict(value=value, count=len(keys), baseline_mean=number(mean(a[k][0] for k in keys)),
                 candidate_mean=number(mean(b[k][0] for k in keys)),
                 mean_change=number(mean(changes[k] for k in keys)),
                 wins=sum(gains[k] > 0 for k in keys), losses=sum(gains[k] < 0 for k in keys),
                 ties=sum(gains[k] == 0 for k in keys))
            for value, keys in sorted(groups.items())]
        result["group_count"] = len(groups)
        for name, values_by_id in (("baseline", a), ("candidate", b)):
            result["equal_group_" + name + "_mean"] = number(mean(
                mean(values_by_id[k][0] for k in keys) for keys in groups.values()))
        result["equal_group_mean_change"] = number(mean(
            mean(changes[k] for k in keys) for keys in groups.values()))
    if series:
        result["series"] = [(k, number(a[k][0]), number(b[k][0]), number(changes[k])) for k in a]
    return result
