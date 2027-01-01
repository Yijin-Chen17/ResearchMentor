"""Check synthetic method choices and handoffs without running any student code."""
import csv
from collections import defaultdict
from itertools import product
import json
import math
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
import unittest

from test_cards import CardFixture


EXAMPLES = Path(__file__).resolve().parents[1] / "docs/examples/method-design"
prepare = run_path(str(EXAMPLES / "prepare.py"))["prepare"]
precision_case = run_path(str(EXAMPLES / "precision_case.py"))["prepare"]


def read_rows(folder, name):
    with (folder / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def ceiling(rows, fields):
    # Every indistinguishable input must admit a single action protecting all H.
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in fields)].append(row["ref"])
    return sum(max(labels.count(action) for action in ("H" if "H" in labels else "LRH"))
               for labels in groups.values())


def encode(a, b):
    # Set the direction bit only for left strokes that can change class.
    return a + b, abs(b - a) | (32 if a - b >= 3 else 0)


def decode(q):
    return "H" if (q & 31) < 3 else ("L" if q & 32 else "R")


class MethodMaterialsTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_identical_outputs_different_legal_interventions(self):
        snapshots, questions = {}, set()
        for case in "abc":
            folder = self.root / case
            questions.add(prepare(folder, case))
            # Only trusted teaching fixtures created in this temp directory.
            deployed = run_path(str(folder / "path.py"))
            ordered = deployed["capture"] == "arrival"
            editable = deployed["release"] == "open"
            self.assertEqual((ordered, editable), (case != "b", case != "c"))
            rows = read_rows(folder, "trace.csv")
            self.assertEqual([int(r["row"]) for r in rows], list(range(1, 13)))
            self.assertEqual(sum(r["out"] == r["ref"] for r in rows), 7)
            self.assertEqual(ceiling(rows, ("p", "q")), 8)
            self.assertEqual(ceiling(rows, ("a", "b")), 11 if ordered else 8)
            snapshots[case] = [(r["p"], r["q"], r["out"], r["ref"]) for r in rows]
            errors = []
            for row in rows:
                a, b, p, q = (int(row[k]) for k in ("a", "b", "p", "q"))
                self.assertEqual(deployed["pack"](a, b), (p, q))
                self.assertEqual(deployed["classify"](p, q), row["out"])
                proposal = decode(encode(a, b)[1] if editable else q)
                if row["ref"] == "H":
                    self.assertEqual(proposal, "H")
                if proposal != row["ref"]:
                    errors.append(int(row["row"]))
            self.assertEqual(errors, [12] if case == "a" else [2, 5, 7, 10, 12])
        self.assertEqual(len(questions), 1)
        self.assertEqual(snapshots["a"], snapshots["b"])
        self.assertEqual(snapshots["a"], snapshots["c"])
        self.assertEqual((self.root / "a/trace.csv").read_bytes(), (self.root / "c/trace.csv").read_bytes())

    def test_preserve_legacy_bytes_and_recover_direction_over_the_full_domain(self):
        folder = self.root / "protocol"
        prepare(folder, "a")
        old = run_path(str(folder / "path.py"))
        for a, b in product(range(32), repeat=2):
            p, q = encode(a, b)
            self.assertEqual((p, q & 31), old["pack"](a, b))
            self.assertEqual(q >> 6, 0)
            self.assertEqual(decode(q), "R" if b - a >= 3 else "L" if a - b >= 3 else "H")
            self.assertEqual(old["classify"](p, q), old["classify"](p, q & 31))
            self.assertEqual(decode(q & 31), old["classify"](p, q))

    def test_same_export_does_not_imply_the_same_observable_phase(self):
        questions, records = set(), set()
        for tag, mode, canonical in (("d", "full", False), ("e", "short", False), ("g", "short", True)):
            folder = self.root / tag
            questions.add(precision_case(folder, mode, canonical=canonical))
            records.add((folder / "record.csv").read_bytes())
            apply = run_path(str(folder / "deployed.py"))["apply"]
            # Probe the interface with two constructed values, never inferred labels.
            samples = [-0.02, 0.02]
            self.assertEqual([apply(x) for x in samples], [{"phase": "0.0", "prediction": 0}] * 2)
            seen = []
            apply.__globals__["head"] = seen.append
            for x in samples:
                apply(x)
            self.assertEqual([abs(x) for x in seen], [0.02, 0.02] if mode == "full" else [0, 0])
            self.assertEqual([math.copysign(1, x) for x in seen], [1, 1] if canonical else [-1, 1])
        self.assertEqual((len(questions), len(records)), (1, 1))
        refs = [int(r["reference"]) for r in read_rows(self.root / "g", "record.csv")]
        self.assertEqual([sum(abs(y - a) <= 1 for y in refs) for a in range(-2, 3)], [3, 4, 3, 5, 4])

    def test_per_orbit_selection_uses_estimates_before_scoring(self):
        table = (EXAMPLES / "scan.md").read_text(encoding="utf-8").splitlines()
        fields = [[int(v) for v in line.split("|")[3:6]] for line in table if line.startswith(("| 甲", "| 乙"))]
        self.assertEqual(len(fields), 6)
        totals = [0, 0, 0, 0]
        for cost, estimate, observed in (fields[:3], fields[3:]):
            def greedy(priority):
                remaining, chosen = 4, []
                for i in sorted(range(3), key=priority, reverse=True):
                    if cost[i] <= remaining:
                        chosen.append(i)
                        remaining -= cost[i]
                return chosen

            groups = [[i for i in range(3) if mask & (1 << i)] for mask in range(8)]
            feasible = [g for g in groups if sum(cost[i] for i in g) <= 4]
            choice = max(feasible, key=lambda g: sum(estimate[i] for i in g))
            policies = (greedy(estimate.__getitem__), greedy(lambda i: estimate[i] / cost[i]), choice)
            for j, selected in enumerate(policies):
                totals[j] += sum(observed[i] for i in selected)
            totals[3] += sum(estimate[i] for i in choice)
        self.assertEqual(totals, [26, 27, 30, 32])


