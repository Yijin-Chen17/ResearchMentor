"""Exercise the offline teaching example and notebook via independent CLI processes."""
import subprocess
import sys

from test_cards import CLI, CardFixture


class PilotFixture(CardFixture):
    def pilot(self, *args, code=0):
        result = subprocess.run([sys.executable, "-B", CLI.with_name("pilot.py"), "toy", *args],
                                cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr)

    def compare(self, arm="rerank", code=0):
        return self.cli("compare", "toy/baseline.csv", f"toy/{arm}.csv", "--id", "qid",
                        "--metric", "hit", "--direction", "higher", "--scale", "fraction",
                        "--match", "split", "depth", "candidates", "truth", code=code)


class ComparisonTests(PilotFixture):
    def test_counterexample_to_guard(self):
        self.pilot("--challenge")
        replay = self.compare("guarded")
        self.assertEqual(replay["mean_change"], -25)
        self.assertEqual(replay["regressed_examples"], [dict(id="q8", change=-100)])
        self.assertEqual(self.compare()["improved_examples"], [dict(id="q7", change=100)])

    def test_teaching_pilot_and_counterfactuals(self):
        self.pilot()
        result = self.compare()
        self.assertAlmostEqual(result["baseline_mean"], 0.5)
        self.assertAlmostEqual(result["candidate_mean"], 4/6)
        self.assertAlmostEqual(result["mean_change"], 100/6)
        self.assertEqual(result["median_change"], 0)
        self.assertAlmostEqual(result["paired_sample_sd"], (17000/3)**0.5)
        self.assertEqual(result["change_unit"], "percentage points")
        self.assertEqual([result[k] for k in ("wins", "losses", "ties")], [2, 1, 3])
        self.assertEqual(result["regressed_examples"], [dict(id="q2", change=-100)])
        self.assertEqual(result["unchecked"]["toy/rerank.csv"], ["pred"])
        self.assertIn("depth", self.compare("deeper", code=1)["detail"])
        guard = self.compare("guarded")
        self.assertEqual(guard["losses"], 0)
        self.assertAlmostEqual(guard["candidate_mean"], 5/6)
        self.pilot(code=2)
        self.assertEqual(self.compare()["files"], result["files"])

    def test_lower_direction_shuffled_pairs_and_one_pair(self):
        def latency():
            return self.cli("compare", "a", "b", "--id", "id", "--metric", "ms",
                            "--direction", "lower", "--scale", "raw")
        (self.root / "a").write_text("id,ms\n01,10\n1,20\n")
        (self.root / "b").write_text("id,ms\n1,21\n01,5\n")
        result = latency()
        self.assertEqual(result["mean_change"], -2)
        self.assertEqual(result["improved_examples"], [dict(id="01", change=-5)])
        self.assertEqual(result["paired_sample_sd"], 18**0.5)
        for f in ["a", "b"]:
            (self.root / f).write_text("id,ms\n01,1.5\n")
        self.assertIsNone(latency()["paired_sample_sd"])

    def test_bad_files_never_silently_drop_data(self):
        (self.root / "a").write_text("id,x,s\nq,1,dev\n")
        args = ["--id", "id", "--metric", "x", "--scale", "fraction",
                "--direction", "higher", "--match", "s"]
        for bad, expected in [
            ("id,x,x", "header"), ("id,x", "columns"), ("id,x,s", "no data"),
            ("id,x,s\nq,1,dev\nq,0,dev", "duplicate id"), ("id,x,s\nx,1,dev", "Unpaired"),
            ("id,x,s\nq,1,test", "Control mismatch"), ("id,x,s\nq,1", "malformed"),
            ("id,x,s\nq,,dev", "empty"), ("id,x,s\nq,-1,dev", "fraction"),
            ("id,x,s\nq,NaN,dev", "nonfinite"), ("id,x,s\nq,inf,dev", "nonfinite"),
            ("id,x,s\nq,word,dev", "nonnumeric")
        ]:
            with self.subTest(bad=bad):
                (self.root / "b").write_text(bad)
                self.assertIn(expected, self.cli("compare", "a", "b", *args, code=1)["detail"])
        self.cli("compare", "a", "./a", *args, code=1)
        self.cli("compare", "a", "b", *args, "id", code=1)
        self.cli("compare", "a", str(CLI), *args, code=1)
        self.cli("off")
        self.assertIn("off", self.cli("compare", "a", "b", *args, code=1)["detail"])


