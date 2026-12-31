"""Trace identity changes, incomplete coverage and multi-window analysis to raw rows."""
import csv
import json
import runpy
import shutil

from test_cards import CardFixture, CLI


class TableTests(CardFixture):
    def setUp(self):
        super().setUp()
        build = runpy.run_path(str(CLI.parents[2] / "docs/examples/delivery/tables/prepare.py"))["prepare"]
        for case in ("unequal", "balanced"):
            build(case, self.root / case)
        for path in (self.root / "unequal").glob("*.csv"):
            shutil.copy(path, self.root)

    def score(self, *extra, group=True, code=0, window="A", mapping="users.csv"):
        return self.cli("score-deadline", "old.csv", "--candidate", "new.csv", "--id", "qid",
                        "--manifest", "assignment.csv", "--hit", "first_hit", "--status", "status",
                        "--limit-ms", "200", "--ms", "ms", "--match", "batch",
                        *(["--group", "uid", "--mapping", mapping] if group else []),
                        *extra, code=code, window=window)

    def test_raw_replay_and_scored_replay_match(self):
        result = self.score("--out", "table", "--probe")
        self.assertIn("candidate_synthetic_checks", result)
        report = result["comparison"]
        self.assertEqual([report[k] for k in ("baseline_hits", "candidate_hits", "wins", "losses")],
                         ["75/100", "90/100", 23, 8])
        self.assertAlmostEqual(report["equal_group_baseline_mean"], 31 / 36)
        self.assertAlmostEqual(report["equal_group_candidate_mean"], 53 / 90)
        self.assertAlmostEqual(report["equal_group_mean_change"], -245 / 9)
        with (self.root / "table/pairs.csv").open() as fp:
            row = {r["qid"]: r for r in csv.DictReader(fp)}["74"]
        self.assertEqual([row[k] for k in ("uid", "baseline_label", "candidate_label", "baseline_ms",
                        "candidate_ms", "candidate_reason", "change_pp")], ["b", "1", "0", "110", "170", "miss", "-100"])
        self.assertEqual(self.cli("fingerprint", *result["artifact"])["files"], result["artifact"])
        other = self.cli("compare", "table/baseline.csv", "table/candidate.csv", "--manifest", "assignment.csv",
                         "--id", "qid", "--metric", "hit", "--direction", "higher", "--scale", "fraction",
                         "--match", "batch", "--group", "uid", window="B")
        self.assertEqual(other["groups"], report["groups"])
        self.assertEqual(self.cli(*result["replay_args"])["comparison"], report)

    def test_mapping_only_changes_group_layer(self):
        request = self.score(group=False)
        old = self.score()
        for key, report in (("R", request), ("G", old)):
            self.cli("save", key, "--rev", "0", "--question", key, "--finding", "分层",
                     "--next", "核验", "--files", json.dumps(report["files"]))
        shutil.copy(self.root / "balanced/users.csv", self.root)
        new = self.score(window="B")["comparison"]
        self.assertEqual(new["group_count"], 2)
        self.assertEqual(new["equal_group_mean_change"], 15)
        self.assertEqual(new["mean_change"], old["comparison"]["mean_change"])
        self.assertEqual(self.cli("resume", "G")["note"]["review"], ["users.csv: changed"])
        self.assertFalse(self.cli("resume", "R")["note"]["review"])

    def test_both_missing_or_ambiguous_mapping(self):
        for log in ("old.csv", "new.csv"):
            p = self.root / log
            original = p.read_text().splitlines()
            p.write_text("\n".join(row for row in original if not row.startswith("74,")))
        self.assertIn("missing 1", self.score("--out", "failed", code=1)["detail"])
        self.assertFalse((self.root / "failed/pairs.csv").exists())
        for log in ("old.csv", "new.csv"):
            shutil.copy(self.root / "unequal" / log, self.root)
        src = self.root / "users.csv"
        text = src.read_text()
        for bad in (text + "74,a,K\n", text.replace("74,b,K","74,b,J"), text.replace("74,b,K", "174,b,K"),
                    text.replace("74,b,K","74,,K")):
            src.write_text(bad)
            self.score(code=1)
            self.assertEqual(self.score(group=False)["comparison"]["mean_change"], 15)
        self.score(mapping="new.csv", code=1)