class MethodHandoffTests(CardFixture):
    def test_protocol_change_invalidates_candidate_but_preserves_trace_and_bookmark(self):
        prepare(self.root / "data", "a")
        prepare(self.root / "locked", "c")
        files = self.cli("fingerprint", "data/trace.csv", "data/path.py")["files"]
        for key, name, finding in (("R", "trace.csv", "原始 7/12"), ("P", "path.py", "开放方向位")):
            path = "data/" + name
            self.cli("save", key, "--rev", "0", "--kind", "evidence", "--question", name,
                     "--finding", finding, "--files", json.dumps({path: files[path]}),
                     "--next", "回原件", window="B")
        self.cli("save", "W", "--rev", "0", "--question", "方法段", "--finding", "拟保留方向，未验证",
                 "--depends", '{"R":1,"P":1}', "--next", "核方向位", "--location", "稿件#方法")
        self.cli("save", "L", "--rev", "0", "--question", "插查论文", "--finding", "需要顺序",
                 "--next", "查附录")
        self.cli("save", "W", "--rev", "1", "--location", "附录#接口", window="B")
        self.assertFalse(self.cli("resume", "W", window="C")["note"]["review"])
        (self.root / "data/path.py").write_bytes((self.root / "locked/path.py").read_bytes())
        view = self.cli("resume", "W", "--changes", window="C")
        self.assertTrue(self.cli("resume", "W", window="C")["note"]["review"])
        self.assertEqual(view["changes"]["records"]["P@1"]["files"]["data/path.py"], "changed")
        self.assertFalse(self.cli("resume", "R", window="C")["note"]["review"])
        self.assertEqual(self.cli("resume", window="C")["stack"], [])
        self.assertEqual(self.cli("resume")["stack"], ["W", "L"])
        returned = self.cli("back")
        self.assertEqual(returned["return_point"]["location"], "稿件#方法")
        self.assertEqual(returned["note"]["location"], "附录#接口")
        self.assertTrue(returned["note"]["review"])
        self.cli("save", "W", "--rev", "2", "--finding", "沿用旧候选", code=3)
        self.assertEqual(self.cli("resume", "W")["note"]["rev"], 2)
        fixed = self.cli("fingerprint", "data/path.py")["files"]
        self.cli("save", "P", "--rev", "1", "--finding", "锁定封包", "--files", json.dumps(fixed),
                 window="B")
        self.assertTrue(self.cli("resume", "W", window="C")["note"]["review"])
        self.cli("save", "W", "--rev", "2", "--finding", "仅改分类头最多 8/12",
                 "--depends", '{"R":1,"P":2}', "--next", "方法段写明限制")
        latest = self.cli("resume", "W", window="C")["note"]
        self.assertFalse(latest["review"])
        self.assertEqual(latest["depends"], {"R": 1, "P": 2})
        old = self.cli("history", "W", "1", window="C")["historical"]
        self.assertEqual(old["depends"], {"R": 1, "P": 1})
        self.assertEqual(old["finding"], "拟保留方向，未验证")
