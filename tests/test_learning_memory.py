"""Independent CLI windows over synthetic, project-local teaching evidence."""
import sqlite3
from contextlib import closing

from test_cards import CardFixture
from test_guidance import attempt, talk


def record(material="表1", result="independent", **fields):
    data = attempt(material, result, "分母" if result == "miss" else "-")
    data.update(area="图像", material_key="digits/grouping")
    data.update(fields)
    return data


class LearningMemoryTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.cli("save", "A", "--rev", "0", "--question", "核原图", "--finding", "待核", "--next", "复算")
        self.db = self.root / ".research-mentor/memory.sqlite3"
        self.exercise = dict(task="A", topic="指标单位", material="表1", criterion="说明分母",
                             area="图像", material_key="digits/grouping", answer_shown="unshown")

    def coach(self, area="图像"):
        return self.cli("coach", "指标单位", "--area", area, window="new")

    def test_same_topic_separate_areas_legacy_and_duplicate_materials(self):
        self.save("learning", "L", attempt("表1", "independent"))
        self.save("learning", "A1", record())
        self.save("learning", "B1", record("检索表2", area="检索", material_key="q2"), window="B")
        self.save("learning", "B2", record("改名", area="检索", material_key="q2"), window="C")
        self.assertEqual({s["area"] for s in self.cli("coach")["skills"]}, {None, "图像", "检索"})
        item, = self.coach("检索")["skills"]
        self.assertEqual([a["id"] for a in item["attempts"]], ["B2"])
        self.assertEqual(item["mode"], "independent_try")
        self.assertEqual(self.coach("新方向")["skills"], [])
        self.assertEqual(len(self.cli("coach", "--area", "图像")["skills"]), 1)
        self.assertNotIn("area", self.cli("schema", "learning")["data"])
        self.assertIn("implication", self.cli("schema", "learning", "--extended")["data"])
        self.assertIn("answer_shown", self.cli("schema", "exercise", "--extended")["data"])
        self.assertIn("学生尝试", self.cli("report", "L"))

    def test_two_sources_same_label_days_and_correction_do_not_inflate_evidence(self):
        self.save("learning", "L", record())
        self.save("learning", "M", record(material_key="paper2/table1"))
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("UPDATE notes SET saved=datetime('now','-2 days') WHERE id IN ('M','L')")
        item, = self.coach()["skills"]
        self.assertEqual((item["mode"], item["independent_days"]), ("transfer", 1))
        self.save("learning", "M", record(result="guided", material_key="paper2/table1",
                  help_given="prompted", implication="保留一个分组提示"), rev=1, window="B")
        entry = self.coach()["skills"][0]["attempts"][0]
        self.assertEqual(entry["day"], item["attempts"][0]["day"])
        self.assertEqual(entry["implication"], "保留一个分组提示")
        self.assertEqual(self.cli("history", "M", "1")["historical"]["card"]["data"]["performance"], "independent")
        self.assertIn("保留一个分组提示", self.cli("report", "M"))
        self.save("learning", "N", record(material_key="paper3/table1"))
        self.assertEqual(self.coach()["skills"][0]["independent_days"], 2)

    def test_stale_correction_never_reactivates_superseded_error_or_success(self):
        self.save("learning", "M", record(result="miss"))
        self.save("learning", "S", record(material_key="other"))
        path = self.root / "sample.csv"
        path.write_text("first")
        files = self.cli("fingerprint", "sample.csv")["files"]
        self.save("learning", "C", record("改名", "guided"), files=files)
        self.save("learning", "D", record(result="miss", material_key="other"), files=files)
        self.assertEqual(self.coach()["skills"][0]["mode"], "correct")
        path.write_text("changed")
        state = self.coach()
        self.assertEqual(state["skills"], [])
        self.assertCountEqual(state["excluded"], ["C", "D"])
        self.assertEqual(self.cli("resume")["coaching"], [])
        self.save("learning", "R", record(result="self_report"))
        item, = self.coach()["skills"]
        self.assertEqual((item["mode"], item["attempts"]), ("check", []))

    def test_exposure_across_windows_and_priority_of_research_work(self):
        self.save("exercise", "E", self.exercise, depends={"A": 1})
        self.cli("save", "W", "--rev", "0", "--question", "改摘要", "--finding", "初稿", "--next", "改图注")
        self.save("exercise", "E", dict(self.exercise, answer_shown="shown"), rev=1, window="B")
        self.save("exercise", "E", self.exercise, rev=1, window="A", code=3)
        self.save("exercise", "E", self.exercise, rev=2, window="A", code=1)
        fresh = self.cli("resume", window="C")
        self.assertEqual(fresh["exercises"][0]["answer_shown"], "shown")
        self.assertEqual(fresh["coaching"], [])
        self.save("learning", "L", record("换了表名"), code=1)
        for ref in ("E@1", "E@2"):
            self.save("learning", "L", record(exercise_ref=ref, help_given="unaided"), code=1)
        prior = record(exercise_ref="E@1", help_given="prior_attempt")
        self.save("learning", "L", prior, code=1)
        self.save("learning", "L", prior, reason="原提交带时间，早于展示", window="C")
        self.cli("save", "E", "--rev", "2", "--state", "closed", window="B")
        self.assertFalse(self.cli("resume", "L")["note"]["review"])
        self.assertEqual(self.cli("resume")["stack"], ["A", "W"])
        self.assertEqual(self.cli("back")["note"]["next_step"], "复算")
        self.assertEqual(self.cli("resume", window="C")["stack"], [])

    def test_later_exposure_does_not_relabel_an_existing_attempt(self):
        self.save("exercise", "E", self.exercise, depends={"A": 1})
        self.save("learning", "L", record(exercise_ref="E@1", help_given="unaided"))
        self.save("exercise", "E", dict(self.exercise, answer_shown="shown"), rev=1, window="B")
        self.cli("save", "L", "--rev", "1", "--next", "换材料")
        self.assertEqual(self.coach()["skills"][0]["mode"], "independent_try")

    def test_no_credit_for_unknown_help_wrong_exercise_or_disclosed_solution(self):
        legacy = {k: self.exercise[k] for k in ("task", "topic", "material", "criterion")}
        self.save("exercise", "OLD", legacy, depends={"A": 1})
        self.assertEqual(self.cli("resume")["exercises"][0]["answer_shown"], "unknown")
        self.save("learning", "L", dict(attempt("表1", "independent"), exercise_ref="OLD@1",
                  help_given="unaided"), code=1)
        self.save("exercise", "E", self.exercise, depends={"A": 1})
        for patch in [dict(help_given=k) for k in ("worked_step", "solution", "unknown", "prompted")] + [
            dict(exercise_ref=v) for v in ("A@1", "E", "E@0", "E@8", "E@bad")
        ] + [dict(area="检索"), dict(topic="另一个判断"), dict(material_key="elsewhere")]:
            with self.subTest(patch=patch):
                data = dict(record(exercise_ref="E@1", help_given="unaided"), **patch)
                self.save("learning", "L", data, code=1)
        self.save("learning", "L", record(exercise_ref="E@1"), code=1)
        self.save("learning", "L", record(result="guided", help_given="unaided"), code=1)
        self.save("learning", "L", record(exercise_ref="E@1", help_given="unaided"), depends={"E": 1}, code=1)
        self.assertFalse(self.coach()["skills"])
        self.save("learning", "L", record(result="guided", exercise_ref="E@1", help_given="prompted"))
        self.assertEqual(self.coach()["skills"][0]["mode"], "hint")

    def test_compact_resume_survives_many_unrelated_topics_and_respects_privacy(self):
        self.save("learning", "L", record(result="miss", slip="私下错因", implication="私下提示"), related=["A"])
        self.save("learning", "R", record("第二份", "miss", slip="私下错因", material_key="q2"))
        for i in range(7):
            self.save("learning", f"B{i}", record(topic=f"写作{i}", area="写作"), window="B")
        snapshot = self.db.read_bytes()
        view = self.cli("resume")
        self.assertEqual(len(view["coaching"]), 6)
        self.assertEqual(view["coaching"][0]["mode"], "demonstrate")
        self.assertNotIn("私下", str(view))
        self.assertIn("私下提示", str(self.coach()))
        self.assertNotIn("私下", str(self.cli("board")))
        self.assertNotIn("私下", str(self.cli("audit", "L")))
        self.assertEqual(snapshot, self.db.read_bytes())
        self.save("meeting", "G", talk(), depends={"L": 1}, code=1)
        other = CardFixture()
        other.setUp()
        self.addCleanup(other.doCleanups)
        self.assertFalse(other.cli("coach", "--area", "图像")["skills"])
        self.cli("settings", "--learning", "off", "--rev", "0")
        self.assertEqual(self.cli("resume")["coaching"], [])
        self.assertFalse(self.coach()["skills"])
        self.save("learning", "M", record(), code=1)
        self.assertEqual(self.cli("resume")["active"]["id"], "A")
