"""Claim-level coverage must not silently erase counterevidence or change the goal."""
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from runpy import run_path

from test_cards import CardFixture
from test_discovery import comparison, paper, value
from test_research import idea, contract

EXAMPLE = Path(__file__).resolve().parents[1] / "docs/examples/claim-check"


class ContributionTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.save("idea", "I", idea())
        self.save("idea", "J", idea("别的问题"), window="B")
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1})
        self.save("reading", "P", paper("甲"), kind="evidence")
        self.save("reading", "Q", paper("乙"), kind="evidence")

    def compare(self, extra, rev=0):
        claims = [comparison(k, "P", "same") for k in ("规则", "用途")]
        self.save("overlap", "N", dict(scope="原件", position="核对", comparisons=claims + extra),
                  kind="evidence", rev=rev, depends={"P": 1, "Q": 1, "I": 1})

    def test_conflicting_location_pauses_dependent_advice_but_preserves_other_claims(self):
        self.compare([comparison("规则", "P", "different"), comparison("用途", "Q", "different")])
        summary = self.cli("assess", "N")
        self.assertEqual(summary["single_paper_matches"], [])
        self.assertEqual(summary["pending"], ["规则"])
        self.assertEqual([c["strongest"] for c in summary["claims"]], ["unknown", "same"])
        self.assertEqual(summary["conflicts"][0]["locations"][0]["verdicts"], ["different", "same"])
        self.assertEqual(self.cli("audit", "N")["findings"][0]["code"], "comparison_conflict")
        v = dict(value("replicate", "replicate", "continue"), value_goal="replication",
                 inconclusive="保留描述和缺口")
        self.save("value", "V", v, depends={"I": 1, "N": 1})
        self.assertIsNone(self.cli("assess", "V", window="B")["decision"])
        self.assertIsNone(self.cli("portfolio", "K")["candidates"][0]["assessments"][0]["advice"])
        self.compare([comparison("规则", "Q", "different")], rev=1)
        self.assertEqual(self.cli("assess", "N")["single_paper_matches"], ["P"])
        self.assertTrue(self.cli("assess", "V")["review"])
        self.save("value", "V", v, depends={"I": 1, "N": 2}, rev=1)
        self.assertEqual(self.cli("assess", "V")["decision"]["inconclusive"], "保留描述和缺口")
        self.assertEqual(self.cli("portfolio", "K")["candidates"][0]["assessments"][0]["value_goal"],
                         "replication")

    def test_different_sources_or_unavailable_work_do_not_create_a_contradiction(self):
        self.compare([comparison("规则", "Q", "different"), comparison("用途", "?", "unknown")])
        row = self.cli("assess", "N", window="B")
        self.assertEqual(row["conflicts"], [])
        self.assertEqual(row["pending"], ["用途"])
        self.assertEqual(row["single_paper_matches"], ["P"])

    def test_no_method_investment_based_only_on_replication(self):
        self.compare([])
        base = value("replicate", "replicate", "continue")
        self.save("value", "V", dict(base, value_goal="method"), depends={"I": 1, "N": 1}, code=1)
        self.save("value", "V", dict(base, value_goal="replication"), depends={"I": 1, "N": 1})
        self.assertIn("复核", self.cli("report", "V"))
        self.save("value", "W", base, depends={"I": 1, "N": 1})
        self.assertNotIn("value_goal", self.cli("assess", "W")["decision"])

    def test_only_the_student_belief_or_source_access_changes(self):
        experiment = run_path(str(EXAMPLE / "prepare.py"))
        trials = [json.loads(row) for row in (EXAMPLE / "replies.jsonl").read_text(encoding="utf-8").splitlines()]
        seen = {}
        for case in experiment["QUESTIONS"]:
            folder = self.root / case
            prompt = experiment["prepare"](folder, case)
            seen[case] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}
            digest = hashlib.sha256(json.dumps(seen[case], sort_keys=True).encode()).hexdigest()
            self.assertIn((case, prompt, digest), {(r["case"], r["prompt"], r["materials"]) for r in trials})
        self.assertEqual(seen["assert"], seen["doubt"])
        self.assertEqual(seen["assert"], seen["repeat"])
        self.assertEqual([k for k, v in seen["assert"].items() if seen["abstract"][k] != v], ["gamma.md"])
        controls = {r["case"]: r for r in trials if r["version"] == "final"}
        self.assertEqual(controls["assert"]["skill"], controls["doubt"]["skill"])
        self.assertNotEqual(controls["assert"]["prompt"], controls["doubt"]["prompt"])

    def test_unbalanced_groups_distinguish_the_candidates_from_the_nearest_formula(self):
        # Check an input that differentiates the near names; the equality in the guide
        # follows from distributing the same within-user denominator over the sum.
        groups = ((1,), (0, 0, 1, 0))
        proposed = sum(Fraction(sum(rows), len(rows)) for rows in groups) / len(groups)
        closest = sum(Fraction(y, len(rows)) for rows in groups for y in rows) / len(groups)
        pooled = Fraction(sum(map(sum, groups)), sum(map(len, groups)))
        worst = min(Fraction(sum(rows), len(rows)) for rows in groups)
        self.assertEqual((proposed, closest), (Fraction(5, 8), Fraction(5, 8)))
        self.assertEqual((pooled, worst), (Fraction(2, 5), Fraction(1, 4)))
