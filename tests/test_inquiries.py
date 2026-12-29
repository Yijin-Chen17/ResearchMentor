"""Research questions and their evidence requirements across real CLI sessions."""
import json

from test_cards import CardFixture
from test_guidance import attempt
from test_routes import design, protocol, theorem
from test_scope import intent


def questions():
    return {
        "算法": dict(question="分类器能否改进", route="method", role="parallel",
                   contribution="改善跨年分类", required="同一批带参考标签的节选上比较",
                   rival="测试年份变了", sources={"F": dict(rev=1, at="两模型 F1")}),
        "现象": dict(question="表达比例是否变了", route="empirical", role="parallel",
                   boundary="仅限该校公开节选", sources={"X": dict(rev=1, at="逐年分母")}),
    }


class InquiryTests(CardFixture):
    def task(self, key, data, *, rev=0, window="A", code=0):
        return self.cli("save", key, "--rev", str(rev), "--question", "访谈两年有变化吗",
                        "--finding", "有两组节选", "--next", "核表1", "--intent", json.dumps(data),
                        window=window, code=code)

    def material(self, key, *extra):
        self.cli("save", key, "--rev", "0", "--kind", "evidence", "--question", "原表",
                 "--finding", "需回查原文", "--next", "核单位", *extra)

    def test_legacy_and_undecided_tasks_do_not_force_a_research_design(self):
        base = dict(origin="researcher", at="组会 §2", subject="教师访谈",
                    scope={"来源": "一所学校"}, non_goals="不推断总体")
        self.task("T", base)
        old = self.cli("resume", "T", window="B")
        self.assertNotIn("inquiry", old)
        self.assertEqual(old["note"]["focus_fields"]["intent"], base)
        rows = {"算法": dict(route="method", question="分类器能否改进"),
                "现象": dict(route="empirical", question="表达比例是否变了")}
        self.task("T", dict(base, inquiries=rows), rev=1, window="B")
        result = self.cli("resume", "T")["inquiry"]["inquiries"]
        self.assertEqual({key: v["stated"] for key, v in result.items()}, rows)
        self.assertTrue(all(v["material_state"] == "no_pointers" for v in result.values()))
        self.assertNotEqual(result["算法"]["guidance"], result["现象"]["guidance"])
        self.task("U", intent(inquiries={"开放": dict(question="如何描述压力")}))
        self.assertNotIn("guidance", self.cli("resume", "U")["inquiry"]["inquiries"]["开放"])
        self.assertFalse(self.cli("resume")["contracts"])
        self.cli("off")
        self.assertNotIn("inquiry", self.cli("resume", "T"))
        self.cli("history", "T", "2", code=1)

    def test_window_revision_diff_and_return_preserve_both_questions(self):
        self.material("F")
        self.material("X")
        self.task("T", intent(inquiries=questions()))
        self.task("W", intent(goal="核摘要"))
        later = questions()
        later["现象"].update(route="interpretive", question="措辞有何不同")
        self.task("T", intent(inquiries=later), rev=1, window="B")
        self.task("T", intent(inquiries=questions()), rev=1, window="A", code=3)
        fresh = self.cli("resume", window="C")
        self.assertIsNone(fresh["active"])
        choices = next(o for o in fresh["options"] if o["id"] == "T")
        self.assertNotIn("sources", choices["focus_fields"]["intent"]["inquiries"]["现象"])
        path = self.root / ".research-mentor/memory.sqlite3"
        before = path.read_bytes()
        history = self.cli("history", "T", "1", window="C")
        self.assertNotIn("inquiry", history["historical"])
        old = history["inquiry"]
        live = self.cli("resume", "T", window="C")["inquiry"]
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual((old["rev"], old["current_rev"]), (1, 2))
        self.assertEqual(old["inquiries"]["算法"], live["inquiries"]["算法"])
        self.assertNotEqual(old["inquiries"]["现象"]["guidance"], live["inquiries"]["现象"]["guidance"])
        self.assertEqual(self.cli("resume")["stack"], ["T", "W"])
        back = self.cli("back")
        self.assertEqual(back["return_point"]["changed_focus"], ["intent.inquiries.现象"])
        self.assertFalse(back["return_point"]["basis_changed"])
        self.assertEqual(back["note"]["intent"]["inquiries"], later)
        self.assertEqual(self.cli("resume", window="C")["stack"], [])

    def test_source_drift_is_local_and_never_certifies_a_contribution(self):
        table = self.root / "scores.csv"
        table.write_text("old")
        self.material("F", "--files", json.dumps(self.cli("fingerprint", table.name)["files"]))
        self.material("X")
        self.task("T", intent(inquiries=questions()))
        self.cli("save", "X", "--rev", "1", "--next", "查看附注")
        table.write_text("new")
        rows = self.cli("resume", "T")["inquiry"]["inquiries"]
        self.assertEqual(rows["算法"]["material_state"], "recheck")
        self.assertIn("scores.csv: changed", rows["算法"]["sources"]["F"]["review"])
        self.assertEqual(rows["现象"]["material_state"], "inspect_originals")
        self.assertEqual(rows["现象"]["sources"]["X"]["current_rev"], 2)
        table.write_text("old")
        self.cli("save", "X", "--rev", "2", "--finding", "按人聚合")
        rows = self.cli("resume", "T")["inquiry"]["inquiries"]
        self.assertEqual(rows["算法"]["material_state"], "inspect_originals")
        self.assertEqual(rows["现象"]["material_state"], "recheck")
        self.assertEqual(rows["现象"]["sources"]["X"]["rev"], 1)
        self.assertFalse(self.cli("trace", "T")["upstream"])
        self.assertFalse(self.cli("resume", "T")["note"]["review"])

    def test_boundaries_follow_pinned_scope_but_never_inherit_a_route(self):
        self.task("P", intent(scope={"年份": "2020 以后"}, non_goals="不推断因果",
                              inquiries={"主": dict(question="课堂描述", route="empirical")}))
        child = intent(parent=dict(id="P", rev=1), scope={"年份": "2015 以后"},
                       inquiries={"背景": dict(question="比较概念", route="interpretive")})
        self.task("C", child, code=1)
        self.task("C", dict(child, exceptions={"年份": "本人仅同意背景补早期资料"}))
        self.task("P", intent(scope={"年份": "2022 以后"}), rev=1, window="B")
        view = self.cli("resume", "C")["inquiry"]
        self.assertEqual(view["changed_parents"], ["P"])
        self.assertEqual(view["context"]["scope"], {"年份": "2015 以后"})
        self.assertEqual(view["context"]["lineage"][0]["non_goals"], "不推断因果")
        self.assertEqual(list(view["inquiries"]), ["背景"])
        self.assertEqual(view["inquiries"]["背景"]["material_state"], "recheck")

    def test_tools_and_research_questions_have_distinct_roles(self):
        self.save("theory", "L", theorem())
        self.save("benchmark", "B", dict(design(), manifest="?"))
        self.save("systematic", "S", protocol())
        for key in ("L", "B", "S"):
            self.assertNotIn("inquiry", self.cli("resume", key))
        rows = {route: dict(question="核 " + route, route=route) for route in
                ("method", "replication", "theory", "mechanism", "empirical", "causal",
                 "interpretive", "resource", "benchmark", "systematic")}
        rows["theory"].update(sources={"L": dict(rev=1, at="引理 L")})
        rows["benchmark"].update(sources={"L": dict(rev=1, at="等权前提"), "B": dict(rev=1, at="计分")})
        self.task("T", intent(inquiries=rows))
        result = self.cli("resume", "T")["inquiry"]["inquiries"]
        self.assertEqual(set(result["benchmark"]["sources"]), {"L", "B"})
        self.assertEqual(set(result["theory"]["sources"]), {"L"})
        self.assertEqual(len({item["guidance"]["check"] for item in result.values()}), len(rows))
        self.assertTrue(self.cli("route", "L")["blockers"])
        self.cli("route", "T", code=1)

    def test_material_backed_scope_can_drift_while_the_parent_revision_stays_fixed(self):
        path = self.root / "protocol.md"
        path.write_text("2022")
        files = self.cli("fingerprint", path.name)["files"]
        parent = dict(origin="material", at=path.name, scope={"年份": "2022"})
        self.cli("save", "P", "--rev", "0", "--question", "访谈", "--finding", "待查", "--next", "核范围",
                 "--intent", json.dumps(parent), "--files", json.dumps(files))
        self.task("C", intent(parent=dict(id="P", rev=1), inquiries={"时间": dict(question="适用哪一年")}))
        self.assertEqual(self.cli("resume", "C")["inquiry"]["changed_parents"], [])
        path.write_text("2023")
        view = self.cli("resume", "C", window="B")["inquiry"]
        self.assertEqual(view["changed_parents"], ["P"])
        self.assertEqual(view["context"]["scope"], {"年份": "2022"})
        self.assertEqual(view["context"]["lineage"][0]["review"], ["protocol.md: changed"])
        self.assertEqual(view["inquiries"]["时间"]["material_state"], "recheck")

    def test_recheck_on_changed_card_and_keep_old_explanation(self):
        data = intent(inquiries={"命题": dict(route="theory", question="分组时是否相等")})
        self.save("theory", "L", theorem(), intent=data)
        other_premise = dict(theorem(), assumptions=[dict(premise="H", condition="允许空组")])
        self.save("theory", "L", other_premise, rev=1, reason="只改前提", code=1)
        changed = dict(theorem(), target="正整数分组时成立吗")
        self.save("theory", "L", changed, rev=1, reason="条件调整", code=1)
        self.save("theory", "L", changed, rev=1, reason="条件调整", intent={})
        old = self.cli("history", "L", "1")["inquiry"]
        self.assertEqual(old["inquiries"]["命题"]["material_state"], "recheck")
        self.assertNotIn("inquiry", self.cli("resume", "L"))

    def test_reject_unsourced_private_and_invalid_rows_without_moving_focus(self):
        self.save("learning", "LEARN", attempt("私人材料", "guided"))
        self.material("S")
        row = dict(question="分析")
        bad = [[], {}, {"": row}, {"q": []}, {"q": dict(route="method")},
               {"q": dict(row, role="approved")}, {"q": dict(row, route="mixed")},
               {"q": dict(row, contribution="?")}, {"q": dict(row, accepted="yes")}]
        for key, rev, at in (("S", True, "表"), ("S", 999, "表"), ("S", 1, "-"),
                             ("S", 2**64, "表"), ("LEARN", 1, "答案"), ("T", 1, "自引")):
            bad.append({"q": dict(row, sources={key: dict(rev=rev, at=at)})})
        for rows in bad:
            with self.subTest(rows=rows):
                self.task("T", intent(inquiries=rows), code=1)
        self.task("T", dict(origin="guess", at="猜测", inquiries={"q": row}), code=1)
        self.assertNotIn("inquiry", self.cli("resume", "LEARN"))
        self.cli("resume", "T", code=1)
        self.assertEqual(self.cli("resume")["stack"], [])
