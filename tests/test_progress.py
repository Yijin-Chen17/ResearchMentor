"""Exercise independent execution, checking and interpretation through the real CLI."""
import json

from test_discovery import paper
from test_experiments import ExperimentFixture
from test_guidance import attempt
from test_original_criteria import original
from test_panel import AUTHOR, reply
from test_research import number
from test_routes import ITEMS, design, protocol, survey, theorem


QUESTION = "固定的六条查询上，重排相对原序的首位命中率能否提高至少20个百分点？"


def located_test(source="A", **patch):
    row = dict(origin="observed", source=source, at="主对比", detail="同候选集", limit="仅本批",
               use="tested_by", use_at="方案首行", claim=QUESTION)
    return dict(row, **patch)


def questions():
    sources = {"A": dict(rev=1, at="主对比")}
    return {"复现": dict(question=QUESTION, route="replication", sources=sources, materials=[located_test()]),
            "机制": dict(question="能归因于语义吗", route="mechanism", sources=sources)}


def index(view):
    return {(r["id"], r["rev"]): r for r in view["records"]}


class ProgressTests(ExperimentFixture):
    def view(self, key, rev=None, window="B"):
        args = ("resume", key) if rev is None else ("history", key, str(rev))
        return self.cli(*args, "--progress", window=window)["progress"]

    def first(self, key, rev=None):
        return self.view(key, rev)["records"][0]

    def task(self, key="T", rows=None, rev=0, window="A", **extra):
        args = []
        if rows:
            extra["intent"] = dict(origin="material", at="方案", inquiries=rows)
        for field, data in extra.items():
            args.extend(("--" + field, json.dumps(data)))
        self.cli("save", key, "--rev", str(rev), "--question", "当前进展", "--finding", "报告完成",
                 "--next", "写作", *args, window=window)

    def prepare(self, minimum="20", **overrides):
        spec = dict(self.plan(), dataset="fixed-six", exposure="fresh", criterion="至少20个百分点")
        if minimum:
            rule = {k: number()[k] for k in ("unit", "metric", "direction", "scale", "match", "count")}
            spec.update(rules=[dict(rule, minimum=minimum, control_arm="baseline", test_arm="rerank", slot="-")])
        self.spec = dict(spec, **overrides)
        self.save("plan", "P", self.spec, question=QUESTION)
        self.pilot()
        self.files = self.compare()["files"]
        for key, arm in (("B", "baseline"), ("R", "rerank")):
            data = self.attempt(arm)
            path = data["artifact"]
            self.save("run", key, data, depends={"P": 1}, kind="evidence", files={path: self.files[path]})

    def analyze(self, rev=0, key="A", **overrides):
        row = dict(self.analysis(), test_role="primary_test", integrity="checked", precision="adequate",
                   protection="not_applicable", judgment="仅本批，未达目标", conclusion="against",
                   contrast="提升16.67个百分点", numbers=[number()])
        self.save("analysis", key, dict(row, **overrides), rev=rev, question=QUESTION, files=self.files,
                  depends={"B": 1, "R": 1}, kind="evidence")

    def test_run_receipts_are_not_verification_or_a_result(self):
        self.prepare()
        work = self.view("P")
        self.assertEqual(work["current_work"]["covered"], 2)
        self.assertFalse(work["current_work"]["analyses"])
        self.assertEqual(index(work)["P", 1]["execution"]["state"], "runs_reported")
        self.assertEqual(index(work)["P", 1]["verification"]["state"], "unverified")
        for i, status in enumerate(("queued", "running", "interrupted", "failed", "finished_unverified")):
            self.save("run", "U", dict(self.attempt(status=status), plan="?", artifact="not-seen"), rev=i)
            if status == "finished_unverified":
                self.cli("save", "U", "--rev", str(i+1), "--state", "closed")
            run = self.first("U")
            self.assertEqual(run["execution"]["state"], status)
            self.assertEqual(run["verification"]["state"], "unverified")
            self.assertEqual(run["answer"]["state"], "unestablished")

    def test_negative_replication_and_untested_mechanism_stay_separate(self):
        self.prepare()
        self.analyze()
        self.task(rows=questions())
        self.task("W")
        db = self.root / ".research-mentor/memory.sqlite3"
        before = db.read_bytes()
        view = self.view("T")
        analysis = index(view)["A", 1]
        self.assertEqual([r["state"] for r in analysis["execution"]["runs"]], ["completed"]*2)
        checks = analysis["verification"]
        self.assertEqual(checks["state"], "replayed")
        self.assertTrue(checks["numbers"][0]["matches"])
        self.assertEqual(checks["numbers"][0]["calculated"], "16.67")
        self.assertFalse(checks["rules_met"])
        self.assertEqual(analysis["answer"]["state"], "review_negative")
        self.assertEqual(view["questions"]["复现"]["answer"], "check_scope")
        self.assertEqual(view["questions"]["机制"]["answer"], "no_test_link")
        self.assertNotIn("source_answer", view["questions"]["机制"]["sources"][0])
        self.assertEqual(self.view("P")["current_work"]["analyses"], ["A"])
        self.assertEqual(self.cli("resume", window="A")["stack"], ["P", "T", "W"])
        self.assertEqual(self.cli("resume", window="B")["stack"], [])
        self.assertEqual(db.read_bytes(), before)

    def test_precision_exposure_and_protection_constrain_answer_not_observed_change(self):
        self.prepare()
        for i, (patch, state) in enumerate([
            (dict(precision="limited"), "inconclusive"), (dict(conclusion="mixed"), "inconclusive"),
            (dict(conclusion="undetermined"), "inconclusive"), (dict(test_role="exploratory"), "limited"),
            (dict(protection="violated"), "limited"), (dict(integrity="unchecked"), "unestablished"),
        ]):
            self.analyze(i, **patch)
            row = self.first("A")
            self.assertFalse(row["verification"]["rules_met"])
            self.assertEqual(row["answer"]["state"], state)
            self.assertEqual(row["execution"]["state"], "analysis_recorded")

    def test_invalid_comparison_wrong_count_and_wrong_verdict_are_not_negative_answers(self):
        self.prepare()
        for i, (patch, reason, state) in enumerate([
            (dict(integrity="invalid"), "invalid_comparison", "failed"),
            (dict(quality="confounded", conclusion="undetermined"), "invalid_comparison", "failed"),
            (dict(numbers=[number(count="7")]), "number_mismatch", "failed"),
            (dict(conclusion="supports"), "verdict_conflict", "recheck"),
        ]):
            self.analyze(i, **patch)
            row = self.first("A")
            self.assertIn(reason, row["verification"]["blockers"])
            self.assertEqual(row["verification"]["state"], state)
            self.assertEqual(row["answer"]["state"], "withhold")

    def test_omission_cannot_be_fixed_by_a_closed_task_or_favorable_label(self):
        self.prepare()
        self.save("analysis", "O", dict(self.analysis(), runs=self.analysis()["runs"][:1]),
                  depends={"B": 1}, state="closed")
        row = self.first("O")
        self.assertIn("omitted_cells", row["verification"]["blockers"])
        self.assertEqual(len(row["execution"]["runs"]), 1)
        self.assertEqual(row["answer"]["recorded"], "supports")
        self.assertNotEqual(row["answer"]["state"], "review_support")

    def test_changed_and_missing_files_preserve_execution_and_withhold_interpretation(self):
        self.prepare()
        self.analyze()
        self.task(rows=questions())
        path = self.root / "toy/rerank.csv"
        original_bytes = path.read_bytes()
        for value in (b"changed", None):
            if value:
                path.write_bytes(value)
            else:
                path.unlink()
            view = self.view("T")
            row = index(view)["A", 1]
            self.assertEqual(view["questions"]["复现"]["answer"], "recheck")
            self.assertEqual(row["answer"]["recorded"], "against")
            self.assertEqual(row["answer"]["state"], "withhold")
            self.assertEqual(row["verification"]["state"], "recheck")
            self.assertNotIn("numbers", row["verification"])
            cell = self.view("P")["current_work"]["cells"][1]
            self.assertEqual(cell["reported_completed"], ["R"])
            self.assertFalse(cell["readable"])
        path.write_bytes(original_bytes)
        self.assertEqual(self.first("A")["answer"]["state"], "review_negative")

    def test_history_and_new_plan_do_not_claim_each_others_work(self):
        self.prepare()
        self.analyze()
        self.assertNotIn("current_work", self.view("P", 1))
        self.cli("save", "P", "--rev", "1", "--next", "汇报", window="C")
        self.assertEqual(self.view("P")["current_work"]["analyses"], ["A"])
        self.save("plan", "P", dict(self.spec, criterion="另一个批次"), rev=2, window="C")
        current = self.view("P")["current_work"]
        self.assertFalse(current["analyses"])
        self.assertEqual(current["covered"], 0)
        old = self.first("A")
        self.assertEqual(old["answer"]["recorded"], "against")
        self.assertEqual(old["verification"]["state"], "recheck")
        self.assertEqual(old["execution"]["runs"][0]["plan_rev"], 1)

    def test_prior_verdict_never_replayed_as_the_new_one(self):
        self.prepare()
        self.analyze()
        self.task(rows=questions())
        old = self.first("A", 1)
        self.assertEqual(old["verification"]["state"], "not_replayed")
        self.assertEqual(old["verification"]["recorded"]["precision"], "adequate")
        self.assertEqual(old["answer"]["state"], "historical")
        self.analyze(1, precision="limited")
        old = index(self.view("T"))["A", 1]
        self.assertEqual(old["current_rev"], 2)
        self.assertNotIn("rules_met", old["verification"])
        self.assertEqual(self.first("A")["answer"]["state"], "inconclusive")
        self.assertEqual(self.view("T")["questions"]["复现"]["answer"], "recheck")

    def test_prior_criteria_conflict_and_inspiration_do_not_turn_into_answers(self):
        self.prepare()
        self.analyze()
        rows = questions()
        rows["复现"]["criteria"] = [original(facts=dict(success="门槛甲")), original(facts=dict(success="门槛乙"))]
        rows["机制"]["materials"] = [located_test(use="inspired_by")]
        self.task(rows=rows)
        view = self.view("T")["questions"]
        self.assertEqual(view["复现"]["answer"], "recheck")
        self.assertEqual(view["复现"]["criteria"]["A"]["conflicts"], ["success"])
        self.assertEqual(view["机制"]["answer"], "no_test_link")

    def test_contrary_reports_held_for_comparison_not_a_vote(self):
        self.prepare(minimum=None)
        self.analyze()
        self.analyze(key="A2", conclusion="supports", judgment="采用净增判据")
        rows = questions()
        rows["复现"]["sources"]["A2"] = dict(rev=1, at="另一口径")
        rows["复现"]["materials"].append(located_test("A2"))
        self.task(rows=rows)
        view = self.view("T")
        self.assertEqual(index(view)["A2", 1]["answer"]["state"], "review_support")
        self.assertEqual(view["questions"]["复现"]["answer"], "compare_tests")

    def test_counterevidence_does_not_erase_recalculation(self):
        self.prepare()
        self.analyze()
        self.save("reading", "L", paper("source"))
        self.save("signal", "S", dict(source_id="L", target_id="P", at="§2", relation="contradicts",
                  why="原方案不适用"), depends={"P": 1, "L": 1})
        row = self.first("A")
        self.assertTrue(row["verification"]["alerts"])
        self.assertEqual(row["verification"]["state"], "replayed")
        self.assertEqual(row["answer"]["state"], "withhold")

    def test_pending_and_blocking_review_have_no_acceptance_effect(self):
        (self.root/"draft").write_text("总体4/6，全部提升")
        self.task(files=self.cli("fingerprint", "draft")["files"])
        self.cli("panel", "K", "open", "--rev", "0", payload=dict(
            AUTHOR, target="T", version=1, files=["draft"], scope="paper", limit=3))

        def submit(rev, context, **edits):
            packet = self.cli("panel", "K", "packet", "--rev", str(rev))
            self.cli("panel", "K", packet["role"], "--rev", str(rev), payload=reply(packet, context, **edits))

        submit(1, "reviewer")
        pending = self.first("T")
        self.assertEqual(pending["verification"]["objections"][0]["pending"], ["R1.1"])
        submit(2, "judge", outcomes={"R1.1":"open"})
        current = self.first("T")
        self.assertEqual(current["verification"]["objections"][0]["blocking"], ["R1.1"])
        self.assertEqual(current["answer"]["state"], "withhold")

    def test_search_reading_and_specialist_checks_retain_their_boundaries(self):
        self.save("survey", "S", survey(["10.0/first"]))
        self.save("reading", "L", paper("alpha", "abstract"))
        self.save("systematic", "SR", protocol(), depends={"S": 1})
        self.save("theory", "D", theorem())
        (self.root/"items.csv").write_text(ITEMS)
        self.save("benchmark", "B", design(), files=self.cli("fingerprint", "items.csv")["files"])
        self.assertEqual(self.first("S")["execution"]["screening"], {"pending": 1})
        self.assertFalse(self.first("L")["execution"]["locations"])
        self.assertEqual(self.first("SR")["verification"]["state"], "partial")
        self.assertEqual(self.first("D")["verification"]["blockers"][0]["step"], "L")
        bench = self.first("B")
        self.assertEqual(bench["verification"]["state"], "structural")
        self.assertEqual(bench["answer"]["state"], "unestablished")

    def test_no_replay_recipe_is_not_a_successful_replay(self):
        self.prepare(minimum=None)
        row = dict(self.analysis(), contrast="有改善", test_role="primary_test", integrity="checked",
                   precision="adequate", protection="met", judgment="人工记录")
        self.save("analysis", "A", row, depends={"B": 1, "R": 1})
        out = self.first("A")
        self.assertEqual(out["verification"]["state"], "recorded_only")
        self.assertEqual(out["answer"]["state"], "check_originals")

    def test_unplanned_mismatch_never_counts_as_a_verified_observation(self):
        self.pilot()
        self.files = self.compare()["files"]
        for key, arm in (("B", "baseline"), ("R", "rerank")):
            self.save("run", key, dict(self.attempt(arm), plan="?"), files=self.files)
        self.analyze(numbers=[number(count="7")])
        row = self.first("A")
        self.assertIn("unplanned_or_multiple_plans", row["verification"]["blockers"])
        self.assertIn("number_mismatch", row["verification"]["blockers"])
        self.assertEqual(row["verification"]["state"], "failed")
        self.assertEqual(row["answer"]["state"], "withhold")

    def test_switch_back_preserves_student_exercise_and_unrelated_question(self):
        self.prepare()
        self.analyze()
        rows = questions()
        rows["机制"] = dict(question="机制", materials=[
            dict(origin="pending", at="附录", detail="缺消融", limit="无法归因")])
        self.task(rows=rows)
        self.save("exercise", "E", dict(task="T", inquiry="复现", material="私有练习", topic="原表",
                  criterion="独立判断", participation="joint", answer_shown="unshown", hint_level="pointer"),
                  depends={"T": 1})
        self.task("W")
        baseline = self.view("T")
        self.assertNotIn("私有练习", str(baseline))
        (self.root / "toy/rerank.csv").write_text("changed")
        updated = self.view("T")
        self.assertEqual(updated["questions"]["复现"]["answer"], "recheck")
        self.assertEqual(updated["questions"]["机制"], baseline["questions"]["机制"])
        self.assertEqual(self.cli("back")["note"]["id"], "T")
        self.assertEqual(self.cli("resume", "E")["note"]["card"]["data"]["answer_shown"], "unshown")

    def test_mixed_views_disabled_and_private_records(self):
        self.task()
        self.save("learning", "L", attempt("私人练习", "independent"))
        self.task("Q", depends={"L": 1})
        for k in ("L", "Q"):
            for cmd in (("resume", k), ("history", k, "1")):
                self.assertNotIn("私人练习", str(self.cli(*cmd, "--progress", code=1)))
        for args in ((), ("T", "--evidence"), ("T", "--attempts"), ("T", "--decisions"),
                     ("T", "--materials", "."), ("T", "--offset", "0")):
            self.cli("resume", "--progress", *args, code=1)
        self.cli("history", "T", "1", "--evidence", "--progress", code=1)
        self.cli("off")
        self.assertNotIn("progress", self.cli("resume", "T", "--progress"))
        self.cli("history", "T", "1", "--progress", code=1)
