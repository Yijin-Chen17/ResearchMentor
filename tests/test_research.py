"""Independent CLI processes sharing a real project, with synthetic observations."""
from test_cards import CardFixture
from test_discovery import paper, comparison, value
from test_experiments import ExperimentFixture


def idea(prediction="提高命中"):
    return dict(origin="失败记录", value="节省机时", hypothesis="重排有用", rival="多取了候选",
                prediction=prediction, test="同候选比较", falsifier="匹配后持平", budget="两天")


def contract():
    return dict(problem="能否提高命中", primary="I", authority="researcher", comparator="原序",
                criterion="同池净增", seen="看过开发集", resource="小时", cap="8", spent="2", change="先查收益",
                candidates=[dict(idea=k, cost=n, rationale="可重用输入", restart="另一方案不达标")
                            for k, n in [("I", "4"), ("J", "3")]])


class ResearchTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.save("idea", "I", idea())
        self.save("idea", "J", idea("延迟降低"), window="B")

    def test_pivot_preserves_original_target_and_three_stacks(self):
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1})
        self.cli("save", "W", "--rev", "0", "--question", "摘要", "--finding", "在写",
                 "--next", "结论", "--location", "稿件#2", "--depends", '{"I":1}')
        self.cli("save", "D", "--rev", "0", "--question", "补实验", "--finding", "待核", "--next", "对照")
        token = self.cli("trails", "W", window="C")["routes"][0]["token"]
        updated = dict(contract(), primary="J", spent="6", problem="精度持平能省时间吗",
                       criterion="延迟更低", seen="看过命中", change="精度持平，另测延迟")
        self.save("contract", "K", updated, rev=1, depends={"I": 1, "J": 1}, window="B")
        self.save("contract", "K", contract(), rev=1, depends={"I": 1, "J": 1}, code=3)
        self.assertEqual(self.cli("restore", token, window="C")["stack"], ["I", "W", "D"])
        self.assertEqual(self.cli("back", window="C")["note"]["location"], "稿件#2")
        anchor = self.cli("resume", window="C")["contracts"][0]
        # The old draft cited I. We have no record of which question it served.
        self.assertEqual((anchor["primary"], anchor["task_ideas"]), ("J", ["I"]))
        self.assertEqual(anchor["target_status"], "unknown")
        self.assertFalse(anchor["off_primary"])
        self.assertFalse(anchor["fits"])
        self.assertEqual(anchor["remaining"], 2)
        result = self.cli("portfolio", "K", window="C")
        self.assertEqual([t["prediction"] for t in result["timeline"]], ["提高命中", "延迟降低"])
        self.assertEqual(self.cli("resume", window="B")["stack"], ["J"])
        self.assertEqual(self.cli("resume")["stack"], ["I", "W", "D"])
        self.cli("save", "K", "--rev", "2", "--next", "核成本")
        self.assertEqual(len(self.cli("portfolio", "K")["timeline"]), 2)
        self.save("idea", "J", idea("时间减半"), rev=1, window="B")
        stale = self.cli("portfolio", "K")
        self.assertTrue(stale["review"])
        self.assertEqual(stale["prediction"], "延迟降低")

    def test_budget_and_anchor_invariants(self):
        links = {"I": 1, "J": 1}
        self.save("contract", "K", contract(), depends={"I": 1}, code=1)
        self.save("contract", "K", contract(), depends=links)
        for patch in [dict(primary="Z"), dict(primary="J"), dict(authority="advice"),
                      dict(resource="天"), dict(spent="1"), dict(spent="-1"), dict(criterion="其他"),
                      dict(candidates=contract()["candidates"]*2)]:
            self.save("contract", "K", dict(contract(), **patch), rev=1, depends=links, code=1)
        self.assertIn("同池净增", self.cli("report", "K"))
        self.cli("off")
        for cmd in ("portfolio", "impact", "checkpoint"):
            self.cli(cmd, "K", code=1)

    def setup_value(self):
        self.save("reading", "P", paper("旧"), kind="evidence")
        self.save("overlap", "N", dict(scope="旧材料", position="待核", comparisons=[
            comparison(c, "P", "different") for c in ("规则", "用途")]),
            depends={"I": 1, "P": 1}, kind="evidence")
        self.save("value", "V", value("retain", "retain", "continue"), depends={"I": 1, "N": 1})

    def test_new_reading_review_resolution_and_new_version(self):
        self.setup_value()
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1})
        self.assertEqual(self.cli("assess", "V")["decision"]["verdict_next"], "continue")
        self.save("reading", "X", dict(paper("不同名字"), method="距离选择"), kind="evidence", window="B")
        self.assertIsNone(self.cli("assess", "V")["decision"])
        self.assertIsNone(self.cli("portfolio", "K")["candidates"][0]["assessments"][0]["advice"])
        alert = self.cli("impact", "V", window="C")["alerts"][0]
        self.assertEqual(alert["affected"], ["N", "V"])
        self.assertEqual(alert["hits"][0]["terms"], ["距离选择"])
        self.assertEqual(self.cli("resume")["evidence_alert_count"], 1)
        edge = dict(source_id="X", target_id="N", at="§2", relation="unrelated", why="条件不一致")
        self.save("signal", "S", dict(edge, at="§3"), depends={"X": 1, "N": 1}, code=1)
        self.save("signal", "S", edge, depends={"X": 1, "N": 1})
        self.assertTrue(self.cli("assess", "V")["decision"])
        self.assertEqual(self.cli("impact", "X")["relations"][0]["relation"], "unrelated")
        self.save("reading", "X", dict(paper("不同名字"), method="另一种表达", version="v2"), rev=1)
        self.assertIsNone(self.cli("assess", "V")["decision"])
        self.assertTrue(self.cli("impact", "X")["relations"][0]["review"])
        self.save("signal", "S", dict(edge, relation="contradicts"), rev=1, depends={"X": 2, "N": 1})
        self.assertEqual(self.cli("audit", "V")["alerts"][0]["reason"], "evidence_change")
        self.save("overlap", "N", dict(scope="新增工作", position="撤回", comparisons=[
            comparison(c, "X", "same") for c in ("规则", "用途")]), rev=1, depends={"I": 1, "X": 2})
        self.assertTrue(self.cli("assess", "V")["review"])
        self.assertEqual(self.cli("resume")["stack"], ["I"])

    def test_survey_execution_status_and_legacy_rows(self):
        self.save("reading", "P", paper("旧"), kind="evidence")
        transfer = dict(paper="P", at="§2", domain="光谱", target="近邻库", mechanism="选样",
                        breaks="混叠", adapt="定原图", backsearch="S", baseline="随机", probe="复测",
                        reject="持平", mapping=[dict(source_role="光谱", target_role="像素", assumption="可比")])
        for i, state in enumerate([None, "planned", "partial", "failed", "searched"]):
            row = dict(date="2026-01-01", source="本地", query="k-center", outcome="仅计划，尚未执行")
            if state:
                row.update(search_state=state, outcome="未命中")
            self.save("survey", "S", dict(scope="查名称", gaps="仅本地", papers=[], queries=[row]),
                      kind="evidence", rev=i)
            self.save("transfer", "T", transfer, depends={"P": 1, "S": i+1}, rev=i)
            self.assertEqual(bool(self.cli("audit", "T")["findings"]), state != "searched")
            self.assertEqual(bool(self.cli("impact", "T")["alerts"]), state != "searched")
            self.assertEqual(self.cli("impact", "T")["searches"][0]["queries"][0]["search_state"],
                             state or "planned")
            self.assertIn("k-center", self.cli("report", "S"))


