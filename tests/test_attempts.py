"""Actual attempts are distinct from expected cells, edits and inferred outcomes."""
from test_experiments import ExperimentFixture
from test_guidance import attempt


def cost(amount, unit="GPU·h", at="账单第 2 行"):
    return dict(amount=amount, unit=unit, at=at)


class AttemptTests(ExperimentFixture):
    def view(self, key="P", window="B"):
        return self.cli("resume", key, "--attempts", window=window)["attempts"]

    def setup_plan(self, count=3):
        spec = self.plan()
        spec.update(arms=spec["arms"][1:], budget="10 GPU·h", limits=[cost("10", at="方案 §2")],
                    cells=[dict(arm="rerank", slot=str(i+1)) for i in range(count)])
        self.save("plan", "P", spec)
        return spec

    def job(self, key, slot, state, amount=None, rev=0, plan_rev=1, **extra):
        data = dict(self.attempt("rerank", state), slot=str(slot), job_id=f"cluster/{key}",
                    artifact=f"{key}.csv", inputs=f"seed={slot}")
        if amount is not None:
            data["usage"] = [cost(amount, at=f"账单 {key}")]
        data.update(extra)
        files = {}
        if state == "completed":
            (self.root / data["artifact"]).write_text(f"value\n{slot}\n")
            files = self.cli("fingerprint", data["artifact"])["files"]
        self.save("run", key, data, rev=rev, files=files, depends={"P": plan_rev}, kind="evidence")
        return data

    def test_tracker_is_not_a_live_monitor_and_receipts_are_not_results(self):
        self.setup_plan()
        self.job("J1", 1, "completed", "1.5")
        self.job("J2", 2, "completed", "2")
        self.job("J3", 3, "running", "0.2")
        self.job("J3", 3, "interrupted", "0.5", rev=1)
        self.job("J4", 3, "queued", "0")
        self.cli("save", "W", "--rev", "0", "--question", "改引言", "--finding", "未完", "--next", "核第3段")
        (self.root / "J2.csv").unlink()
        db = self.root / ".research-mentor/memory.sqlite3"
        before = db.read_bytes()
        plan, = self.view()["plans"]
        self.assertEqual(plan["recorded_statuses"], {"completed": 2, "interrupted": 1, "queued": 1})
        one, two, three = plan["cells"]
        self.assertEqual(one["attempts"][0]["artifact_state"], "fingerprint_matches")
        self.assertEqual(two["attempts"][0]["artifact_state"], "unavailable")
        self.assertFalse(two["completed"])
        self.assertEqual([r["id"] for r in three["attempts"]], ["J3", "J4"])
        self.assertEqual([v["execution"] for v in three["attempts"][0]["changes"]], ["running", "interrupted"])
        usage, = plan["costs"]["by_unit"]
        self.assertEqual(usage["known"], "4.0")
        self.assertIsNone(usage["difference"])
        self.assertIn("已排队", self.cli("report", "J4"))
        self.assertEqual(self.cli("checkpoint", "P")["route"], "complete_runs")
        self.assertEqual(self.cli("resume")["stack"], ["P", "W"])
        self.assertEqual(self.cli("resume", window="B")["stack"], [])
        self.assertEqual(before, db.read_bytes())

    def test_failure_repeat_missing_and_progress_only(self):
        self.setup_plan()
        self.job("F", 1, "failed", "0.7")
        self.job("R", 1, "completed", "1.1")
        self.job("S", 1, "completed", "0.3")
        self.job("U", 2, "finished_unverified")
        self.cli("save", "F", "--rev", "1", "--next", "只改待办")
        plan, = self.view()["plans"]
        one, two, three = plan["cells"]
        self.assertEqual(one["completed"], ["R", "S"])
        self.assertEqual(len(one["attempts"][0]["changes"]), 1)
        self.assertEqual(two["attempts"][0]["artifact_state"], "unverified")
        self.assertEqual(three["record"], "no_record")
        self.assertEqual(plan["costs"]["without_usage"], ["U"])
        self.assertEqual(plan["costs"]["by_unit"][0]["known"], "2.1")
        self.assertIsNone(plan["costs"]["by_unit"][0]["difference"])
        (self.root / "S.csv").write_text("replaced")
        cell = self.view()["plans"][0]["cells"][0]
        self.assertEqual(cell["completed"], ["R"])
        self.assertEqual(cell["attempts"][2]["artifact_state"], "changed")

    def test_old_plan_keeps_its_own_attempts_and_analysis_keeps_bound_run(self):
        self.save("plan", "P", self.plan())
        self.pilot()
        for key, arm in (("B", "baseline"), ("R", "rerank")):
            data = self.attempt(arm)
            files = self.cli("fingerprint", data["artifact"])["files"]
            self.save("run", key, data, files=files, depends={"P": 1}, kind="evidence")
        self.save("analysis", "A", self.analysis(), depends={"B": 1, "R": 1}, kind="evidence")
        self.save("run", "R", dict(data, inputs="修正记录"), rev=1, window="B")
        self.save("plan", "P", dict(self.plan(), split="新测试集"), rev=1, window="C")
        current, = self.view()["plans"]
        self.assertTrue(all(c["record"] == "no_record" for c in current["cells"]))
        self.assertEqual(len(current["other_versions"]), 2)
        actual = self.view("A")
        original, = actual["plans"]
        self.assertEqual((original["rev"], original["split"]), (1, "toy-dev"))
        self.assertTrue(original["review"])
        bound = next(r for r in actual["bound_runs"] if r["id"] == "R")
        self.assertEqual((bound["rev"], bound["inputs"]), (1, "固定教学数据"))
        self.assertTrue(bound["review"])
        latest = original["cells"][1]["attempts"][0]
        self.assertEqual((latest["rev"], latest["used_revisions"]), (2, [1]))

    def test_totals_do_not_double_count_edits_or_conflicting_job_identifiers(self):
        self.setup_plan(2)
        self.job("A", 1, "failed", "0.1")
        self.job("B", 2, "completed", "10.2")
        self.cli("save", "P", "--rev", "1", "--next", "仅更新待办")
        totals = self.view()["plans"][0]["costs"]["by_unit"][0]
        self.assertEqual((totals["known"], totals["difference"]), ("10.3", "-0.3"))
        self.job("C", 1, "interrupted", "0.1", job_id="cluster/A", plan_rev=2)
        view = self.view()["plans"][0]["costs"]
        self.assertEqual(view["duplicate_jobs"], ["cluster/A"])
        self.assertEqual(view["ambiguous_ids"], ["A", "C"])
        self.assertEqual(view["by_unit"][0]["known"], "10.2")
        self.assertIsNone(view["by_unit"][0]["difference"])

    def test_reassigned_run_remains_locatable_but_not_counted_twice(self):
        spec = self.setup_plan(1)
        self.save("plan", "Q", spec)
        self.cli("save", "F", "--rev", "0", "--question", "运行", "--finding", "待核",
                 "--next", "查回执", "--kind", "evidence")
        data = self.job("F", 1, "failed", "1", rev=1)
        self.save("run", "F", dict(data, plan="Q"), rev=2, depends={"Q": 1}, window="C")
        before, = self.view("P")["plans"]
        after, = self.view("Q")["plans"]
        self.assertEqual(before["cells"][0]["record"], "no_record")
        self.assertEqual(before["other_versions"][0]["rev"], 2)
        self.assertIsNone(before["costs"]["by_unit"][0]["known"])
        self.assertEqual(after["costs"]["by_unit"][0]["known"], "1")
        self.assertEqual(self.cli("history", "F", "2")["historical"]["card"]["data"]["plan"], "P")

    def test_different_units_and_changed_identity(self):
        self.setup_plan(2)
        self.job("A", 1, "interrupted", usage=[cost("9", "分钟")])
        self.job("B", 2, "failed", "3")
        costs = self.view()["plans"][0]["costs"]
        self.assertEqual({v["unit"]: v["known"] for v in costs["by_unit"]}, {"分钟": "9", "GPU·h": "3"})
        self.assertTrue(all(r["difference"] is None for r in costs["by_unit"]))
        self.job("A", 1, "failed", "2", rev=1, job_id="different")
        self.assertEqual(self.view()["plans"][0]["costs"]["ambiguous_ids"], ["A"])

    def test_paper_access_and_reading_evidence_are_separate(self):
        queries = [dict(date="2026-01-01", source="索引", query=q, outcome=o)
                   for q, o in (("甲", "待检索"), ("乙", "超时"), ("丙", "0 hits"))]
        survey = dict(scope="期刊", gaps="补会议", queries=queries, papers=[
            dict(source=src, title="相同标题", decision="keep", reason="候选")
            for src in ("doi:10.0000/example", "other")])
        self.save("survey", "S", survey)
        (self.root / "full").write_text("abstract")
        files = self.cli("fingerprint", "full")["files"]
        for key, level, where in (("A", "abstract", "摘要"), ("B", "body", "表2"), ("C", "body", "?")):
            data = dict(title="不同标题", source="https://doi.org/10.0000/EXAMPLE", version=key,
                        access="full", method="节选", evidence=[dict(at=where, level=level, claim="改善",
                        observation="数据", limit="未知")])
            self.save("reading", key, data, files=files if key == "B" else {}, kind="evidence")
        result, = self.view("S")["surveys"]
        self.assertEqual([q["search_state"] for q in result["queries"]], ["planned", "failed", "searched"])
        first, second = result["papers"]
        self.assertEqual([len(r["body_entries"]) for r in first["matching_readings"]], [0, 1, 0])
        self.assertEqual(second["matching_readings"], [])
        self.assertEqual(self.view("B")["readings"], [first["matching_readings"][1]])
        (self.root / "full").unlink()
        changed = self.view("S")["surveys"][0]["papers"][0]["matching_readings"][1]
        self.assertTrue(changed["review"])
        self.assertEqual(changed["body_entries"], [])

    def test_unbound_runs_private_records_and_generic_work(self):
        self.save("run", "X", dict(self.attempt(status="failed"), plan="?"))
        self.assertEqual(self.view("X")["plans"], [])
        self.assertIsNone(self.view("X")["bound_runs"][0]["plan_rev"])
        self.save("learning", "L", attempt("私有练习", "independent"))
        self.cli("resume", "L", "--attempts", code=1)
        self.cli("save", "W", "--rev", "0", "--question", "改稿", "--finding", "起草",
                 "--next", "校对", "--related", '["L"]')
        self.cli("save", "W", "--rev", "1", "--finding", "缩小主张")
        self.cli("save", "W", "--rev", "2", "--next", "改图")
        current = self.view("W")
        self.assertNotIn("私有练习", str(current))
        self.assertEqual([v["finding"] for v in current["records"][0]["changes"]], ["起草", "缩小主张"])

    def test_validation_and_disabled_project(self):
        for rows in ([], [cost("-1")], [cost("nan")], [cost("1"), cost("2")],
                     [cost("1", at="?")], [cost("1e4")], [cost("1", unit=" ")]):
            self.save("plan", "P", dict(self.plan(), limits=rows), code=1)
        self.save("run", "F", dict(self.attempt(status="failed"), plan="?", usage=[cost("1.2.3")]), code=1)
        self.assertIn("usage", self.cli("schema", "run", "--extended")["data"])
        self.assertNotIn("limits", self.cli("schema", "plan")["data"])
        self.cli("resume", "--attempts", code=1)
        self.cli("resume", "P", "--attempts", "--materials", ".", code=1)
        self.cli("off")
        self.assertNotIn("attempts", self.cli("resume", "P", "--attempts"))
