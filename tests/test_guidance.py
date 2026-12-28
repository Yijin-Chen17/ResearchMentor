"""Evidence for personalization, periodic project snapshots and audience-safe outlines."""
import json
import sqlite3
from contextlib import closing
from datetime import date, timedelta

from test_cards import CardFixture


def attempt(material, outcome, error="-", topic="指标单位"):
    return dict(topic=topic, material=material, performance=outcome, observed="学生尝试",
                slip=error, practice="换一份表")


def milestone(days):
    return dict(deliverable="一张配对图", acceptance="每个点能从数据复算", owner="待确认",
                due=(date.today()+timedelta(days=days)).isoformat(), blocker="-")


def retrospective(cursor):
    return dict(period="本周", cursor=cursor, previous="上次约定已核对", changed="原主张收缩",
                attribution="导师提出", lesson="先看每条记录", commitment="下周复核分母")


def direction(choice):
    return dict(objective="减少误伤", prior="教学例", evidence="反例", resources="两天",
                choice="暂缓", verdict_next=choice, authority="advice", checkpoint=date.today().isoformat(),
                stop_rule="新数据到达再考虑", alternatives=[
                    dict(route="暂停", cost="无", test="核数据可获得性", switch_if="可获得"),
                    dict(route="追加测试", cost="一天", test="配对再测", switch_if="未改善")])


def talk():
    return dict(audience="组内", minutes="2", headline="分数差门控有回退", request="需要新数据",
                follow_up="固定分母", segments=[dict(seconds="45", message="问题",
                    visual="示意图", speech="考察同池排序"), dict(seconds="60", message="边界",
                    visual="表1", speech="需要独立观察")],
                questions=[dict(ask="有多快", answer="没有计时数据")])


class GuidanceTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.cli("save", "W", "--rev", "0", "--question", "主任务", "--finding", "旧观察", "--next", "查表")

    def age(self, key, days):
        with closing(sqlite3.connect(self.root / ".research-mentor/memory.sqlite3")) as db, db:
            db.execute("UPDATE notes SET saved=datetime('now',?) WHERE id=?", (f"-{days} days", key))

    def mode(self):
        return self.cli("coach", "指标单位", window="other")["skills"][0]["mode"]

    def test_adapt_to_work_across_windows_without_global_skill_labels(self):
        self.save("learning", "A", attempt("表1", "miss", "分母"))
        self.save("learning", "A2", attempt("表1", "miss", "分母"))
        self.assertEqual(self.mode(), "correct")
        self.save("learning", "B", attempt("表2", "miss", "分母"))
        self.assertEqual(self.mode(), "demonstrate")
        self.save("learning", "C", attempt("表3", "guided"))
        self.assertEqual(self.mode(), "hint")
        self.save("learning", "D", attempt("表4", "independent"))
        self.assertEqual(self.mode(), "independent_try")
        self.save("learning", "E", attempt("表5", "independent"))
        self.save("learning", "F", attempt("表6", "guided", topic="证明"))
        self.assertEqual(self.mode(), "transfer")
        self.assertEqual(self.cli("coach", "证明")["skills"][0]["mode"], "hint")
        self.cli("save", "E", "--rev", "1", "--state", "parked")
        self.assertEqual(self.mode(), "independent_try")
        self.save("learning", "D", attempt("表4", "guided"), rev=1)
        self.assertEqual(self.mode(), "hint")
        self.assertEqual(self.cli("resume")["stack"], ["W"])

    def test_self_report_habit_staleness_and_aging(self):
        self.save("learning", "L", attempt("口述", "self_report"))
        self.save("learning", "H", attempt("检查表", "habit"))
        self.assertEqual(self.mode(), "check")
        self.save("learning", "wrong", attempt("表1", "miss"), code=1)
        self.save("learning", "wrong", attempt("表1", "independent", "分母"), code=1)
        path = self.root / "table"
        path.write_text("first")
        self.save("learning", "M", attempt("表", "independent"), files=self.cli("fingerprint", "table")["files"])
        self.age("M", 31)
        self.cli("save", "M", "--rev", "1", "--next", "练习")
        self.assertEqual(self.mode(), "refresh")
        path.write_text("changed")
        self.assertEqual(self.mode(), "check")
        self.assertEqual(self.cli("coach")["excluded"], ["M"])

    def test_settings_are_versioned_and_learning_pause_leaves_history(self):
        self.save("learning", "L", attempt("一", "guided"), related=["W"])
        self.assertEqual(self.cli("settings")["settings"]["review_days"], 7)
        self.cli("settings", "--rev", "0", "--learning", "off", "--review-days", "0")
        self.cli("settings", "--rev", "0", "--learning", "on", window="B", code=3)
        self.cli("settings", "--rev", "1", "--review-days", "-1", code=1)
        self.save("learning", "L2", attempt("二", "guided"), code=1)
        view = self.cli("resume", window="B")
        self.assertEqual(view["coaching"], [])
        self.assertEqual(view["context"], [])
        self.assertIsNone(view["management"]["next_review"])
        self.assertEqual(self.cli("coach")["skills"], [])
        self.assertIn("学生尝试", self.cli("report", "L"))
        self.cli("settings", "--rev", "1", "--learning", "on", "--review-days", "14")
        self.assertEqual(self.mode(), "hint")
        self.cli("off")
        for cmd in ("coach", "settings", "board"):
            self.cli(cmd, code=1)

    def test_reflection_boundary_survives_concurrent_work_and_partial_reports(self):
        self.age("W", 9)
        start = self.cli("board")
        self.assertTrue(start["review_due"])
        self.assertEqual(start["cursor"], "W@1")
        self.cli("save", "W", "--rev", "1", "--finding", "反例", window="B")
        self.save("reflection", "Week1", retrospective(start["cursor"]), depends={"W": 1}, code=3)
        self.save("reflection", "Week1", retrospective(start["cursor"]))
        board = self.cli("board", window="B")
        self.assertEqual([(e["id"], e["rev"]) for e in board["changes"]], [("W", 2)])
        self.assertFalse(board["review_due"])
        self.assertEqual(board["last_commitment"], "下周复核分母")
        self.save("reflection", "partial", retrospective("-"))
        self.assertEqual(self.cli("board")["previous"], "Week1")
        self.save("reflection", "Week2", retrospective(board["cursor"]), depends={"W": 2})
        self.assertEqual(self.cli("board")["changes"], [])
        self.assertEqual(self.cli("board", "--since", date.today().isoformat())["cursor"], "-")
        self.cli("save", "W", "--rev", "2", "--finding", "重新核对")
        self.assertTrue(self.cli("board")["previous_review"])
        self.save("reflection", "broken", retrospective("W@999"), code=1)

    def test_deadlines_blockers_and_evidence_for_closure(self):
        self.save("milestone", "M", milestone(-2))
        self.save("milestone", "K", dict(milestone(20), blocker="等待数据"))
        self.save("milestone", "X", milestone(30))
        self.save("milestone", "bad", dict(milestone(0), due="2026-02-29"), code=1)
        self.assertEqual({r["id"]: r["days_left"] for r in self.cli("board")["alerts"]}, {"K":20, "M":-2})
        self.cli("save", "M", "--rev", "1", "--state", "closed", code=1)
        self.save("milestone", "M", milestone(-2), rev=1, state="closed", depends={"W": 1})
        board = self.cli("board")
        self.assertEqual([r["id"] for r in board["milestones"]], ["K", "X"])
        self.assertEqual(self.cli("resume")["active"]["id"], "W")
        self.cli("save", "W", "--rev", "1", "--finding", "更正")
        self.assertEqual(self.cli("board")["recheck"][0]["id"], "M")

    def test_late_review_cannot_rewind_project_or_turn_progress_into_evidence(self):
        older = self.cli("board")
        self.assertEqual(older["changes"][0]["change"], "created")
        self.save("reflection", "First", retrospective(older["cursor"]))
        self.cli("save", "W", "--rev", "1", "--finding", "反例", window="B")
        self.cli("save", "W", "--rev", "2", "--next", "核实反例", window="B")
        newer = self.cli("board", window="B")
        self.assertEqual(newer["changes"][0]["change"], "substantive")
        self.save("reflection", "Second", retrospective(newer["cursor"]))
        self.save("reflection", "Late", retrospective(older["cursor"]))
        self.assertEqual(self.cli("board")["previous"], "Second")
        self.assertEqual(self.cli("board")["changes"], [])
        self.cli("save", "W", "--rev", "3", "--location", "表2")
        self.assertEqual(self.cli("board")["changes"][0]["change"], "progress")

    def test_speaker_notes_exclude_internal_feedback_and_block_stale_evidence(self):
        self.save("learning", "L", attempt("秘密练习", "guided"))
        self.save("meeting", "bad", talk(), depends={"L": 1}, code=1)
        self.save("meeting", "bad", dict(talk(), minutes="1"), code=1)
        self.save("meeting", "T", talk(), finding="私下评语", depends={"W": 1})
        out = self.cli("brief", "T", window="other")
        self.assertIn("00:45", out)
        self.assertIn("没有计时数据", out)
        self.assertNotIn("私下评语", out)
        self.assertNotIn("秘密练习", out)
        self.assertNotIn("秘密练习", json.dumps(self.cli("board"), ensure_ascii=False))
        self.cli("save", "W", "--rev", "1", "--finding", "纠正")
        self.cli("brief", "T", code=1)
        self.assertIn("待复核", self.cli("report", "T"))

    def test_direction_alternatives_authority_and_no_implicit_switch(self):
        self.save("direction", "J", direction("stop"), code=1)
        invalid = direction("pilot")
        invalid["alternatives"] *= 0
        self.save("direction", "J", invalid, code=1)
        self.save("direction", "J", direction("pilot"))
        self.save("direction", "J", direction("stop"), rev=1, depends={"W": 1})
        self.assertIn("导师建议", self.cli("report", "J"))
        self.assertEqual(self.cli("resume")["active"]["state"], "open")
        self.assertEqual(self.cli("board")["directions"][0]["checkpoint"], date.today().isoformat())
        self.assertEqual(self.cli("board")["alerts"][0]["id"], "J")
