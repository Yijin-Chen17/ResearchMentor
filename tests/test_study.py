"""Review several kinds of evidence without creating an aggregate verdict."""
from test_experiments import ExperimentFixture
from test_panel import AUTHOR


class StudyTests(ExperimentFixture):
    def completed_example(self):
        self.pilot()
        files = self.compare()["files"]
        self.save("plan", "P", dict(self.plan(), dataset="toy-dev", exposure="seen"))
        for key, arm in (("B", "baseline"), ("R", "rerank")):
            path = f"toy/{arm}.csv"
            self.save("run", key, self.attempt(arm), depends={"P": 1},
                      kind="evidence", files={path: files[path]})
        self.save("analysis", "A", self.analysis(), depends={"B": 1, "R": 1}, kind="evidence")

    def test_missing_primary_cannot_be_filled_with_a_positive_secondary(self):
        self.completed_example()
        self.save("plan", "Q", dict(self.plan(), dataset="toy-dev", exposure="seen",
                                   prediction="在三候选中仍改善", stop="任一配置不一致"))
        self.save("run", "W", dict(self.attempt(status="running"), plan="Q"),
                  depends={"Q": 1}, kind="evidence")
        before = self.cli("resume")
        view = self.cli("study", "--primary", "Q", "--support", "A", window="B")
        main, extra = view["primary"][0], view["support"][0]
        self.assertEqual(main["prediction"], "在三候选中仍改善")
        self.assertEqual(main["stop"], "任一配置不一致")
        self.assertIsNone(main["success"])
        self.assertIn("missing_cells", main["blockers"])
        self.assertEqual(main["planned_cells"], 2)
        self.assertEqual(main["missing_cells"][0]["attempts"], ["W"])
        self.assertNotIn("recorded_conclusion", main)
        self.assertNotIn("conclusion", view)
        self.assertEqual(extra["recorded_conclusion"], "supports")
        self.assertIn("exploratory_or_seen", extra["blockers"])
        self.assertEqual(view["shared_datasets"], {"toy-dev": ["Q", "A"]})
        self.assertEqual(view["shared_plans"], {})
        self.assertEqual(before["stack"], self.cli("resume")["stack"])
        self.assertEqual(self.cli("resume", window="B")["stack"], [])
        switched = self.cli("study", "--primary", "A", "Q")
        self.assertEqual(switched["primary"], [extra, main])
        self.assertEqual(switched["support"], [])

    def test_match_checkpoint_and_surface_shared_sources_and_upstream_review(self):
        self.completed_example()
        self.cli("panel", "K", "open", "--rev", "0", payload=dict(
            AUTHOR, target="P", version=1, files=[], scope="design", limit=1))
        view = self.cli("study", "--primary", "A", "--support", "P")
        self.assertEqual(view["shared_plans"], {"P": ["A", "P"]})
        row = view["primary"][0]
        self.assertEqual(row["panels"][0]["id"], "K")
        single = self.cli("checkpoint", "A")
        for field in ("id", "rev", "route", "plan_basis", "blockers", "panels", "alerts", "review"):
            self.assertEqual(row[field], single[field])
        self.assertEqual(row["omitted_cells"], [])
        self.assertEqual(view["support"][0]["route"], "inspect_results")
        self.assertNotIn("recorded_conclusion", view["support"][0])

    def test_completed_but_omitted_is_not_a_missing_run(self):
        self.completed_example()
        partial = dict(self.analysis(), runs=self.analysis()["runs"][:1],
                       conclusion="undetermined", quality="incomplete")
        self.save("analysis", "partial", partial, depends={"B": 1}, kind="evidence")
        row = self.cli("study", "--primary", "partial")["primary"][0]
        self.assertEqual(row["missing_cells"], [])
        self.assertEqual(row["omitted_cells"], [dict(arm="rerank", slot="-", completed=["R"])])
        self.assertIn("omitted_cells", row["blockers"])
        self.assertEqual(row["recorded_conclusion"], "undetermined")

    def test_cross_window_changes_suppress_stale_conclusions(self):
        self.completed_example()
        (self.root / "toy/rerank.csv").write_text("changed")
        old = self.cli("study", "--primary", "A", "--support", "P", window="B")
        self.assertTrue(old["primary"][0]["review"])
        self.assertNotIn("recorded_conclusion", old["primary"][0])
        self.assertNotIn("planned_cells", old["primary"][0])
        self.assertEqual(old["support"][0]["missing_cells"][0]["attempts"], ["R"])
        self.save("plan", "P", dict(self.plan(), prediction="修订后预测"), rev=1, window="B")
        current = self.cli("study", "--primary", "P", "A")
        self.assertEqual(current["primary"][0]["rev"], 2)
        self.assertEqual(len(current["primary"][0]["missing_cells"]), 2)
        self.assertNotIn("prediction", current["primary"][1])

    def test_reject_repeated_nonresearch_and_unknown_ids_and_respect_off(self):
        self.save("plan", "P", self.plan())
        self.cli("save", "learning", "--rev", "0", "--kind", "profile", "--question", "private",
                 "--finding", "student-only-text", "--next", "check")
        for args in (("P", "--support", "P"), ("P", "--primary", "P"), ("P", "unknown"),
                     ("P", "--support", "learning")):
            error = self.cli("study", "--primary", *args, code=1)
            self.assertNotIn("student-only-text", str(error))
        self.cli("off")
        self.assertIn("off", self.cli("study", "--primary", "P", code=1)["detail"])
        self.assertFalse(self.cli("resume")["enabled"])
