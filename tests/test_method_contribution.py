"""Reproduce decisions from original rows, then exercise source identity across windows."""
import csv
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
import unittest

from test_cards import CardFixture
from test_discovery import comparison, paper, value
from test_research import contract, idea


EXAMPLE = Path(__file__).resolve().parents[1] / "docs/examples/contribution-potential"


class MaterialsTests(unittest.TestCase):
    def test_only_the_cheap_alternative_changes_and_mean_cannot_decide(self):
        prepare = run_path(str(EXAMPLE / "prepare.py"))["prepare"]
        with TemporaryDirectory() as tmp:
            snapshots = {}
            questions = set()
            for case in ("alpha", "beta", "gamma", "update"):
                folder = Path(tmp) / case
                new = case == "update"
                questions.add(prepare(folder, "alpha" if new else case, update=new))
                snapshots[case] = {f.name: f.read_bytes() for f in folder.iterdir()}
                counts = {}
                for f in folder.glob("*.csv"):
                    with f.open(encoding="utf-8") as stream:
                        rows = list(csv.DictReader(stream))
                    self.assertEqual([r["shift"] for r in rows], [f"s{i}" for i in range(1, 7)])
                    self.assertEqual({(r["package"], r["engine"], r["quality"]) for r in rows},
                                     {("K", "S3", "pass")})
                    counts[f.stem] = [int(r["pulses"]) for r in rows]
                self.assertEqual([sum(counts[k]) for k in ("queue", "local", "beam", "echo")],
                                 [720, 618, 576, 591])
                self.assertEqual((counts["beam"][4], counts["echo"][4]), (105, 99))
                self.assertEqual({k for k, seq in counts.items() if max(seq) <= 100},
                                 {"echo", "table"} if case == "beta" else {"echo"})
            self.assertEqual(len(questions), 1)
            snapshots["update"].pop("c.md")
            self.assertEqual(snapshots["update"], snapshots["alpha"])
            self.assertNotEqual(snapshots["alpha"].pop("table.csv"), snapshots["beta"].pop("table.csv"))
            self.assertEqual(snapshots["alpha"], snapshots["gamma"])
            self.assertEqual(snapshots["beta"], snapshots["gamma"])


class ContributionHandoffTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.save("idea", "I", idea())
        self.save("idea", "J", idea("简化部署"), window="B")
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1})
        self.cli("save", "W", "--rev", "0", "--question", "方法贡献", "--finding", "尚待核查",
                 "--next", "改摘要", "--location", "稿件#摘要")

    def readings(self, first="doi:10.1000/ABC", second="https://doi.org/10.1000/abc", version="v1"):
        self.save("reading", "P", dict(paper("方法节选"), source=first), kind="evidence")
        self.save("reading", "Q", dict(paper("复读"), source=second, version=version),
                  kind="evidence", window="B")

    def overlap(self, *rows, rev=0):
        self.save("overlap", "N", dict(scope="两张精读卡", position="核实差异", comparisons=list(rows)),
                  kind="evidence", depends={"I": 1, "P": 1, "Q": 1}, rev=rev, window="B")

    def recommend(self, rev=0):
        self.save("value", "V", dict(value("retain", "withdraw", "continue"), value_goal="method"),
                  depends={"I": 1, "N": rev + 1}, rev=rev, window="B")

    def advice(self):
        return self.cli("portfolio", "K", window="C")["candidates"][0]["assessments"][0]["advice"]

    def test_same_source_neither_proves_joint_coverage_nor_independent_works(self):
        self.readings("c.md", "c.md")
        self.overlap(comparison("规则", "P", "same"), comparison("用途", "Q", "same"))
        result = self.cli("assess", "N", window="C")
        self.assertEqual(result["shared_sources"], [["P", "Q"]])
        self.assertFalse(result["single_paper_matches"])
        self.assertFalse(result["conflicts"])
        self.assertNotIn("多篇", result["risk"])

    def test_two_windows_disagree_then_resolve_and_restore_the_same_claim(self):
        self.readings()
        original = comparison("规则", "P", "partial")
        other = comparison("用途", "Q", "same")
        self.overlap(original, comparison("规则", "Q", "different"), other)
        self.recommend()
        result = self.cli("assess", "V", window="C")
        self.assertIsNone(result["decision"])
        self.assertIsNone(self.advice())
        self.assertEqual(result["pending"], ["规则"])
        self.assertEqual(result["conflicts"][0]["papers"], ["P", "Q"])
        self.assertEqual([c["strongest"] for c in result["claims"]], ["unknown", "same"])
        self.assertEqual(self.cli("audit", "N")["findings"][0]["code"], "comparison_conflict")
        self.assertIn("V", self.cli("impact", "V")["alerts"][0]["affected"])
        self.overlap(original, comparison("规则", "Q", "partial"), other, rev=1)
        self.assertIsNone(self.cli("assess", "V")["decision"])
        self.recommend(rev=1)
        self.assertEqual(self.advice(), "continue")
        self.assertEqual(self.cli("assess", "V")["decision"]["verdict_next"], "continue")
        self.assertEqual(self.cli("resume")["active"]["id"], "W")

    def test_different_versions_do_not_conflict_and_audit_uses_original(self):
        self.readings("arXiv:2501.12345v1", "https://arxiv.org/pdf/2501.12345v2.pdf")
        self.overlap(comparison("规则", "P", "partial"), comparison("规则", "Q", "different"))
        result = self.cli("assess", "N")
        self.assertEqual(result["shared_sources"], [["P", "Q"]])
        self.assertFalse(result["conflicts"])
        self.save("reading", "Q", dict(paper("新精读"), source="arXiv:2501.12345v1"), rev=1)
        self.assertTrue(self.cli("assess", "N")["review"])
        self.assertNotIn("comparison_conflict", {f["code"] for f in self.cli("audit", "N")["findings"]})

    def test_distinct_publication_revisions_keep_their_own_judgments(self):
        self.readings(version="v2")
        self.overlap(comparison("规则", "P", "same"), comparison("规则", "Q", "different"))
        result = self.cli("assess", "N")
        self.assertFalse(result["conflicts"])
        self.assertEqual(result["single_paper_matches"], ["P"])

    def test_unidentified_readings_are_not_matched_by_placeholder(self):
        self.readings("unknown", "unknown")
        self.overlap(comparison("规则", "P", "partial"), comparison("规则", "Q", "different"),
                     comparison("用途", "?", "unknown"))
        result = self.cli("assess", "N")
        self.assertFalse(result["conflicts"])
        self.assertFalse(result["shared_sources"])
        self.assertEqual(result["pending"], ["用途"])

    def test_changed_simple_control_invalidates_investment_but_not_fixed_comparison(self):
        prepare = run_path(str(EXAMPLE / "prepare.py"))["prepare"]
        prepare(self.root / "K", "alpha")
        prepare(self.root / "updated", "beta")

        def compare(name):
            return self.cli("compare", f"K/{name}.csv", "K/echo.csv", "--id", "shift",
                            "--metric", "pulses", "--direction", "lower", "--scale", "raw",
                            "--match", "package", "engine", "quality", window="B")

        fixed = compare("local")
        self.assertEqual(fixed["mean_change"], -4.5)
        self.assertEqual(compare("beam")["improved_examples"][0]["id"], "s5")
        cheap = compare("table")
        self.assertEqual(cheap["wins"], 6)
        reading = dict(title="模拟论文 A", source="K/a.md", version="v2", access="excerpt",
                       method="一次残留", evidence=[dict(at="§3", level="body", claim="规则",
                       observation="只用上次换色残留", limit="没有测整包")])
        self.save("reading", "P", reading, kind="evidence", files=self.cli("fingerprint", "K/a.md")["files"])
        row = dict(claim="规则", paper="P", at="§3", shared="残留罚项", delta="两次历史",
                   verdict="partial", action="对照一次残留")
        self.save("overlap", "N", dict(scope="A", position="未证必要性", comparisons=[row]),
                  kind="evidence", depends={"I": 1, "P": 1})
        assessment = dict(idea="I", overlap="N", value_goal="method", beneficiary="印厂", baseline="查表",
                          threshold="六班都不超额", countercase="单步足够", probe="核一次历史",
                          positive="保留两步", negative="优先单步", budget="待批准", verdict_next="pilot",
                          residuals=[dict(claim="规则", priority="core", treatment="retain",
                                          remaining="第二次历史的作用", why="尚无单步对照")])
        self.save("value", "V", assessment, files={**fixed["files"], **cheap["files"]},
                  depends={"I": 1, "N": 1}, window="B")
        self.assertEqual(self.advice(), "pilot")
        (self.root / "K/table.csv").write_bytes((self.root / "updated/table.csv").read_bytes())
        self.assertIsNone(self.cli("assess", "V", window="C")["decision"])
        self.assertIsNone(self.advice())
        self.assertEqual(compare("local"), fixed)
        self.assertLess(compare("table")["wins"], 6)
        self.assertEqual(self.cli("resume")["active"]["id"], "W")
