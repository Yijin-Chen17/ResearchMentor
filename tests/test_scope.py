"""Scope, source and drift counterexamples run against an isolated installed CLI."""
import json

from test_cards import CardFixture
from test_experiments import ExperimentFixture
from test_research import contract, idea


def intent(**details):
    return dict(origin="researcher", at="组会纪要 §2", **details)


class ScopeTests(CardFixture):
    def task(self, key, data, *, window="A", code=0, rev=0, kind="task"):
        return self.cli("save", key, "--rev", str(rev), "--kind", kind, "--question", "访谈",
                        "--finding", "材料待核", "--next", "核对年份", "--intent", json.dumps(data),
                        window=window, code=code)

    def scope(self, key):
        return self.cli("resume", key, window="C")["note"]["focus_fields"]["intent"]

    def test_sourced_context_roundtrip_and_a_correction_do_not_rewrite_old_bookmark(self):
        old = intent(subject="智能体长期记忆", purpose="解释", goal="解释命中率",
                     audience="组会", non_goals="不比较系统排名", scope={"对象": "长对话"})
        self.task("T", old)
        self.cli("save", "T", "--rev", "1", "--state", "waiting", window="B")
        self.assertEqual(self.scope("T"), old)
        self.assertEqual(self.cli("resume", window="C")["return_choices"], [])
        new = dict(old, goal="解释过期回答", scope={"对象": "更新偏好后的对话"})
        self.task("T", new, rev=2, window="B")
        result = self.cli("resume")
        self.assertEqual(result["active"]["basis"], 1)
        self.assertEqual(result["active"]["focus_fields"]["intent"], new)
        self.assertFalse(result["return_point"]["basis_changed"])
        self.assertEqual(result["return_point"]["focus_fields"]["intent"], old)
        self.assertCountEqual(result["return_point"]["changed_focus"], ["intent.goal", "intent.scope.对象"])
        choices = self.cli("resume", window="C")["return_choices"]
        self.assertEqual(len(choices), 2)
        self.cli("save", "T", "--rev", "3", "--question", "新的问题", code=1)
        self.cli("save", "T", "--rev", "3", "--question", "新的问题", "--intent", "{}")
        self.assertNotIn("intent", self.cli("resume")["active"])
        self.assertEqual(self.cli("history", "T", "1")["historical"]["intent"], old)

    def test_local_exception_only_applies_to_its_branch_and_follows_pinned_ancestry(self):
        scope = {"年份": "2020 年后", "对象": "教师访谈"}
        parent = intent(scope=scope, non_goals="不作因果归因")
        self.task("S", parent)
        child = intent(parent=dict(id="S", rev=1), scope={"年份": "2015 年起"})
        self.task("W", child, code=1)
        self.task("W", dict(child, exceptions={"年份": "?"}), code=1)
        self.task("W", dict(child, exceptions={"对象": "学生同意"}), code=1)
        self.task("W", dict(child, exceptions={"年份": "学生确认仅导论查历史"}))
        self.task("B", intent(parent=dict(id="S", rev=1)), window="B")
        self.task("D", intent(parent=dict(id="W", rev=1), scope={"地区": "本地"}))
        expected = {"年份": "2015 年起", "对象": "教师访谈", "地区": "本地"}
        self.assertEqual(self.scope("D")["scope"], expected)
        self.assertEqual(self.scope("B")["scope"], scope)
        self.assertEqual(self.scope("S")["scope"], scope)
        self.cli("save", "S", "--rev", "1", "--next", "核年份", "--background")
        self.assertNotIn("review_rev", self.scope("D")["lineage"][1])
        self.task("S", intent(scope={"年份": "2022 年后", "对象": "教师与学生"}), window="B", rev=2)
        path = self.root / ".research-mentor/memory.sqlite3"
        before = path.read_bytes()
        restored = self.cli("resume")["active"]
        self.assertEqual(restored["depends"], {})
        self.assertEqual(restored["review"], [])
        record = restored["focus_fields"]["intent"]
        self.assertEqual(record["scope"], expected)
        self.assertEqual(record["lineage"][1], dict(id="S", rev=1, review_rev=3,
                         question="访谈", non_goals="不作因果归因"))
        self.assertEqual(self.scope("B")["scope"], scope)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(self.cli("back")["note"]["focus_fields"]["intent"]["scope"]["年份"], "2015 年起")
        self.assertEqual(self.cli("back")["note"]["focus_fields"]["intent"]["scope"]["年份"], "2022 年后")

    def test_invalid_or_unsourced_intent_never_advances_a_task(self):
        self.task("S", intent(subject="教师"))
        self.task("W", intent(parent=dict(id="S", rev=1)))
        self.task("S", intent(parent=dict(id="W", rev=1)), rev=1, code=1)
        self.cli("save", "N", "--rev", "0", "--question", "旧笔记", "--finding", "待查", "--next", "读")
        for bad in (None, [], {"goal": "没有来源"}, intent(), intent(goal=" "), intent(authorization=True),
                    dict(intent(goal="未知"), origin="inferred"), intent(scope={" 年份": "2010"}),
                    intent(scope={"年份": ["2015"]}), intent(parent={"id": "S", "rev": True}),
                    intent(parent={"id": "N", "rev": 1}), intent(parent={"id": "S", "rev": 999}),
                    intent(parent={"id": "X", "rev": 1})):
            with self.subTest(bad=bad):
                self.task("X", bad, code=1)
        self.task("X", intent(subject="越界"), kind="profile", code=1)
        self.assertEqual(self.cli("resume")["stack"], ["S", "W", "N"])
        self.assertEqual(self.cli("resume", "S")["note"]["rev"], 1)
        self.assertEqual(self.cli("search", "越界")["matches"], [])

    def test_identical_titles_keep_source_and_distinguishing_clues_without_moving_focus(self):
        data = dict(title="同题", source="alpha.md", version="v1", access="full", method="访谈",
                    evidence=[dict(at="Table 1", level="body", claim="待查", observation="例子", limit="待核")])
        self.save("reading", "T", data, intent=dict(origin="material", at="摘要", subject="教师"))
        self.save("reading", "T", dict(data, source="beta.md"), rev=1, window="B")
        old = self.cli("resume")["return_point"]
        self.assertEqual(old["changed_focus"], ["source"])
        self.assertEqual(old["focus_fields"]["intent"]["origin"], "material")
        choices = self.cli("resume", window="C")["return_choices"]
        self.assertCountEqual([c["focus_fields"]["source"] for c in choices], ["alpha.md", "beta.md"])
        self.save("reading", "U", dict(data, source="gamma.md"))
        multi = self.cli("resume", window="C")
        self.assertEqual(multi["stack"], [])
        self.assertCountEqual([o["focus_fields"]["source"] for o in multi["options"]], ["beta.md", "gamma.md"])

    def test_contract_branch_comes_from_bound_revision_not_candidate_pool(self):
        self.save("idea", "I", idea(), kind="evidence")
        self.save("idea", "J", idea("低延迟"), kind="evidence")
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1})
        self.save("contract", "V", dict(contract(), primary="J", authority="advice"), depends={"I": 1, "J": 1})
        for key, parent in [("A", "I"), ("W", "A")]:
            self.cli("save", key, "--rev", "0", "--question", key, "--finding", "待查", "--next", "核",
                     "--depends", json.dumps({parent: 1}))
        self.cli("save", "A", "--rev", "1", "--depends", '{"J":1}', window="B")
        state = self.cli("resume")
        self.assertEqual(state["active"]["review"], ["A: v1 -> v2"])
        for anchor in state["contracts"]:
            self.assertEqual(anchor["task_ideas"], ["I"])
            self.assertFalse(anchor["off_primary"])
        self.cli("save", "W", "--rev", "1", "--depends", '{"K":1}')
        self.assertEqual(self.cli("resume")["contracts"][0]["task_ideas"], [])
        self.cli("save", "W", "--rev", "2", "--depends", '{"A":2}')
        anchor = self.cli("resume")["contracts"][0]
        self.assertEqual(anchor["task_ideas"], ["J"])
        self.assertEqual(anchor["target_status"], "unknown")
        self.assertFalse(anchor["off_primary"])

    def test_same_task_and_question_switching_research_branches_preserves_both_positions(self):
        self.save("idea", "I", idea(), kind="evidence")
        self.save("idea", "J", idea("低延迟"), kind="evidence")
        self.cli("save", "W", "--rev", "0", "--question", "核摘要数字", "--finding", "待查",
                 "--next", "逐行核对", "--depends", '{"I":1}')
        self.cli("save", "W", "--rev", "1", "--depends", '{"J":1}', window="B")
        state = self.cli("resume")
        self.assertEqual(state["return_point"]["changed_focus"], ["idea_links"])
        self.assertEqual(state["return_point"]["focus_fields"]["idea_links"], ["I"])
        self.assertEqual(state["active"]["focus_fields"]["idea_links"], ["J"])
        self.assertEqual(len(self.cli("resume", window="C")["return_choices"]), 2)


