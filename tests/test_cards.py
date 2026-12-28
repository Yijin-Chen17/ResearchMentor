"""Study card integration tests with fictional evidence only."""
import json
import sqlite3
import subprocess
import sys
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

CLI = Path(__file__).resolve().parents[1] / "research-mentor/scripts/mentor.py"


class CardFixture(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cli("on")

    def cli(self, *args, payload=None, window="A", code=0):
        p = subprocess.run([sys.executable, "-B", CLI, "--window", window, *args],
                           cwd=self.root, text=True, capture_output=True, timeout=60 if args[0] == "plot" else 10,
                           input=json.dumps(payload) if payload is not None else "")
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        if args[0] in ("report", "brief") and not code:
            return p.stdout
        return json.loads(p.stderr if code else p.stdout)

    def save(self, module, key, data, rev=0, code=0, window="A", **extra):
        payload = dict(question="测试问题", finding="初步判断", next_step="复核", data=data)
        payload.update(extra)
        return self.cli("card", module, key, "--rev", str(rev), payload=payload, code=code, window=window)


class CardTests(CardFixture):
    def reading(self, access="full", level="body", at="Table 1"):
        return dict(title="教学样例", source="alpha.md", version="v1", access=access,
                    method="分班观察", evidence=[dict(at=at, level=level, claim="提高表现",
                    observation="64% | 70%", limit="班级差异")])

    def overlap(self, verdict="same", key="P", at="Table 1"):
        return dict(scope="仅限本地样例", position="改写贡献",
                    comparisons=[dict(claim="改进", paper=key, at=at,
                    shared="组间比较", delta="无已知增量", verdict=verdict, action="复查")])

    def idea(self):
        return dict(origin="表1", value="指导反馈", hypothesis="反馈影响表现", rival="练习次数",
                    prediction="同次数下仍有差别", test="等次数分组", falsifier="稳定差异消失",
                    budget="仅检查现有记录")

    def survey(self):
        return dict(scope="课堂练习", gaps="本地资料", queries=[dict(date="2026-01-02",
                    source="本地", query="练习", outcome="匹配")],
                    papers=[dict(title="教学样例", source="doi:10.0000/example",
                                 decision="keep", reason="符合纳入条件")])

    def test_cross_window_pipeline_and_invalidation(self):
        (self.root / "alpha.md").write_text("teaching fixture")
        files = self.cli("fingerprint", "alpha.md")["files"]
        self.save("survey", "S", self.survey())
        self.save("reading", "P", self.reading(), files=files, kind="evidence")
        self.save("idea", "I", self.idea(), depends={"P": 1})
        self.save("overlap", "N", self.overlap(), depends={"P": 1, "I": 1})
        self.assertEqual(self.cli("back")["note"]["id"], "I")
        self.assertEqual(self.cli("resume", "N", window="B")["note"]["depends"], {"P": 1, "I": 1})
        self.assertIn("Table 1", self.cli("report", "N", window="B"))
        self.assertIn(r"64% \| 70%", self.cli("report", "P"))
        self.assertEqual(self.cli("search", "练习次数")["matches"][0]["id"], "I")
        (self.root / "alpha.md").write_text("v2")
        self.assertIn("待复核", self.cli("report", "N"))
        self.assertTrue(self.cli("resume", "I")["note"]["review"])
        self.assertFalse(self.cli("resume", "S")["note"]["review"])
        self.save("overlap", "N", self.overlap(), rev=1, code=3)

    def test_abstract_only_is_uncertain_even_if_full_text_is_claimed_elsewhere(self):
        self.save("reading", "P", self.reading("abstract"), code=1)
        self.save("reading", "P", self.reading("abstract", "abstract", "摘要"))
        for verdict in ("same", "partial", "different"):
            self.save("overlap", "N", self.overlap(verdict, at="摘要"), depends={"P": 1}, code=1)
        self.save("overlap", "N", self.overlap("unknown", at="摘要"), depends={"P": 1})
        self.assertIn("证据不足", self.cli("report", "N"))
        self.save("reading", "P", dict(self.reading(), source="updated.md"), rev=1)
        report = self.cli("report", "N")
        self.assertIn("待复核", report)
        self.assertIn("alpha.md", report)
        self.assertNotIn("updated.md", report)
        self.save("overlap", "N", self.overlap(), rev=1, depends={"P": 2})
        self.assertNotIn("待复核", self.cli("report", "N"))
        self.assertIn("updated.md", self.cli("report", "N"))

    def test_wrong_source_or_locator_and_no_work_found(self):
        self.save("reading", "P", self.reading())
        self.save("overlap", "N", self.overlap(), code=1)
        self.save("overlap", "N", self.overlap(at="Fig. 7"), depends={"P": 1}, code=1)
        self.save("overlap", "N", self.overlap("first"), depends={"P": 1}, code=1)
        self.save("idea", "I", self.idea())
        self.save("overlap", "N", self.overlap(key="I"), depends={"I": 1}, code=1)
        self.save("overlap", "N", self.overlap("same", "?"), code=1)
        self.save("overlap", "N", self.overlap("unknown", "?", "未检出"))

    def test_duplicate_doi_arxiv_and_empty_result(self):
        for first, second in [("doi:10.1234/AB", "https://doi.org/10.1234/ab"),
                              ("arXiv:2501.01234v1", "https://arxiv.org/pdf/2501.01234v3.pdf")]:
            data = self.survey()
            paper = data["papers"][0]
            data["papers"] = [dict(paper, source=first), dict(paper, source=second)]
            self.assertIn("Repeated source", self.save("survey", "S", data, code=1)["detail"])
        data["papers"] = []
        data["queries"][0]["outcome"] = "无匹配"
        self.save("survey", "S", data)
        self.assertIn("未登记", self.cli("report", "S"))

    def test_missing_or_empty_fields_and_bad_dates(self):
        for field in ("rival", "falsifier", "test"):
            data = self.idea()
            data[field] = " "
            self.save("idea", "I", data, code=1)
        data = self.survey()
        data["queries"][0]["date"] = "2025-02-29"
        self.save("survey", "S", data, code=1)
        self.save("survey", "S", dict(data, queries=[]), code=1)
        self.save("reading", "P", dict(self.reading(), evidence=[]), code=1)
        self.assertFalse(self.cli("resume")["options"])

    def test_card_history_and_progress_edits(self):
        self.save("reading", "P", self.reading())
        self.save("overlap", "N", self.overlap(), depends={"P": 1})
        self.cli("save", "P", "--rev", "1", "--next", "改为读附录")
        self.assertFalse(self.cli("resume", "N")["note"]["review"])
        self.cli("save", "P", "--rev", "2", "--finding", "跳过验证", code=1)
        self.save("idea", "P", self.idea(), rev=2, code=1)
        self.save("reading", "P", self.reading(), rev=1, code=3)
        self.save("reading", "P", dict(self.reading(), version="v2"), rev=2)
        self.assertTrue(self.cli("resume", "N")["note"]["review"])
        old = self.cli("history", "P", "1")["historical"]
        self.assertEqual(old["card"]["data"]["version"], "v1")

    def test_old_notes_stay_compatible(self):
        self.cli("save", "legacy", "--rev", "0", "--question", "旧", "--finding", "旧证据", "--next", "继续")
        with closing(sqlite3.connect(self.root / ".research-mentor/memory.sqlite3")) as db, db:
            row = json.loads(db.execute("SELECT body FROM notes").fetchone()[0])
            row.pop("card", None)
            db.execute("UPDATE notes SET body=?", (json.dumps(row),))
        self.cli("save", "legacy", "--rev", "1", "--next", "新待办")
        self.assertEqual(self.cli("resume")["active"]["basis"], 1)
        self.save("idea", "legacy", self.idea(), rev=2)
        self.assertEqual(self.cli("resume")["active"]["basis"], 3)

    def test_disabled_and_schema(self):
        self.cli("off")
        self.save("idea", "I", self.idea(), code=1)
        self.assertEqual(set(self.cli("schema", "idea")["data"]), set(self.idea()))
        self.cli("report", "I", code=1)

    def test_next_exercise_resumes_without_loading_the_whole_card(self):
        self.save("reading", "P", self.reading())
        self.cli("save", "P", "--rev", "1", "--next", "表1中另一个混杂因素是什么？")
        active = self.cli("resume", window="student")["active"]
        self.assertEqual(active["module"], "reading")
        self.assertNotIn("card", active)
        self.assertIn("混杂因素", active["next_step"])
        note = self.cli("resume", "P", window="student")["note"]
        self.assertEqual(note["basis"], 1)
        self.assertEqual(note["card"]["data"], self.reading())
