"""Exercise original criteria through the installed-style CLI, using synthetic projects."""
import json

from test_experiments import ExperimentFixture
from test_guidance import attempt
from test_research import contract, idea


def original(**updates):
    event = dict(kind="original", origin="material", at="方案 v1 §2", applies_to="A",
                 decided_at="2026-04-01", seen_at="2026-04-05", timing="before",
                 basis="方案签定后才解盲 A，日志 §1",
                 facts=dict(problem="减少更新后仍引用旧偏好", hypothesis="旧条目排名过高",
                            prediction="重排后旧条目进入前三的比例下降", rival="生成时忽略新条目",
                            comparator="同一候选池的原排序", primary_metric="错误率", secondary_metric="延迟"))
    return dict(event, **updates)


def inquiry(*events, **extra):
    rows = {"更新": dict(question="怎样减少旧信息干扰", route="mechanism", criteria=list(events))}
    rows.update(extra)
    return dict(origin="material", at="项目笔记 §1", inquiries=rows)


class OriginalCriteriaTests(ExperimentFixture):
    def task(self, data, rev=0, window="A", code=0):
        return self.cli("save", "T", "--rev", str(rev), "--question", "偏好更新",
                        "--finding", "核对已有方案", "--next", "复查定义",
                        "--intent", json.dumps(data), window=window, code=code)

    def rows(self, window="C"):
        return self.cli("resume", "T", window=window)["inquiry"]["inquiries"]

    def test_idea_prediction_proposal_and_new_target_never_replace_original(self):
        finding = original(kind="finding", timing="during", decided_at="2026-04-05", at="A 表 1",
                           basis="首次查看 A 结果", facts=dict(observation="错误率持平，延迟降四成"))
        proposal = original(kind="proposal", origin="mentor", timing="after", decided_at="2026-04-06",
                            basis="已看过 A 后讨论", facts=dict(success="降三成", primary_metric="延迟"))
        b = original(applies_to="B", at="本人确认 B §1", decided_at="2026-04-06", seen_at="2026-04-20",
                     basis="已见 A，独立集 B 尚未打开", facts=dict(success="降三成", stop="预算用尽"))
        self.task(inquiry(original(), finding, proposal, b))
        row = self.rows()["更新"]
        targets = row["criteria"]
        a = targets["A"]
        self.assertEqual(a["original_before"], original()["facts"])
        self.assertEqual(a["unestablished"], ["success", "stop"])
        self.assertFalse(a["amendments"])
        self.assertEqual([r["kind"] for r in a["records"]], ["original", "finding", "proposal"])
        self.assertEqual(targets["B"]["original_before"], b["facts"])
        self.assertNotIn("success", row["stated"])
        self.assertIn("check", row["guidance"])
        self.assertEqual(self.cli("resume")["contracts"], [])

    def test_amendment_is_scoped_across_switch_recovery_and_stale_writer(self):
        early = original(facts=dict(success="降两点", stop="达到预算"))
        other = dict(question="吞吐量", criteria=[original(facts=dict(success="多三成"))])
        self.task(inquiry(early, 效率=other))
        self.cli("save", "W", "--rev", "0", "--question", "改摘要", "--finding", "草稿", "--next", "看图")
        change = original(kind="amendment", timing="after", decided_at="2026-04-06", at="本人确认 §4",
                          basis="已读 A 表", reason="换成部署目标", affects="复核摘要，原结果只探索",
                          facts=dict(success="降三点", primary_metric="延迟"))
        revised = inquiry(early, change, 效率=other)
        self.task(revised, 1, "B")
        self.task(inquiry(early), 1, "A", code=3)
        db = self.root / ".research-mentor/memory.sqlite3"
        before = db.read_bytes()
        prior = self.cli("history", "T", "1", window="C")["inquiry"]["inquiries"]
        live = self.rows()
        self.assertEqual(before, db.read_bytes())
        self.assertEqual(prior["效率"], live["效率"])
        self.assertFalse(prior["更新"]["criteria"]["A"]["amendments"])
        a = live["更新"]["criteria"]["A"]
        self.assertEqual(a["amendments"], [dict(index=2, fields=["primary_metric", "success"])])
        self.assertEqual(a["original_before"]["success"], "降两点")
        self.assertEqual(a["records"][1]["facts"]["success"], "降三点")
        landing = self.cli("resume", window="C")
        self.assertFalse(landing["stack"])
        choice = next(o for o in landing["options"] if o["id"] == "T")
        self.assertNotIn("criteria", choice["focus_fields"]["intent"]["inquiries"]["更新"])
        point = self.cli("back")["return_point"]
        self.assertEqual(point["changed_focus"], ["intent.inquiries.更新"])
        self.assertEqual(point["criteria_changes"], {"更新": {"added": [
            dict(kind="amendment", applies_to="A", fields=["primary_metric", "success"])]}})
        self.assertFalse(point["basis_changed"])
        self.task(inquiry(change, 效率=other), 2, code=1)
        self.task(dict(origin="researcher", at="会后", subject="省略历史"), 2, code=1)
        self.cli("save", "T", "--rev", "2", "--next", "只改待办")
        self.assertEqual(self.rows(), live)
        self.cli("save", "T", "--rev", "3", "--intent", "{}")
        self.assertTrue(self.cli("resume", window="B")["return_point"]["criteria_changes"]["更新"]["recheck_history"])
        self.assertNotIn("inquiry", self.cli("resume", "T"))
        self.assertEqual(self.cli("history", "T", "2")["inquiry"]["inquiries"], live)

    def test_missing_timing_and_conflicting_accounts_are_local_to_fields(self):
        old = original(facts=dict(success="提升五点", prediction="命中更多"))
        memory = dict(origin="researcher", at="事后回忆", timing="unknown", kind="original",
                      applies_to="A", facts=dict(success="提升两点", stop="最多三轮"))
        dispute = original(timing="conflict", basis="两份方案的解盲次序相反", facts=dict(comparator="原排序"))
        self.task(inquiry(old, memory, dispute))
        row = self.rows()["更新"]
        a = row["criteria"]["A"]
        self.assertEqual(row["material_state"], "recheck")
        self.assertEqual(a["conflicts"], ["comparator", "success"])
        self.assertEqual(a["original_before"], {"prediction": "命中更多"})
        self.assertIn("stop", a["unestablished"])
        self.assertEqual(a["records"][1]["timing"], "unknown")

    def test_protocol_and_proof_do_not_require_a_numeric_threshold(self):
        proof = dict(question="任意分组均成立吗", route="theory", criteria=[
            original(facts=dict(proposition="任意非空分组", assumptions="元素有限")),
            original(kind="proposal", origin="mentor", facts=dict(proposition="仅等长组"))])
        review = dict(question="哪些研究可纳入", route="systematic", criteria=[
            original(facts=dict(problem="复现可比性", eligibility="独立复现", exclusion="重复队列"))])
        self.task(inquiry(original(), 证明=proof, 综述=review))
        rows = self.rows()
        for name in ("证明", "综述"):
            a = rows[name]["criteria"]["A"]
            self.assertFalse(a["unestablished"])
            self.assertNotIn("success", a["original_before"])
        self.assertEqual(rows["证明"]["criteria"]["A"]["original_before"]["proposition"], "任意非空分组")

    def test_prior_access_same_day_and_unconfirmed_contract_require_review(self):
        self.save("plan", "P", dict(self.plan(), dataset="A", exposure="seen"))
        self.save("idea", "I", idea())
        self.save("idea", "J", idea("更快"))
        self.save("contract", "K", dict(contract(), authority="advice"), depends={"I": 1, "J": 1})
        self.task(inquiry(original(ref=dict(id="P", rev=1)), original(applies_to="B", decided_at="2026-04-05"),
                          original(applies_to="C", ref=dict(id="K", rev=1)), original(applies_to="D")))
        targets = self.rows()["更新"]["criteria"]
        for key, warning in zip("ABC", ("plan_reports_prior_access", "same_day_check_order", "unconfirmed_contract")):
            self.assertEqual(targets[key]["records"][0]["review"], [warning])
            self.assertFalse(targets[key]["original_before"])
        self.assertEqual(targets["D"]["original_before"], original()["facts"])

    def test_analysis_separates_two_intent_versions_even_when_plan_basis_is_shared(self):
        self.save("plan", "P", self.plan(), intent=inquiry(original()))
        self.save("run", "B", self.attempt("baseline", "running"), depends={"P": 1})
        later = inquiry(original(), original(kind="proposal", origin="mentor", facts=dict(stop="两次")))
        self.cli("save", "P", "--rev", "1", "--intent", json.dumps(later))
        self.save("run", "R", self.attempt("rerank", "running"), depends={"P": 2})
        self.save("analysis", "A", dict(self.analysis(), quality="incomplete", conclusion="undetermined"),
                  depends={"B": 1, "R": 1})
        a, b = self.cli("resume", "A")["plans"]
        self.assertEqual((a["rev"], b["rev"]), (1, 2))
        self.assertEqual(a["changed"], ["intent"])
        self.assertNotIn("两次", str(a))
        self.assertIn("两次", str(b))
        self.assertIsNone(self.cli("checkpoint", "A")["stop"])

    def test_recheck_exact_source_without_creating_evidence_or_leaking_across_projects(self):
        file = self.root / "plan.txt"
        file.write_text("原方案")
        files = self.cli("fingerprint", file.name)["files"]
        self.cli("save", "F", "--rev", "0", "--kind", "evidence", "--question", "方案",
                 "--finding", "原件", "--next", "细读", "--files", json.dumps(files))
        self.task(inquiry(original(ref=dict(id="F", rev=1)), original(facts=dict(stop="机时用尽"))))
        self.assertFalse(self.cli("trace", "T")["upstream"])
        self.assertEqual(self.rows()["更新"]["material_state"], "inspect_originals")
        self.assertEqual(self.rows()["更新"]["criteria"]["A"]["original_before"]["hypothesis"], "旧条目排名过高")
        file.write_text("修改")
        a = self.rows()["更新"]["criteria"]["A"]
        self.assertEqual(a["original_before"], dict(stop="机时用尽"))
        self.assertIn("prediction", a["recheck"])
        self.assertEqual(a["records"][0]["source"]["review"], ["plan.txt: changed"])
        other = ExperimentFixture()
        other.setUp()
        self.addCleanup(other.doCleanups)
        other.cli("resume", "T", code=1)
        self.cli("off")
        self.assertNotIn("inquiry", self.cli("resume", "T"))
        self.cli("history", "T", "1", code=1)

    def test_invalid_order_private_sources_and_silent_rewrites_fail_atomically(self):
        self.save("learning", "L", attempt("个人练习", "guided"))
        missing = original()
        del missing["basis"]
        bad = [missing, {}, [], original(facts={}), original(facts=dict(success="?")),
               original(facts=dict(verdict="passed")), original(kind="amendment"),
               original(origin="mentor"), original(kind="finding"), original(applies_to=" A"),
               original(decided_at="2026-04-09"), original(decided_at="bad"),
               original(seen_at="2026-03-31"), original(timing="after"), original(timing="guessed")]
        for key, rev in [("L", 1), ("T", 1), ("X", 1), ("L", True), ("L", 2**64)]:
            bad.append(original(ref=dict(id=key, rev=rev)))
        for record in bad:
            with self.subTest(record=record):
                self.task(inquiry(record), code=1)
        self.assertFalse(self.cli("resume")["stack"])
        self.task(inquiry(original()))

    def test_checkpoint_never_uses_hypothesis_as_a_missing_prediction(self):
        self.save("plan", "P", self.plan())
        old = self.cli("checkpoint", "P")
        self.assertEqual(old["hypothesis"], self.plan()["hypothesis"])
        self.assertEqual(old["criterion"], self.plan()["criterion"])
        for key in ("prediction", "success", "stop"):
            self.assertIsNone(old[key])
            self.assertIn(key, self.cli("schema", "plan", "--extended")["data"])
        self.save("plan", "Q", dict(self.plan(), prediction="?"), code=1)
        self.save("plan", "Q", dict(self.plan(), prediction="首位翻转以正向为主"))
        self.assertIsNone(self.cli("checkpoint", "Q")["success"])
        self.assertIn("首位翻转以正向为主", self.cli("report", "Q"))

    def test_profile_plan_cannot_supply_criteria_through_a_run(self):
        self.save("plan", "P", dict(self.plan(), prediction="私人预测"), kind="profile")
        self.save("run", "B", self.attempt("baseline", "running"), depends={"P": 1})
        analysis = dict(self.analysis(), quality="incomplete", conclusion="undetermined",
                        runs=[self.analysis()["runs"][0]])
        self.save("analysis", "A", analysis, depends={"B": 1})
        for key in ("B", "A"):
            view = self.cli("resume", key)
            self.assertNotIn("plans", view)
            self.assertNotIn("bound_plan", str(view))
        for key in ("P", "A"):
            result = self.cli("checkpoint", key)
            self.assertIn("private_record", result["blockers"])
            self.assertNotIn("私人预测", str(result))

    def test_actual_plan_version_is_restored_for_run_and_analysis_not_latest(self):
        p = dict(self.plan(), prediction="首位更多", success="净胜为正", stop="只比较一次",
                 dataset="toy-dev", exposure="seen")
        data = inquiry(original())
        self.save("plan", "P", p, intent=data)
        for key, arm in (("R", "rerank"), ("B", "baseline")):
            self.save("run", key, self.attempt(arm, "running"), depends={"P": 1})
        self.save("analysis", "A", dict(self.analysis(), quality="incomplete", conclusion="undetermined"),
                  depends={"B": 1, "R": 1})
        changed = dict(p, stop="三次", prediction="延迟更低", criterion="只看耗时")
        self.save("plan", "P", changed, rev=1, window="B", code=1)
        self.save("plan", "P", changed, rev=1, window="B", intent={})
        self.save("run", "R", dict(self.attempt("rerank", "running"), plan="?"), rev=1, depends={})
        a = self.cli("resume", "A", window="C")
        self.assertTrue(a["note"]["review"])
        self.assertEqual(len(a["plans"]), 1)
        bound = a["plans"][0]
        self.assertEqual(bound["prediction"], "首位更多")
        self.assertEqual(bound["changed"], ["criterion", "prediction", "stop", "intent"])
        self.assertEqual([r["id"] for r in bound["runs"]], ["B", "R"])
        self.assertEqual(bound["rev"], 1)
        self.assertIn("更新", bound["inquiry"]["inquiries"])
        self.assertEqual(self.cli("history", "R", "1")["plans"][0]["stop"], "只比较一次")
        self.assertNotIn("plans", self.cli("resume", "R"))
        self.assertEqual(self.cli("checkpoint", "P")["prediction"], "延迟更低")
