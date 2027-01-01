"""Distinguish a search in a source field from an actual search back in the target."""
import hashlib
import json
from pathlib import Path
from runpy import run_path

from test_cards import CardFixture
from test_discovery import paper

EXAMPLE = Path(__file__).resolve().parents[1] / "docs/examples/method-search"


def survey():
    return json.loads((EXAMPLE / "search.json").read_text(encoding="utf-8"))


def transfer():
    return dict(paper="P", at="§2", domain="遥感", target="检索评测下的测量目标", return_domain="检索评测",
                mechanism="按独立对象汇总", breaks="采样方案不同", adapt="另核原分母", backsearch="S",
                baseline="请求等权", probe="比两个平均", reject="无映射",
                mapping=[dict(source_role="地区", target_role="用户", assumption="有稳定标识")])


class SearchEvidenceTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.save("reading", "P", paper("教学材料"), kind="evidence")
        self.cli("save", "K", "--rev", "0", "--question", "分析", "--finding", "读过", "--next", "验映射")

    def test_separate_wrong_field_pending_legacy_and_zero_hits_with_revision_history(self):
        base = survey()
        source, back = base["queries"][1:3]
        legacy = {k: v for k, v in source.items() if k not in ("search_domain", "search_route")}
        cases = [
            ([source], "missing_return"),
            ([source, dict(back, search_domain="天文")], "wrong_return_domain"),
            ([source, dict(back, search_state="planned")], "unfinished_search"),
            ([source, dict(back, outcome="尚未执行")], "unfinished_search"),
            ([source, legacy, dict(back, outcome="未命中")], "recorded"),
            (base["queries"], "recorded"),
        ]
        for i, (rows, expected) in enumerate(cases):
            self.save("survey", "S", dict(base, queries=rows), rev=i, kind="evidence", window="B")
            if i:
                old = self.cli("audit", "T")
                self.assertEqual(old["records"][-1]["return_search"]["status"], cases[i-1][1])
                self.assertTrue(self.cli("resume", "T")["note"]["review"])
            self.save("transfer", "T", transfer(), rev=i, depends={"P": 1, "S": i + 1}, window="B")
            report = self.cli("audit", "T", window="C")
            progress = report["records"][-1]["return_search"]
            self.assertEqual(progress["status"], expected)
            view = self.cli("impact", "T", window="B")
            self.assertEqual(bool(view["alerts"]), expected != "recorded")
            self.assertEqual(bool(report["findings"]), expected != "recorded")
            if view["alerts"]:
                self.assertEqual(view["alerts"][0]["reason"], expected)
            self.assertIn("类比", self.cli("report", "S"))
        self.assertEqual(self.cli("resume")["active"]["id"], "K")

    def test_legacy_scope_is_not_a_verified_return(self):
        old = dict(source="图书馆", date="2026-12-01", query="地区", outcome="未命中")
        self.save("survey", "S", dict(survey(), queries=[old]), kind="evidence")
        data = transfer()
        data.pop("return_domain")
        self.save("transfer", "T", data, depends={"S": 1, "P": 1})
        record = self.cli("audit", "T")["records"][-1]
        self.assertEqual(record["return_search"]["status"], "legacy_unverified")
        self.assertFalse(self.cli("impact", "T")["alerts"])
        self.save("transfer", "T", transfer(), depends={"S": 1, "P": 1}, rev=1)
        self.assertEqual(self.cli("impact", "T")["alerts"][0]["reason"], "missing_return")

    def test_reject_half_tagged_queries_and_nonexistent_routes(self):
        row = survey()["queries"][0]
        for broken in [dict(row, search_route="found"), dict(row, search_domain="?"),
                       {k: v for k, v in row.items() if k != "search_domain"},
                       {k: v for k, v in row.items() if k != "search_route"}]:
            self.save("survey", "S", dict(survey(), queries=[broken]), kind="evidence", code=1)
        self.assertNotIn("search_domain", self.cli("schema", "survey")["data"]["queries"][0])
        self.assertIn("search_domain", self.cli("schema", "survey", "--extended")["data"]["queries"][0])
        self.assertIn("return_domain", self.cli("schema", "transfer", "--extended")["data"])

    def test_replay_keeps_the_homonym_and_changes_only_the_foreign_source(self):
        prep = run_path(str(EXAMPLE / "prepare.py"))["prepare"]
        trials = [json.loads(row) for row in (EXAMPLE / "replies.jsonl").read_text(encoding="utf-8").splitlines()]
        for case in ("shelf", "thin"):
            folder = self.root / case
            prompt = prep(folder, case)
            hashes = {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in folder.rglob("*") if p.is_file()}
            digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
            self.assertIn((case, prompt, digest), {(r["case"], r["prompt"], r["materials"]) for r in trials})
        self.assertNotIn("§4", (self.root / "thin/reading-room/n2.md").read_text(encoding="utf-8"))