class ExperimentFixture(PilotFixture):
    def plan(self):
        return dict(hypothesis="重排提高首位命中", rival="增加候选数", unit="逐查询配对",
                    split="toy-dev", controls="同候选、真值和查询", metric="首位命中率，越大越好",
                    uncertainty="只描述六条", criterion="净胜为正，限样例", budget="一次 CPU 演示",
                    arms=[dict(arm="baseline", change="原排序", purpose="参照"),
                          dict(arm="rerank", change="重排", purpose="估计排序增量")])

    def attempt(self, arm="baseline", status="completed"):
        return dict(plan="P", arm=arm, execution=status, command="pilot.py toy",
                    environment="CPU", inputs="固定教学数据", artifact=f"toy/{arm}.csv",
                    checks="待查" if status != "completed" else "核对命中")

    def analysis(self):
        return dict(metric="命中率", contrast="+1/6", uncertainty="仅此六条", quality="comparable",
                    conclusion="supports", limit="不推广", runs=[
                        dict(run="B", role="基线", observed="3/6"), dict(run="R", role="新", observed="4/6")])

    def diagnosis(self):
        return dict(symptom="q2 回退", impact="重排", resolution="首位翻转",
                    checks=[dict(cause="未召回", prediction="a 不在前二", probe="看候选", result="仍在")])

    def improvement(self):
        return dict(bottleneck="高分差回退", choice="先试门控", guardrail="保持救回数", stop="退化则回退",
                    options=[dict(change="大分差跳过", prediction="少翻错", test="同候选回放", cost="一次")])


class ExperimentTests(ExperimentFixture):
    def test_from_plan_to_iteration_across_windows_and_changed_file(self):
        self.save("plan", "P", self.plan())
        self.save("run", "B", self.attempt(status="running"), kind="evidence", depends={"P": 1})
        self.pilot()
        result = self.compare()
        for key, arm in [("B", "baseline"), ("R", "rerank")]:
            path = f"toy/{arm}.csv"
            self.save("run", key, self.attempt(arm), rev=int(key == "B"), depends={"P": 1},
                      kind="evidence", files={path: result["files"][path]})
        self.save("analysis", "A", self.analysis(), depends={"B": 2, "R": 1}, kind="evidence")
        self.cli("save", "P", "--rev", "1", "--next", "读 A 算 q2")
        self.assertEqual(self.cli("resume", window="new")["active"]["next_step"], "读 A 算 q2")
        self.assertIn("范围内支持", self.cli("report", "A", window="new"))
        self.save("diagnosis", "D", self.diagnosis(), depends={"A": 1})
        self.assertEqual(self.cli("back")["note"]["id"], "P")
        self.save("improvement", "I", self.improvement(), depends={"D": 1}, kind="decision")
        self.save("plan", "P2", self.plan(), depends={"I": 1})
        self.assertFalse(self.cli("resume", "P2")["note"]["review"])
        history = self.cli("history", "B", "1")["historical"]
        self.assertEqual(history["card"]["data"]["execution"], "running")
        (self.root / "toy/rerank.csv").write_text("changed")
        for key in ["R", "A", "D", "I", "P2"]:
            self.assertIn("待复核", self.cli("report", key, window="new"))
        self.assertFalse(self.cli("resume", "B")["note"]["review"])
        self.save("improvement", "other", self.improvement(), depends={"A": 1}, code=3)

    def test_unfinished_and_confounded_do_not_support_claims(self):
        for key, state in [("B", "failed"), ("R", "interrupted")]:
            self.save("run", key, dict(self.attempt(status=state), plan="?"))
        links = dict(B=1, R=1)
        self.save("analysis", "A", self.analysis(), depends=links, code=1)
        for quality in ("confounded", "incomplete"):
            data = dict(self.analysis(), quality=quality)
            self.save("analysis", "A", data, depends=links, code=1)
            self.save("analysis", quality, dict(data, conclusion="undetermined"), depends=links)
        self.assertIn("暂不能判断", self.cli("report", "confounded"))

    def test_schema_and_binding_constraints(self):
        for module in ("plan", "analysis", "diagnosis", "improvement"):
            self.assertEqual(self.cli("schema", module)["data"].keys(), getattr(self, module)().keys())
        plan = self.plan()
        self.save("plan", "P", dict(plan, arms=plan["arms"] * 2), code=1)
        self.save("plan", "P", plan)
        self.save("run", "B", self.attempt(status="running"), code=1)
        self.save("run", "B", self.attempt("unknown", "running"), depends={"P": 1}, code=1)
        self.save("run", "B", self.attempt(), depends={"P": 1}, code=1)
        self.save("analysis", "A", self.analysis(), code=1)
        self.save("diagnosis", "D", dict(self.diagnosis(), checks=[]), code=1)
        self.save("improvement", "I", self.improvement(), depends={"P": 1}, code=1)
        self.save("diagnosis", "D", self.diagnosis())
        self.save("improvement", "I", self.improvement(), depends={"D": 1})