class ExperimentScopeTests(ExperimentFixture):
    def test_plan_controls_or_guardrails_alone_distinguish_two_old_goals(self):
        self.save("plan", "P", self.plan())
        for rev, key in enumerate(("criterion", "controls"), start=1):
            prior = self.cli("resume", "P")["note"]["card"]["data"]
            self.save("plan", "P", dict(prior, **{key: "修订条件"}), rev=rev, window=str(rev))
            self.assertIn(key, self.cli("resume")["return_point"]["changed_focus"])
        self.assertEqual(len(self.cli("resume", window="C")["return_choices"]), 3)

    def test_analysis_follows_each_bound_run_and_plan_after_revisions(self):
        self.save("plan", "P", self.plan(), kind="evidence")
        self.save("plan", "Q", dict(self.plan(), hypothesis="另一目标", rival="多用预算",
                  controls="同算力"), kind="evidence")
        self.save("run", "B", self.attempt("baseline", "running"), depends={"P": 1}, kind="evidence")
        self.save("run", "R", dict(self.attempt("rerank", "running"), plan="Q"), depends={"Q": 1}, kind="evidence")
        self.save("analysis", "A", dict(self.analysis(), quality="incomplete", conclusion="undetermined"),
                  depends={"B": 1, "R": 1}, kind="evidence")
        self.save("run", "R", dict(self.attempt("rerank", "running"), plan="?"), rev=1, depends={})
        self.save("plan", "P", dict(self.plan(), hypothesis="已经修改", rival="新解释", controls="新条件"), rev=1)
        state = self.cli("resume", "A")["note"]
        self.assertTrue(state["review"])
        runs = state["focus_fields"]["run_purposes"]
        self.assertEqual([r["bound_plan"]["hypothesis"] for r in runs], ["重排提高首位命中", "另一目标"])
        self.assertEqual([r["bound_plan"]["rival"] for r in runs], ["增加候选数", "多用预算"])
        self.assertEqual([r["bound_plan"]["controls"] for r in runs], ["同候选、真值和查询", "同算力"])
        self.assertEqual([r["arm"] for r in runs], ["baseline", "rerank"])
        self.assertNotIn("observed", str(runs))
        self.assertNotIn("command", str(runs))
        self.save("analysis", "A", dict(self.analysis(), quality="incomplete", conclusion="undetermined",
                  runs=[self.analysis()["runs"][1]]), rev=1, depends={"R": 2})
        self.assertNotIn("bound_plan", self.cli("resume", "A")["note"]["focus_fields"]["run_purposes"][0])
