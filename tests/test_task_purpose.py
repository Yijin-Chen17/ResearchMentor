"""Exercise sourced research purposes separately from references, using real CLI windows."""
import json

from test_experiments import ExperimentFixture
from test_research import contract, idea


def purpose(*ideas, rev=1):
    return dict(origin="material", at="本项目方案 v1 §3", goal="同候选时重排有增益吗",
                purpose="排除多取候选的解释", targets={"K": dict(rev=rev, ideas=list(ideas))})


class TaskPurposeTests(ExperimentFixture):
    def setUp(self):
        super().setUp()
        self.save("idea", "I", idea(), kind="evidence")
        self.save("idea", "J", dict(idea("更多候选也有增益"), hypothesis="多取候选有用"), kind="evidence")
        self.links = {"I": 1, "J": 1}
        self.save("contract", "K", contract(), depends=self.links)

    def draft(self, intent=None, depends=None, *, window="A"):
        args = ["--intent", json.dumps(intent)] if intent is not None else []
        self.cli("save", "W", "--rev", "0", "--question", "讨论增益", "--finding", "待核",
                 "--next", "核对照", "--depends", json.dumps(depends or {}), *args, window=window)

    def check_status(self, status, refs, targets, *, window="A", key="K"):
        state = self.cli("resume", window=window)
        item = next(c for c in state["contracts"] if c["id"] == key)
        self.assertEqual(item["task_ideas"], refs)
        self.assertEqual(item["target_ideas"], targets)
        self.assertEqual(item["target_status"], status)
        self.assertEqual(item["off_primary"], status == "other")
        return state

    def test_rival_is_the_only_source_then_the_actual_subject_without_changing_evidence(self):
        self.draft(depends={"J": 1})
        before = self.check_status("unknown", ["J"], [])["active"]
        self.cli("save", "X", "--rev", "0", "--kind", "evidence", "--question", "原稿",
                 "--finding", "原表", "--next", "核图", "--depends", '{"W":1}')
        self.cli("save", "W", "--rev", "1", "--intent", json.dumps(purpose("I")))
        first = self.check_status("primary", ["J"], ["I"])["active"]
        self.assertEqual(first["basis"], before["basis"])
        self.assertEqual(first["depends"], {"J": 1})
        self.assertEqual(self.cli("resume", "X")["note"]["review"], [])
        new = dict(purpose("J"), origin="researcher", at="讨论 §4", goal="增加候选有用吗", purpose="核候选收益")
        self.cli("save", "W", "--rev", "2", "--intent", json.dumps(new), window="B")
        self.check_status("other", ["J"], ["J"], window="B")
        old = self.check_status("review", ["J"], ["J"])["return_point"]
        self.assertEqual(old["focus_fields"]["intent"], purpose("I"))
        self.assertIn("intent.targets", old["changed_focus"])
        fresh = self.check_status("review", ["J"], ["J"], window="new")
        self.assertEqual(len(fresh["return_choices"]), 2)
        self.assertEqual(fresh["stack"], [])
        self.assertEqual(self.cli("history", "K", "1")["historical"]["card"]["data"]["primary"], "I")

    def test_citing_both_does_not_hide_work_on_an_alternative_and_mixed_is_not_off_primary(self):
        both = dict(purpose("I", "J"), purpose="比较两种方案", goal="哪个干预有增益")
        self.draft(both, self.links)
        self.check_status("mixed", ["I", "J"], ["I", "J"])
        other = dict(purpose("J"), purpose="核候选收益", goal="增加候选有用吗")
        self.cli("save", "W", "--rev", "1", "--intent", json.dumps(other))
        self.check_status("other", ["I", "J"], ["J"])
        self.cli("save", "W", "--rev", "2", "--intent", "{}")
        self.check_status("unknown", ["I", "J"], [])

    def test_separate_contracts_and_new_window_do_not_share_assignments(self):
        for key, authority in (("V", "advice"), ("D", "delegated"), ("U", "researcher")):
            self.save("contract", key, dict(contract(), primary="J", authority=authority), depends=self.links)
        intent = purpose("I")
        for key in ("V", "D"):
            intent["targets"][key] = dict(rev=1, ideas=["I"])
        self.draft(intent)
        self.check_status("primary", [], ["I"])
        self.check_status("advice", [], ["I"], key="V")
        self.check_status("other", [], ["I"], key="D")
        self.check_status("unknown", [], [], key="U")
        self.cli("save", "S", "--rev", "0", "--question", "只读表注", "--next", "核定义",
                 "--finding", "待核", window="B")
        db = self.root / ".research-mentor/memory.sqlite3"
        old = db.read_bytes()
        fresh = self.check_status("unknown", [], [], window="C")
        self.assertEqual(fresh["active_source"], "multiple_tasks")
        item = next(o for o in fresh["options"] if o["id"] == "W")
        self.assertEqual(item["focus_fields"]["intent"], intent)
        self.assertEqual(self.cli("resume", "W", window="B")["note"]["intent"], intent)
        self.assertEqual(self.cli("resume", window="B")["stack"], ["S"])
        self.assertEqual(old, db.read_bytes())

    def test_parent_goal_is_context_only_and_survives_a_switch_and_correction(self):
        self.draft(purpose("I"))
        child = dict(origin="researcher", at="本轮要求", purpose="只核对术语", parent=dict(id="W", rev=1))
        self.cli("save", "T", "--rev", "0", "--question", "什么是首位命中", "--finding", "待核",
                 "--next", "核定义", "--intent", json.dumps(child), "--depends", '{"J":1}')
        self.cli("save", "W", "--rev", "1", "--intent", json.dumps(dict(purpose("I"), goal="修订")),
                 window="B")
        task = self.check_status("unknown", ["J"], [])["active"]
        local = task["focus_fields"]["intent"]
        self.assertEqual(local["purpose"], "只核对术语")
        self.assertNotIn("goal", local)
        self.assertNotIn("targets", local)
        self.assertEqual(local["lineage"], [dict(id="W", rev=1, question="讨论增益", review_rev=2,
                         **{k: purpose("I")[k] for k in ("origin", "at", "goal", "purpose")})])
        restored = self.cli("back")
        self.assertEqual(restored["return_point"]["focus_fields"]["intent"], purpose("I"))
        self.assertEqual(restored["note"]["intent"]["goal"], "修订")

    def test_recheck_changed_contract_and_stale_evidence_without_rewriting_old_intent(self):
        other = dict(purpose("J"), purpose="核候选收益", goal="增加候选有用吗")
        self.draft(other)
        self.cli("save", "K", "--rev", "1", "--next", "另一天核")
        self.check_status("other", [], ["J"])
        pivot = dict(contract(), primary="J", change="改核候选数量")
        self.save("contract", "K", pivot, rev=2, depends=self.links, window="B")
        state = self.check_status("review", [], ["J"])
        self.assertEqual(state["active"]["intent"], other)
        self.assertEqual(state["active"]["review"], [])
        self.assertEqual(state["contracts"][0]["primary"], "J")
        self.cli("save", "W", "--rev", "1", "--intent", json.dumps(purpose("I", rev=3)))
        self.check_status("other", [], ["I"])
        self.save("idea", "I", idea("修订预测"), rev=1)
        state = self.check_status("review", [], ["I"])
        self.assertTrue(state["contracts"][0]["review"])

    def test_only_the_pinned_contract_can_authorize_membership_and_errors_leave_no_note(self):
        self.save("idea", "Z", idea(), kind="evidence")
        candidates = contract()["candidates"] + [dict(contract()["candidates"][0], idea="Z")]
        self.save("contract", "K", dict(contract(), candidates=candidates), rev=1, depends=dict(self.links, Z=1))
        bad = [None, {}, [], {"I": {"rev": 1, "ideas": ["I"]}}, {"missing": {"rev": 1, "ideas": ["I"]}},
               {"K": "I"}, {"K": {"rev": 1}}, {"K": {"rev": 1, "ideas": "I"}},
               {"K": {"rev": 1, "ideas": [{}]}}, {"K": {"rev": 1, "ideas": ["I"], "select": True}}]
        bad += [item["targets"] for item in (purpose("Z"), purpose(), purpose("I", "I"),
                                            purpose("I", rev=True), purpose("I", rev=99))]
        for item in [dict(purpose("I"), targets=value) for value in bad] + [
            dict(purpose("I"), purpose="?"), dict(purpose("I"), origin="guess"),
            dict(origin="material", at="稿件", goal="测试", targets=purpose("I")["targets"]),
        ]:
            with self.subTest(intent=item):
                self.cli("save", "W", "--rev", "0", "--question", "讨论", "--finding", "待核",
                         "--next", "核", "--intent", json.dumps(item), code=1)
        self.assertEqual(self.cli("resume")["stack"], [])
        self.draft(purpose("Z", rev=2))
        self.check_status("other", [], ["Z"])

    def test_card_reuse_distinguishes_progress_from_a_change_of_experiment_arm(self):
        self.save("plan", "P", self.plan(), kind="evidence")
        run = self.attempt("baseline", "running")
        self.save("run", "R", run, depends={"P": 1}, intent=purpose("I"))
        self.save("run", "R", dict(run, checks="等待文件"), rev=1)
        self.check_status("primary", [], ["I"])
        changed = dict(run, arm="rerank")
        self.save("run", "R", changed, rev=2, code=1)
        self.assertEqual(self.cli("resume")["active"]["rev"], 2)
        self.save("run", "R", changed, rev=2, intent=purpose("I"))
        self.assertEqual(self.cli("resume")["active"]["focus_fields"]["bound_plan"]["purpose"], "估计排序增量")
