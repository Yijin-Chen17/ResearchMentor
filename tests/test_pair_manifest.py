"""Validate the planned population independently of the two reported arms."""
import sys
from unittest.mock import patch

from test_cards import CLI, CardFixture

sys.path.insert(0, str(CLI.parent))
import paired


class ManifestComparisonTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.manifest = self.root / "assignment.csv"
        self.manifest.write_text("\ufeffqid,batch\n03,K\n01,K\n02,K\n")
        (self.root / "old.csv").write_text("qid,hit,group\n01,1,x\n02,0,y\n03,1,x\n")
        (self.root / "new.csv").write_text("qid,hit,group\n02,1,y\n03,1,x\n01,1,x\n")

    def compare(self, manifest="assignment.csv", code=0, window="A"):
        extra = [] if manifest is None else ["--manifest", manifest]
        return self.cli("compare", "old.csv", "new.csv", "--id", "qid", "--metric", "hit",
                        "--scale", "fraction", "--direction", "higher", "--group", "group",
                        *extra, code=code, window=window)

    def test_disordered_manifest_preserves_grouping_and_refreshes_in_new_window(self):
        original = self.compare(None)
        self.assertNotIn("coverage", original)
        checked = self.compare()
        self.assertEqual(checked["coverage"], dict(manifest=self.manifest.name, id="qid", expected_count=3))
        self.assertEqual(checked["files"], self.cli("fingerprint", "old.csv", "new.csv", self.manifest.name)["files"])
        self.assertAlmostEqual(checked["mean_change"], 100 / 3)
        self.assertEqual(checked["equal_group_mean_change"], 50)
        self.assertEqual(checked["groups"], original["groups"])
        self.manifest.write_text("qid\n01\n02\n03\n04\n")
        self.assertIn("04", self.compare(code=1, window="B")["detail"])
        self.assertEqual(self.compare(None)["files"], original["files"])

    def test_identical_omission_and_equal_size_substitution(self):
        self.manifest.write_text("qid\n01\n02\n03\n04\n")
        failure = self.compare(code=1)
        self.assertNotIn("mean_change", failure)
        for arm in ("baseline", "candidate"):
            self.assertIn(f"{arm}: missing 1 ['04']", failure["detail"])
        self.manifest.write_text("qid\n01\n02\n04\n")
        detail = self.compare(code=1)["detail"]
        self.assertEqual(detail.count("missing 1 ['04'], extra 1 ['03']"), 2)

    def test_one_sided_gap_and_control_mismatch_remain_distinct(self):
        candidate = self.root / "new.csv"
        candidate.write_text("qid,hit,group\n02,1,y\n01,1,x\n")
        detail = self.compare(code=1)["detail"]
        self.assertIn("candidate: missing 1 ['03']", detail)
        self.assertNotIn("baseline:", detail)
        self.assertIn("Unpaired IDs", self.compare(None, code=1)["detail"])
        candidate.write_text("qid,hit,group\n02,1,y\n01,1,x\n03,1,y\n")
        self.assertIn("Control mismatch", self.compare(code=1)["detail"])

    def test_bad_manifest_cannot_certify_completeness(self):
        for body in ("", "qid\n", "other\n01\n", "qid,qid\n01,01\n", "qid\n01\n 01 \n",
                     "qid\n01\n  \n", "qid\n?\n", "qid\n01,extra\n"):
            with self.subTest(body=body):
                self.manifest.write_text(body)
                self.assertEqual(self.compare(code=1)["error"], "ValueError")

    def test_aliases_and_non_project_sources_are_rejected(self):
        (self.root / "alias").symlink_to("new.csv")
        (self.root / "external").symlink_to(CLI)
        for name in ("./old.csv", "alias"):
            self.assertIn("independent manifest", self.compare(name, code=1)["detail"])
        for name in ("external", str(self.manifest)):
            self.assertIn("inside this project", self.compare(name, code=1)["detail"])

    def test_manifest_changed_after_read_is_a_conflict(self):
        read = paired.benchmarks.rows

        def changed(*args, **kwargs):
            result = read(*args, **kwargs)
            self.manifest.write_text("qid\n01\n")
            return result

        with patch.object(paired.benchmarks, "rows", side_effect=changed):
            with self.assertRaises(paired.Conflict):
                paired.compare(self.root, "old.csv", "new.csv", "qid", "hit", "higher",
                               "fraction", [], manifest=self.manifest.name)
