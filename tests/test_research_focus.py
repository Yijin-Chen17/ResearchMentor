"""Research focus in isolated projects. These test saved evidence, not language inference."""
import json

from test_cards import CardFixture
from test_experiments import ExperimentFixture
from test_research import contract, idea
from test_routes import design, protocol, theorem


class FocusTests(CardFixture):
    def task(self, key="T", question="斜移是否改善", *extra, window="A"):
        self.cli("save", key, "--rev", "0", "--question", question, "--location", "table.csv",
                 "--next", "逐项核对", "--finding", "待查", *extra, window=window)

    def test_same_location_distinct_questions_and_read_only_restore_choices(self):
        self.task()
        self.cli("save", "T", "--rev", "1", "--question", "原图是否退步", window="B")
        database = self.root / ".research-mentor/memory.sqlite3"
        before = database.read_bytes()
        a = self.cli("resume")
        self.assertEqual(a["active_source"], "window")
        self.assertEqual(a["active"]["question"], "原图是否退步")
        self.assertEqual(a["return_point"]["question"], "斜移是否改善")
        self.assertTrue(a["return_point"]["basis_changed"])
        self.assertIsNone(self.cli("resume", window="B")["return_point"])
        c = self.cli("resume", window="C")
        self.assertEqual(c["active_source"], "only_task")
        self.assertEqual(c["stack"], [])
        choices = {p["question"]: p for p in c["return_choices"]}
        self.assertEqual(set(choices), {"斜移是否改善", "原图是否退步"})
        routes = self.cli("trails", "T", window="C")["routes"]
        self.assertEqual({r["points"][0]["question"] for r in routes}, set(choices))
        self.assertEqual(database.read_bytes(), before)
        restored = self.cli("restore", choices["斜移是否改善"]["token"], window="C")
        self.assertEqual(restored["return_point"], a["return_point"])
        self.assertEqual(restored["note"]["rev"], 2)
        self.assertEqual(self.cli("resume", window="B")["stack"], ["T"])

    def test_empty_broad_direction_parallel_and_temporary_lookup(self):
        self.assertEqual(self.cli("resume")["active_source"], "none")
        self.task("D", "了解智能体长期记忆")
        only = self.cli("resume", window="C")
        self.assertEqual(only["active_source"], "only_task")
        self.assertEqual(only["active"]["question"], "了解智能体长期记忆")
        self.assertEqual(only["active"]["focus_fields"], {})
        self.assertEqual(only["contracts"], [])
        self.task("S", "访谈里的教师如何使用 AI", window="B")
        fresh = self.cli("resume", window="C")
        self.assertEqual(fresh["active_source"], "multiple_tasks")
        self.assertIsNone(fresh["active"])
        self.assertEqual(self.cli("resume", "S")["note"]["id"], "S")
        self.assertEqual(self.cli("resume")["stack"], ["D"])
        self.cli("save", "D", "--rev", "1", "--state", "parked")
        self.cli("save", "S", "--rev", "1", "--state", "closed", window="B")
        self.assertEqual(self.cli("resume")["active_source"], "none")
        self.cli("off")
        self.assertNotIn("active_source", self.cli("resume"))

    def test_no_fake_split_for_progress_but_background_correction_is_visible(self):
        self.task()
        self.cli("save", "T", "--rev", "1", "--state", "waiting", window="B")
        self.assertEqual(self.cli("resume", window="C")["return_choices"], [])
        self.cli("save", "T", "--rev", "2", "--question", "核原图", "--background")
        state = self.cli("resume", window="C")
        self.assertEqual(state["active"]["question"], "核原图")
        self.assertEqual([p["question"] for p in state["return_choices"]], ["斜移是否改善"])

    def test_shared_material_does_not_turn_advice_into_a_main_question(self):
        self.save("idea", "I", idea(), kind="evidence")
        self.save("idea", "J", idea("延迟降低"), kind="evidence")
        self.save("contract", "K", dict(contract(), authority="advice"), depends={"I": 1, "J": 1})
        self.task("W", "只改图注", "--related", json.dumps(["I"]))
        resume = self.cli("resume")
        self.assertEqual(resume["contracts"][0]["authority"], "advice")
        self.assertEqual(resume["contracts"][0]["task_ideas"], [])
        self.assertEqual(resume["active"]["question"], "只改图注")
        self.assertEqual(resume["active"]["focus_fields"], {})

    def test_survey_scope_survives_a_switch_and_sibling_change(self):
        survey = dict(scope="教师访谈，2020 年后", gaps="缺灰色文献", papers=[],
                      queries=[dict(date="2026-01-02", source="本地", query="访谈", outcome="待查")])
        self.save("survey", "S", survey)
        self.task("W", "只核图注")
        self.save("survey", "S", dict(survey, scope="教师访谈，2010 年后"), rev=1, window="B")
        back = self.cli("back")
        self.assertEqual(back["return_point"]["focus_fields"], {"scope": survey["scope"]})
        self.assertEqual(self.cli("resume")["active"]["focus_fields"]["scope"], "教师访谈，2010 年后")
        self.assertEqual(self.cli("resume", window="B")["stack"], ["S"])

    def test_specialist_routes_keep_their_own_objects_even_when_linked(self):
        self.save("theory", "T", theorem())
        self.save("benchmark", "B", dict(design(), manifest="?"), depends={"T": 1})
        self.save("systematic", "S", protocol(), related=["B"])
        for key, data, fields in [
            ("S", protocol(), ("scope",)),
            ("B", design(), ("construct", "unit")),
            ("T", theorem(), ("object", "target", "goal")),
        ]:
            if key != "S":
                self.cli("back")
            current = self.cli("resume")["active"]
            self.assertEqual(current["id"], key)
            self.assertEqual(current["focus_fields"], {k: data[k] for k in fields})

    def test_different_projects_can_use_the_same_ids_and_window(self):
        other = CardFixture()
        other.setUp()
        self.addCleanup(other.doCleanups)
        self.task()
        other.cli("save", "T", "--rev", "0", "--question", "另一课题的独有目标",
                  "--finding", "待查", "--next", "逐项核对")
        self.assertNotIn("另一课题", str(self.cli("resume")))
        self.assertNotIn("斜移", str(other.cli("trails")))


