"""Cross-window, cross-module and backward-compatibility scenarios."""
import json
import sqlite3
import sys
from contextlib import closing
from unittest.mock import patch

from test_cards import CLI, CardFixture
from test_experiments import ExperimentFixture
from test_writing import review, revision

sys.path.insert(0, str(CLI.parent))
import memory


class NavigationTests(CardFixture):
    def task(self, key, *extra, window="A"):
        self.cli("save", key, "--rev", "0", "--question", key, "--finding", "初步结果",
                 "--location", f"草稿/{key}", "--next", f"核对{key}", *extra, window=window)

    def test_a_b_a_preserves_distinct_checkpoints_and_newest_revision(self):
        self.task("W")
        self.task("N")
        self.cli("focus", "W")
        self.cli("save", "W", "--rev", "1", "--location", "图注", "--next", "换图")
        self.assertEqual(self.cli("focus", "W")["stack"], ["W", "N", "W"])
        self.assertEqual(self.cli("back")["note"]["id"], "N")
        back = self.cli("back")
        self.assertEqual(back["note"]["rev"], 2)
        self.assertEqual(back["note"]["location"], "图注")
        self.assertEqual(back["return_point"]["location"], "草稿/W")
        self.assertFalse(back["return_point"]["basis_changed"])
        self.assertEqual(self.cli("resume")["return_point"], back["return_point"])
        self.cli("save", "W", "--rev", "1", "--next", "旧写入", code=3)
        self.cli("save", "W", "--rev", "2", "--next", "已回原处")
        self.assertIsNone(self.cli("resume")["return_point"])

    def test_same_task_different_windows_restore_and_isolate(self):
        self.task("W", window="private-window-a")
        self.cli("save", "W", "--rev", "1", "--location", "方法段", "--finding", "新依据", window="B")
        fresh = self.cli("resume", window="C")
        choices = fresh["return_choices"]
        self.assertCountEqual([p["location"] for p in choices], ["草稿/W", "方法段"])
        token = next(p["token"] for p in choices if p["location"] == "草稿/W")
        self.assertNotIn("private-window-a", json.dumps(self.cli("trails")))
        restored = self.cli("restore", token, window="C")
        self.assertTrue(restored["return_point"]["basis_changed"])
        self.assertEqual(restored["note"]["finding"], "新依据")
        self.assertEqual(self.cli("restore", token, window="C")["stack"], ["W"])
        self.assertEqual(self.cli("resume", window="B")["active"]["location"], "方法段")

    def test_focus_by_name_preserves_suspended_point_after_external_change(self):
        self.task("W")
        self.task("N")
        self.cli("save", "W", "--rev", "1", "--location", "另一个位置", window="B")
        target = self.cli("focus", "W")
        self.assertEqual(target["note"]["location"], "另一个位置")
        self.assertEqual(target["return_point"]["location"], "草稿/W")
        self.assertEqual(self.cli("back")["note"]["id"], "N")

    def test_migrate_path_not_just_last_task(self):
        self.task("P", "--state", "waiting")
        self.task("W")
        self.task("N")
        self.task("Y", window="C")
        route = self.cli("trails", "W", window="C")["routes"][0]
        self.assertEqual(route["stack"], ["P", "W", "N"])
        self.assertEqual(self.cli("restore", route["token"], window="C")["stack"], ["Y", "P", "W", "N"])
        for expected in ("W", "P", "Y"):
            self.assertEqual(self.cli("back", window="C")["note"]["id"], expected)
        self.assertEqual(self.cli("resume")["stack"], ["P", "W", "N"])
        self.cli("save", "N", "--rev", "1", "--state", "closed")
        self.cli("restore", route["token"], window="C", code=1)
        self.assertEqual(self.cli("resume", window="C")["stack"], ["Y"])

    def test_inactive_and_invalidated_tasks_remain_discoverable(self):
        self.task("active")
        self.task("park")
        self.task("done")
        self.task("current")
        self.cli("save", "park", "--rev", "1", "--state", "parked", window="B")
        self.cli("save", "done", "--rev", "1", "--state", "closed", window="B")
        self.assertEqual(self.cli("back")["note"]["id"], "active")
        self.cli("focus", "done", code=1)
        self.cli("save", "active", "--rev", "1", "--state", "closed")
        self.cli("save", "current", "--rev", "1", "--state", "parked")
        self.task("archived", "--depends", '{"done":2}', "--state", "closed")
        self.cli("save", "done", "--rev", "2", "--finding", "纠正旧数据")
        state = self.cli("resume", window="new")
        self.assertIsNone(state["active"])
        self.assertTrue(next(o for o in state["options"] if o["id"] == "archived")["review"])
        self.cli("save", "park", "--rev", "2", "--state", "open")
        self.assertEqual(self.cli("resume")["active"]["id"], "park")

    def test_legacy_stack_migrates_only_on_write(self):
        self.task("P", "--background")
        self.task("N", "--background")
        with closing(sqlite3.connect(self.root / ".research-mentor/memory.sqlite3")) as db:
            def columns():
                return [r[1] for r in db.execute("PRAGMA table_info(focus)")]
            self.assertEqual(columns(), ["window", "stack"])
            with db:
                db.execute("INSERT INTO focus VALUES(?,?)", ("old", '["P","N"]'))
            self.assertEqual(self.cli("resume", window="old")["stack"], ["P", "N"])
            self.assertNotIn("versions", columns())
            route = self.cli("trails")["routes"][0]
            self.assertEqual(self.cli("restore", route["token"])["note"]["id"], "N")
            self.assertIn("versions", columns())
            self.assertEqual(self.cli("back", window="old")["note"]["id"], "P")

    def test_related_links_do_not_invalidate_or_prove_results(self):
        self.task("P")
        self.task("log", "--kind", "evidence", "--depends", '{"P":1}')
        self.task("choice", "--kind", "decision", "--depends", '{"log":1}')
        self.task("draft", "--background")
        self.cli("save", "P", "--rev", "1", "--related", '["choice","draft"]')
        self.assertEqual(self.cli("resume")["active"]["basis"], 1)
        self.assertEqual(self.cli("trace", "draft")["related"], ["P"])
        self.assertEqual(self.cli("trace", "draft")["upstream"], [])
        self.assertFalse(self.cli("trace", "P")["downstream"][0]["basis_changed"])
        self.assertEqual(self.cli("resume")["context_count"], 3)
        self.assertFalse(self.cli("resume", "choice")["note"]["review"])
        self.cli("save", "P", "--rev", "2", "--finding", "更改实验条件")
        self.assertTrue(self.cli("resume", "choice")["note"]["review"])
        self.assertFalse(self.cli("resume", "draft")["note"]["review"])
        self.assertTrue(self.cli("trace", "P")["downstream"][0]["basis_changed"])
        for bad in ('["P"]', '["log","log"]', '["unknown"]', '[1]'):
            self.cli("save", "P", "--rev", "3", "--related", bad, code=1)

    def test_hash_shared_files_once_per_resume_and_refresh_on_next_read(self):
        path = self.root / "raw.csv"
        path.write_text("before")
        files = self.cli("fingerprint", path.name)["files"]
        book = memory.Notebook(self.root, window="A")
        self.task("T")
        for i in range(15):
            book.save(f"item{i}", 0, kind="evidence", question="测量", finding="有待核",
                      next_step="复核", files=files, related=["T"])
        with patch.object(memory, "fingerprint", wraps=memory.fingerprint) as measure:
            state = book.resume()
            self.assertEqual((len(state["context"]), state["context_count"]), (8, 15))
            self.assertEqual(measure.call_count, 1)
            path.write_text("after")
            self.assertTrue(all(n["review"] for n in book.resume()["context"]))
            self.assertEqual(measure.call_count, 2)
        self.assertIn("review", self.cli("search", "测量")["matches"][0])

    def test_off_survives_unreadable_instruction_entry(self):
        self.task("A")
        entry = self.root / "AGENTS.md"
        entry.write_bytes(b"\xff\xfe")
        response = self.cli("off")
        self.assertFalse(response["enabled"])
        self.assertIn("warning", response)
        self.assertEqual(entry.read_bytes(), b"\xff\xfe")
        self.assertNotIn("options", self.cli("resume"))
        self.cli("trace", "A", code=1)
        self.cli("trails", code=1)
        self.cli("restore", "anything", code=1)