def number(expected="16.67", **patch):
    row = dict(at="-", excerpt="提升16.67个百分点", baseline="toy/baseline.csv", candidate="toy/rerank.csv",
               unit="qid", metric="hit", scale="fraction", direction="higher", match="split,depth,candidates,truth",
               count="6", stat="change", expected=expected)
    return dict(row, **patch)


class VerificationTests(ExperimentFixture):
    def setUp(self):
        super().setUp()
        self.pilot()
        self.files = self.compare()["files"]
        self.design = dict(self.plan(), dataset="toy-dev", exposure="fresh",
                           cells=[dict(arm=k, slot="42") for k in ("baseline", "rerank")])
        self.result = dict(self.analysis(), contrast="提升16.67个百分点", numbers=[number()],
                           test_role="primary_test", integrity="checked", precision="adequate",
                           protection="met", judgment="本教学样例净增，暂不外推")

    def run_pair(self, plan="P", prefix=""):
        for key, arm in [("B", "baseline"), ("R", "rerank")]:
            row = dict(self.attempt(arm), slot="42", plan=plan)
            self.save("run", prefix+key, row, depends={plan: 1}, kind="evidence",
                      files={row["artifact"]: self.files[row["artifact"]]})

    def test_checkpoint_counts_failures_and_exposure_across_plan_ids(self):
        self.save("plan", "P", self.design)
        self.save("run", "F", dict(self.attempt(status="failed"), slot="42"), kind="evidence", depends={"P": 1})
        self.assertEqual(self.cli("checkpoint", "P")["route"], "complete_runs")
        self.run_pair()
        self.save("analysis", "A", self.result, depends={"B": 1, "R": 1}, files=self.files, kind="evidence")
        out = self.cli("checkpoint", "A", window="B")
        self.assertEqual(out["route"], "review_support")
        self.assertEqual(len(out["cells"][0]["attempts"]), 2)
        self.assertEqual(out["numbers"][0]["calculated"], "16.67")
        self.save("plan", "Q", self.design, window="B")
        self.run_pair("Q", "Q")
        second = dict(self.result, runs=[dict(r, run="Q"+r["run"]) for r in self.result["runs"]])
        self.save("analysis", "A2", second, depends={"QB": 1, "QR": 1}, files=self.files, kind="evidence")
        view = self.cli("checkpoint", "A2")
        self.assertEqual(view["route"], "explore")
        self.assertEqual(len(view["prior_uses"]), 2)
        self.assertEqual(self.cli("resume")["stack"], ["P"])
        self.assertEqual(self.cli("resume", window="B")["stack"], ["Q"])
        (self.root/"toy/rerank.csv").write_text("changed")
        self.assertFalse(self.cli("checkpoint", "A")["numbers"])
        self.assertFalse(self.cli("audit", "A")["numbers"])

    def test_checkpoint_decisions_and_omissions(self):
        self.save("plan", "P", self.design)
        self.run_pair()
        for i, (change, route) in enumerate([
                (dict(precision="limited", conclusion="against"), "supplement"),
                (dict(test_role="exploratory"), "explore"), (dict(protection="violated"), "narrow"),
                (dict(integrity="invalid"), "repair"), (dict(conclusion="against"), "review_alternatives"),
                (dict(numbers=[number(count="7")]), "repair")]):
            self.save("analysis", "A", dict(self.result, **change), rev=i, files=self.files,
                      depends={"B": 1, "R": 1}, kind="evidence")
            self.assertEqual(self.cli("checkpoint", "A")["route"], route)
        partial = dict(self.analysis(), runs=self.analysis()["runs"][:1])
        self.save("analysis", "U", partial, depends={"B": 1}, kind="evidence")
        self.assertIn("omitted_cells", self.cli("checkpoint", "U")["blockers"])
        self.save("run", "other", dict(self.attempt(), slot="8"), depends={"P": 1}, code=1)
        self.save("run", "rep", dict(self.attempt(), slot="42"), depends={"P": 1}, files=self.files)
        self.assertIn("multiple_successes_per_cell", self.cli("checkpoint", "A")["blockers"])

    def test_threshold_uses_exact_gain_before_printing(self):
        rule = {k: number()[k] for k in ("unit", "metric", "scale", "direction", "match", "count")}
        rule.update(control_arm="baseline", test_arm="rerank", minimum="16.67", slot="42")
        self.save("plan", "P", dict(self.design, rules=[rule]))
        self.run_pair()
        self.save("analysis", "A", self.result, depends={"B": 1, "R": 1}, files=self.files, kind="evidence")
        result = self.cli("checkpoint", "A")
        self.assertTrue(result["numbers"][0]["matches"])
        self.assertFalse(result["thresholds"][0]["met"])
        self.assertIn("verdict_conflict", result["blockers"])
        self.assertEqual(self.cli("audit", "A")["checkpoints"][0]["route"], "recheck")
        self.save("plan", "X", dict(self.design, rules=[dict(rule, slot="0")]), code=1)

    def test_counterevidence_and_bound_draft_do_not_steal_focus(self):
        self.save("idea", "I", idea())
        self.save("plan", "P", self.design, depends={"I": 1})
        self.run_pair()
        self.save("analysis", "A", self.result, depends={"B": 1, "R": 1}, files=self.files, kind="evidence")
        self.save("signal", "S", dict(source_id="A", at="R", target_id="I", relation="investigate",
                  why="核对回退样例"), depends={"A": 1, "I": 1}, window="B")
        (self.root/"draft.md").write_text("本例提升16.67个百分点")
        files = dict(self.files, **self.cli("fingerprint", "draft.md")["files"])
        self.save("paper", "W", dict(reader="学生", problem="对照", story="复现", boundary="仅样例",
                  sections=[dict(at="摘要", question="差多少", evidence="A", draft="本例提升16.67个百分点")],
                  numbers=[number(at="draft.md")]), files=files, depends={"A": 1}, window="C")
        result = self.cli("audit", "W", window="B")
        self.assertEqual([r["id"] for r in result["numbers"]], ["A", "W"])
        self.assertIn("W", result["alerts"][0]["affected"])
        self.assertEqual(self.cli("resume")["stack"], ["I", "P"])
        self.assertEqual(self.cli("resume", window="C")["stack"], ["W"])
        (self.root/"draft.md").write_text("本例提升33.33个百分点")
        self.assertEqual([r["id"] for r in self.cli("audit", "W")["numbers"]], ["A"])

    def test_bound_wrong_numbers_replay_through_manuscript(self):
        text = "从3/6到5/6，提升33.33个百分点"
        claim = dict(statement=text, prior="未知", support="observation", basis="六条", limit="仅此", rewrite=text)
        self.save("claim", "C", claim, kind="evidence", files=self.files)
        self.assertEqual(self.cli("audit", "C")["findings"][0]["code"], "unverified_numbers")
        rows = [number(x, stat=s, excerpt=text) for x, s in [
            ("3/6", "baseline_hits"), ("5/6", "candidate_hits"), ("33.33", "change")]]
        self.save("claim", "C", dict(claim, numbers=rows), rev=1, kind="evidence", files=self.files)
        self.cli("save", "W", "--rev", "0", "--question", "摘要", "--finding", "待核",
                 "--next", "复算", "--depends", '{"C":2}')
        audit = self.cli("audit", "W", window="B")
        self.assertEqual([r["calculated"] for r in audit["numbers"]], ["3/6", "4/6", "16.67"])
        self.assertEqual([f["code"] for f in audit["findings"]], ["number_mismatch"]*2)
        self.assertEqual(self.cli("resume")["stack"], ["W"])
        for invalid in (number("3.33", excerpt=text), number("3.33", excerpt="3.33"),
                        number("33.33", excerpt=text, at="../draft"),
                        number("33.33", excerpt=text, baseline="unknown")):
            self.save("claim", "C", dict(claim, numbers=[invalid]), rev=2, kind="evidence", files=self.files, code=1)
