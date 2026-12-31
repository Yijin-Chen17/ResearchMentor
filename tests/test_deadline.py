"""End-to-end boundary, roster and failed attempt checks through the Skill CLI."""
import csv
import json
import shutil
from statistics import mean

from test_cards import CLI, CardFixture

PILOT = CLI.parents[2] / "docs/examples/delivery/pilot"


class DeadlineTests(CardFixture):
    def setUp(self):
        super().setUp()
        for source in PILOT.glob("*.csv"):
            shutil.copy(source, self.root)

    def score(self, name="old", out=None, *, code=0, window="A", carry="uid", manifest="assignment.csv"):
        optional = (["--carry", carry] if carry else []) + (["--out", out] if out is not None else [])
        return self.cli("score-deadline", name + ".csv", "--manifest", manifest, "--id", "qid",
                        "--status", "status", "--hit", "first_hit", "--ms", "ms", "--match", "batch",
                        "--limit-ms", "200", *optional, code=code, window=window)

    def compare(self):
        return self.cli("compare", "base/scores.csv", "test/scores.csv", "--manifest", "assignment.csv",
                        "--id", "qid", "--metric", "hit", "--direction", "higher", "--scale", "fraction",
                        "--group", "uid", "--match", "batch", window="other")

    def test_dry_read_export_replay_and_known_counts(self):
        before = set(self.root.iterdir())
        preview = self.score(carry=None)
        self.assertEqual(set(self.root.iterdir()), before)
        self.assertNotIn("uid", preview["examples"][0])
        a = self.score(out="base")
        b = self.score("new", "test", window="other")
        self.assertEqual((a["total"], a["hits"], b["total"], b["hits"]), (10, 6, 10, 8))
        self.assertEqual(a["reasons"], dict(correct=6, miss=2, late=1, timeout=1))
        with (self.root / "base/scores.csv").open() as stream:
            rows = {r["qid"]: r for r in csv.DictReader(stream)}
        self.assertEqual((rows["2"]["hit"], rows["8"]["hit"]), ("1", "0"))
        receipt = json.loads((self.root / "base/receipt.json").read_text())
        self.assertEqual(self.cli(*receipt["replay_args"])["files"], a["files"])
        self.assertEqual(receipt["artifact"], self.cli("fingerprint", "base/scores.csv")["files"])
        self.score(out="base", code=1)
        result = self.compare()
        self.assertEqual([result["mean_change"], result["equal_group_mean_change"]], [20, -6.25])
        self.assertEqual([mean(g[side + "_mean"] for g in result["groups"])
                          for side in ("baseline", "candidate")], [.75, .6875])

    def test_equal_size_identity_and_different_values(self):
        (self.root / "assignment.csv").write_text("qid,batch,uid\n" +
            "".join(f"{i},T,g{i % 2}\n" for i in range(10, 0, -1)))
        src = self.root / "new.csv"
        src.write_text(src.read_text().replace("201,1", "200,1"))
        self.score(out="base")
        self.assertEqual(self.score("new", "test")["hits"], 9)
        result = self.compare()
        self.assertEqual(result["equal_group_mean_change"], result["mean_change"])
        self.assertEqual(result["mean_change"], 30)

    def test_abort_before_export_and_keep_failure_receipt(self):
        path = self.root / "old.csv"
        text = path.read_text()
        for index, (was, bad) in enumerate([("ok,100,1", "ok,,1"), ("ok,100,1", "error,100,1"),
                ("100,1", "NaN,1"), ("100,1", "-1,1"), ("100,1", "100,2"), ("100,1", "100,"),
                ("1,T,ok", "2,T,ok"), ("1,T,ok", "1,U,ok"), ("1,T,ok,100,1\n", "")]):
            with self.subTest(bad=bad):
                path.write_text(text.replace(was, bad, 1))
                name = f"broken{index}"
                r = self.score(out=name, code=1)
                self.assertEqual([p.name for p in (self.root / name).iterdir()], ["failure.json"])
                failure = json.loads((self.root / name / "failure.json").read_text())
                self.assertEqual(r["detail"], failure["detail"])
                self.assertEqual(failure["files"]["old.csv"], self.cli("fingerprint", "old.csv")["files"]["old.csv"])

    def test_invalid_assignment_scope_and_no_implicit_write(self):
        self.score(manifest="old.csv", code=1)
        for path in ("../other", ".git", ".research-mentor", "x/b", ""):
            self.score(out=path, code=1)
        self.score(carry="hit", code=1)
        roster = self.root / "assignment.csv"
        roster.write_text(roster.read_text() + "5,T,x\n")
        self.score(code=1)
        self.cli("off")
        self.score(out="closed", code=1)
        self.assertFalse((self.root / "closed").exists())

    def test_ambiguous_group_labels_and_same_deadline(self):
        src = self.root / "old.csv"
        lines = src.read_text().splitlines()
        src.write_text("\n".join([lines[0] + ",uid"] + [s + ",x" for s in lines[1:]]) + "\n")
        self.score(code=1)
        src.write_text("\n".join(lines).replace("timeout,221,", "timeout,,1").replace("200,1", "200.00001,1"))
        result = self.score()
        self.assertEqual(result["hits"], 5)
        self.assertEqual(result["reasons"]["timeout"], 1)

    def test_probe_uses_copies_and_manifest_order(self):
        original = {p.name: p.read_bytes() for p in self.root.glob("*.csv")}
        cmd = ["score-deadline", "new.csv", "--manifest", "assignment.csv", "--id", "qid",
               "--status", "status", "--hit", "first_hit", "--ms", "ms", "--match", "batch",
               "--limit-ms", "200.25", "--probe"]
        result = self.cli(*cmd)
        checks = result["synthetic_checks"]
        self.assertEqual(checks["reversed"], "identical")
        self.assertIn("missing 1 ['8']", checks["drop"])
        self.assertIn("duplicate", checks["duplicate"])
        self.assertEqual(checks["boundary"], dict(id="8", ms="200.25", actual=1, expected=1))
        self.assertEqual(checks["late"], dict(id="8", ms="201.25", actual=0, expected=0))
        self.assertEqual(self.cli(*result["replay_args"], window="B")["synthetic_checks"], checks)
        self.assertEqual(result["hits"], 8)
        self.assertEqual(original, {p.name: p.read_bytes() for p in self.root.glob("*.csv")})