class IntegrationTests(ExperimentFixture):
    def test_running_record_is_visible_without_stealing_focus(self):
        self.save("plan", "P", self.plan(), state="waiting")
        self.save("run", "R", self.attempt(status="running"), kind="evidence", depends={"P": 1})
        self.cli("save", "W", "--rev", "0", "--question", "方法", "--finding", "待核", "--next", "改稿")
        view = self.cli("resume")
        self.assertEqual(view["active"]["id"], "W")
        job, = self.cli("resume", window="fresh")["recorded_running"]
        self.assertEqual((job["id"], job["plan"], job["arm"]), ("R", "P", "baseline"))
        self.save("run", "R", self.attempt(status="interrupted"), rev=1)
        self.assertFalse(self.cli("resume")["recorded_running"])

    def test_full_chain_prior_art_and_measurement_change_independently(self):
        self.save("survey", "S", dict(scope="教学资料", gaps="无外部检索", papers=[
            dict(title="甲", source="prior.md", decision="keep", reason="比较重排")],
            queries=[dict(date="2026-01-02", source="本地", query="重排", outcome="甲")]))
        prior = self.root / "prior.md"
        prior.write_text("§3 按分差触发")
        self.save("reading", "L", dict(title="甲", source="prior.md", version="v1",
                  access="excerpt", method="分差触发", evidence=[dict(at="§3", level="body",
                  claim="按分差触发", observation="按分差触发", limit="未报告耗时")]),
                  files=self.cli("fingerprint", "prior.md")["files"], related=["S"], kind="evidence")
        self.save("idea", "I", dict(origin="教学查询", value="核对排序贡献", hypothesis="重排提高命中",
                  rival="扩大候选池", prediction="同池有净增", test="固定候选",
                  falsifier="无净增", budget="一次"), related=["L"])
        self.save("overlap", "N", dict(scope="甲 §3", position="不主张首创",
                  comparisons=[dict(claim="重排", paper="L", at="§3", shared="排序",
                  delta="触发条件", verdict="partial", action="仅报告实测")]),
                  depends={"L": 1}, related=["I"])
        self.save("plan", "P", self.plan(), depends={"I": 1}, related=["N"])
        self.pilot()
        result = self.compare()
        for key, arm in [("B", "baseline"), ("R", "rerank")]:
            path = f"toy/{arm}.csv"
            self.save("run", key, self.attempt(arm), depends={"P": 1},
                      kind="evidence", files={path: result["files"][path]})
        self.save("analysis", "A", self.analysis(), depends={"B": 1, "R": 1}, kind="evidence")
        self.save("diagnosis", "D", self.diagnosis(), depends={"A": 1})
        self.save("improvement", "J", self.improvement(), depends={"D": 1}, kind="decision")
        self.cli("save", "P", "--rev", "1", "--related", '["N","J"]', "--background")
        self.save("claim", "C", dict(statement="同池净增一次", prior="与甲部分重合",
                  support="effect", basis="4/6 vs 3/6", limit="构造查询", rewrite="同池命中 4/6"),
                  depends={"A": 1, "N": 1}, kind="evidence")
        (self.root / "table.md").write_text("| 原排序 | 重排 |\n|---|---|\n|3/6|4/6|")
        self.save("figure", "F", dict(purpose="比较", source="A", encoding="计数", artifact="table.md",
                  caption="六条", inspection="核对"), depends={"A": 1}, kind="evidence",
                  files=self.cli("fingerprint", "table.md")["files"])
        self.save("paper", "W", dict(reader="同行", problem="重排有用吗", story="同池对照",
                  boundary="构造查询", sections=[dict(at="摘要", question="命中",
                  evidence="表1", draft="5/6")]), depends={"C": 1, "F": 1}, location="摘要")
        self.save("review", "V", review(), depends={"W": 1})
        (self.root / "v2.md").write_text("重排变化。摘要：同池命中 4/6")
        self.save("revision", "X", revision(), depends={"V": 1},
                  files=self.cli("fingerprint", "v2.md")["files"])
        self.assertEqual({m["module"] for m in self.cli("search")["matches"]}, memory.cards.RESEARCH_TYPES)
        self.assertFalse(self.cli("resume", "X")["note"]["review"])
        route = self.cli("trails", "W", window="B")["routes"][0]
        self.assertEqual(self.cli("restore", route["token"], window="B")["note"]["id"], "X")
        self.cli("back", window="B")
        self.assertEqual(self.cli("back", window="B")["note"]["id"], "W")
        self.assertEqual(self.cli("resume")["active"]["id"], "X")

        def flagged():
            state = self.cli("resume", window="fresh")
            return {item["id"] for item in state["options"] if item["review"]}

        def audited():
            view = self.cli("audit", "X", window="B")
            # Both figure and claim cite the analysis. Visit that version only once.
            self.assertEqual([r["id"] for r in view["records"]].count("A"), 1)
            self.assertEqual({r["issue"] for r in view["receipts"]}, {"S1", "S2"})
            self.assertEqual(self.cli("resume", window="B")["active"]["id"], "W")
            return {r["id"] for r in view["findings"] if r["code"] == "stale"}

        self.assertEqual(audited(), set())
        prior.write_text("§3 始终重排")
        self.assertEqual(flagged(), {"L", "N", "C", "W", "V", "X"})
        self.assertEqual(audited(), {"L", "N", "C", "W", "V", "X"})
        prior.write_text("§3 按分差触发")
        (self.root / "toy/rerank.csv").write_text("new results")
        self.assertEqual(flagged(), {"R", "A", "D", "J", "C", "F", "W", "V", "X"})
        # D and J are affected but were never cited by the revision.
        self.assertEqual(audited(), {"R", "A", "C", "F", "W", "V", "X"})
        trace = self.cli("trace", "R", window="B")
        self.assertEqual(sum(e["child"] == "W" for e in trace["downstream"]), 2)
        self.assertFalse(next(e["basis_changed"] for e in trace["upstream"] if e["parent"] == "P"))
        self.cli("save", "X", "--rev", "1", "--state", "closed", code=1)