class ExperimentFocusTests(ExperimentFixture):
    def test_run_bookmark_uses_its_own_plan_and_arm_after_a_correction(self):
        self.save("plan", "P", self.plan(), kind="evidence")
        self.save("run", "R", self.attempt("baseline", "running"), depends={"P": 1})
        self.save("run", "R", self.attempt("rerank", "running"), depends={"P": 1}, rev=1, window="B")
        state = self.cli("resume")
        self.assertEqual(state["return_point"]["focus_fields"]["bound_plan"]["purpose"], "参照")
        self.assertEqual(state["active"]["focus_fields"]["bound_plan"]["purpose"], "估计排序增量")
        choices = self.cli("resume", window="new")["return_choices"]
        self.assertCountEqual([p["focus_fields"]["arm"] for p in choices], ["baseline", "rerank"])

    def test_bound_arm_not_the_revised_or_merely_related_plan(self):
        self.save("plan", "P", self.plan(), question="排序能提高命中吗")
        self.save("run", "R", self.attempt("rerank", "running"),
                  question="检查重排日志", depends={"P": 1})
        self.save("plan", "P", dict(self.plan(), hypothesis="增加候选提高命中"),
                  rev=1, question="加候选能提高命中吗", window="B")
        run = self.cli("resume")["active"]
        self.assertEqual(run["review"], ["P: v1 -> v2"])
        fields = run["focus_fields"]
        self.assertEqual(fields["arm"], "rerank")
        self.assertEqual(fields["bound_plan"], dict(id="P", rev=1, question="排序能提高命中吗",
                         hypothesis="重排提高首位命中", rival="增加候选数", controls="同候选、真值和查询",
                         change="重排", purpose="估计排序增量"))
        self.assertNotIn("command", fields)
        self.assertNotIn("execution", fields)
        unbound = dict(self.attempt("rerank", "running"), plan="?")
        self.save("run", "U", unbound, related=["P"])
        self.assertEqual(self.cli("resume")["active"]["focus_fields"], {"plan": "?", "arm": "rerank"})

    def test_same_card_title_different_hypotheses_are_distinct(self):
        self.save("plan", "P", self.plan())
        self.save("plan", "P", dict(self.plan(), hypothesis="更快且命中不降"), rev=1, window="B")
        choices = self.cli("resume", window="C")["return_choices"]
        self.assertCountEqual([p["focus_fields"]["hypothesis"] for p in choices],
                              ["重排提高首位命中", "更快且命中不降"])
        self.assertTrue(all(p["module"] == "plan" for p in choices))
