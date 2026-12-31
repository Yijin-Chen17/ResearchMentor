"""Discriminating comparisons belong to the plan that preceded each run."""
from test_experiments import ExperimentFixture


def contrast(**changes):
    row = dict(control_arm="baseline", test_arm="rerank", slot="-", if_main="同池仍有改善",
               if_rival="只有增加候选时改善", undecided="范围过宽时不判定",
               deliverable="同池配对胜负与未召回表")
    return dict(row, **changes)


class DesignTests(ExperimentFixture):
    def test_same_slot_and_distinct_predictions(self):
        spec = self.plan()
        for row in [contrast(slot="1"), contrast(test_arm="baseline"), contrast(control_arm="other"),
                    contrast(if_rival=" 同池仍有改善 "), contrast(undecided="-")]:
            self.save("plan", "P", dict(spec, contrasts=[row]), code=1)
        self.save("plan", "P", dict(spec, rival=spec["hypothesis"], contrasts=[contrast()]), code=1)
        spec["cells"] = [dict(arm="baseline", slot="1"), dict(arm="rerank", slot="2")]
        self.save("plan", "P", dict(spec, contrasts=[contrast(slot="1")]), code=1)
        spec["cells"].append(dict(arm="rerank", slot="1"))
        self.save("plan", "P", dict(spec, contrasts=[contrast(slot="1")]))
        self.assertEqual(self.cli("checkpoint", "P")["contrasts"], [contrast(slot="1")])

    def test_legacy_sanity_run_and_replay(self):
        self.assertIn("contrasts", self.cli("schema", "plan", "--extended")["data"])
        self.assertNotIn("contrasts", self.cli("schema", "plan")["data"])
        spec = self.plan()
        self.save("plan", "P", dict(spec, arms=spec["arms"][:1]))
        result = self.cli("checkpoint", "P")
        self.assertIsNone(result["contrasts"])
        self.assertEqual(result["rival"], spec["rival"])
        self.assertIsNone(result["prediction"])
        self.assertIn("missing_cells", result["blockers"])

    def test_switch_revise_and_keep_original_comparison(self):
        spec = dict(self.plan(), contrasts=[contrast()], dataset="toy-dev", exposure="seen")
        self.save("plan", "P", spec)
        self.save("run", "B", self.attempt(status="running"), depends={"P": 1})
        self.assertEqual(self.cli("resume", "P", "--attempts")["attempts"]["plans"][0]["contrasts"],
                         spec["contrasts"])
        new = [contrast(if_rival="仅扩大预算才有效")]
        self.save("plan", "P", dict(spec, contrasts=new), rev=1, window="other")
        old = self.cli("resume", "B", window="third")["plans"][0]
        self.assertEqual(old["contrasts"], [contrast()])
        self.assertIn("contrasts", old["changed"])
        self.assertTrue(old["review"])
        self.assertEqual(self.cli("checkpoint", "P", window="third")["contrasts"], new)
        self.assertIn(new[0]["deliverable"], self.cli("report", "P"))
        self.assertEqual(self.cli("resume")["stack"], ["P", "B"])

    def test_seen_batch_delivers_only_an_exploratory_plan(self):
        import json
        import runpy
        from test_cards import CLI
        examples = CLI.parents[2] / "docs/examples"
        runpy.run_path(str(examples / "first-check/prepare.py"))["prepare"]("r", self.root / "K")
        payload = json.loads((examples / "delivery/design/plan.json").read_text())
        files = ["K/" + name for name in ("protocol.md", "assignment.csv", "old.csv", "new.csv")]
        payload["files"] = self.cli("fingerprint", *files)["files"]
        self.cli("card", "plan", "K", "--rev", "0", payload=payload)
        view = self.cli("checkpoint", "K", window="new")
        self.assertEqual(view["exposure"], "seen")
        self.assertIsNone(view["success"])
        self.assertTrue(all(not cell["attempts"] for cell in view["cells"]))
        self.assertIn("未申请", view["budget"])
        (self.root / "K/new.csv").write_text("replaced")
        self.assertIn("K/new.csv: changed", self.cli("resume", "K")["note"]["review"])

    def test_review_gets_the_competing_predictions_without_the_author_finding(self):
        import json
        from test_panel import AUTHOR
        self.save("plan", "P", dict(self.plan(), contrasts=[contrast()]), finding="作者偏好第二组")
        self.cli("panel", "K", "open", "--rev", "0", payload=dict(
            AUTHOR, target="P", version=1, files=[], scope="design", limit=1))
        packet = self.cli("panel", "K", "packet", "--rev", "1")
        self.assertEqual(json.loads(packet["sources"]["S1"])["contrasts"], [contrast()])
        self.assertNotIn("作者偏好", str(packet))
