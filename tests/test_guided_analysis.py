"""Exercise the student-facing raw scan and repeated-measurement diagnostics."""
import csv
import json
import sys
from unittest.mock import patch

from test_cards import CardFixture, CLI

sys.path.insert(0, str(CLI.parent))
import table_scan


class RawTableTests(CardFixture):
    def test_keys_conflict_with_nonadjacent_retries_and_missing_fields(self):
        text = ("\ufeffstation,day,note,value\n"
                'private-01,01,"a,b",1.00\n'
                "private-02,01,x,NA\n"
                'private-01,01,"a,b",1.00\n'
                "private-01,01,y,1.00\n"
                "private-02,01,x,NA\n"
                ",02,z,NaN\n"
                "private-03,,z,-3.1\n")
        (self.root / "raw.csv").write_text(text)
        args = ("scan-table", "raw.csv", "--key", "station", "day", "--number", "value", "--by", "day")
        report = self.cli(*args, "--missing", "NA")
        self.assertNotIn("private-01", json.dumps(report))
        self.assertEqual(report["rows"], 7)
        self.assertEqual(report["keys"], dict(columns=["station", "day"], missing_rows=2,
                         distinct=2, repeated_rows=3, repeated_keys=2, conflicting_keys=1,
                         examples=dict(missing_key=[7, 8], repeated_key=[[2, 4], [3, 6]],
                                       conflicting_key=[[2, 5]])))
        self.assertEqual(report["columns"]["value"], dict(missing=2, missing_lines=[3, 6],
                         finite=4, minimum="-3.1", maximum="1.00", invalid=1, invalid_lines=[7]))
        self.assertEqual(report["groups"][0]["rows"], 5)
        self.assertEqual(report["groups"][0]["missing"]["value"], 2)
        self.assertEqual(report["groups"][1]["invalid"], {"value": 1})
        self.assertIsNone(report["groups"][2]["value"])
        self.assertEqual(self.cli(*args)["columns"]["value"]["invalid"], 3)
        self.assertEqual(report["files"], self.cli("fingerprint", "raw.csv")["files"])

    def test_physical_lines_zero_rows_limited_examples_and_invalid_values(self):
        path = self.root / "raw.tsv"
        path.write_text("key\tv\n")
        opts = ("scan-table", "raw.tsv", "--number", "v")
        self.assertEqual(self.cli(*opts)["rows"], 0)
        path.write_text('key\tv\n"line\nbreak"\t.\na\tinf\nb\t1_2\nc\tbad\n')
        v = self.cli(*opts)["columns"]["v"]
        self.assertEqual(v["invalid_lines"], [3, 4, 5])
        self.assertEqual((v["invalid"], v["finite"], v["minimum"]), (4, 0, None))

    def test_partial_invalid_streams_and_paths_are_not_certified(self):
        path = self.root / "values.csv"
        for raw in ("", ",v\n1,1", "a,a\n1,2", "a,v\n1", 'a,v\n"hello', "a,v\n1,2\n3,4,5"):
            path.write_text(raw)
            self.assertNotIn("rows", self.cli("scan-table", path.name, code=1))
        path.write_text("a,v\n" + "".join(f"{i},x\n" for i in range(257)))
        for extra in [("--key", "a", "a"), ("--number", "absent"), ("--by", "a")]:
            self.assertNotIn("rows", self.cli("scan-table", path.name, *extra, code=1))
        self.assertEqual(self.cli("scan-table", path.name)["rows"], 257)
        (self.root / "external").symlink_to(CLI)
        for bad in ("external", str(path), ".research-mentor/memory.sqlite3"):
            self.assertNotIn("rows", self.cli("scan-table", bad, code=1))

    def test_read_conflict(self):
        (self.root / "table.csv").write_text("a,b\n1,2")
        with patch.object(table_scan, "fingerprint", side_effect=["first", "changed"]):
            with self.assertRaises(table_scan.Conflict):
                table_scan.scan(self.root, "table.csv")


class LocalLossTests(CardFixture):
    def test_guardrail_case_and_three_pairs_of_energy_survive_a_window_change(self):
        fixture = CLI.parents[2] / "docs/examples/guided-analysis/robot.json"
        for name, body in json.loads(fixture.read_text()).items():
            (self.root / name).write_text(body)
        with (self.root / "complete.csv").open() as f:
            rows = list(csv.DictReader(f))
        with (self.root / "manifest.csv").open() as f:
            expected = [r["site"] + r["view"] for r in csv.DictReader(f)]
        (self.root / "planned.csv").write_text("id\n" + "\n".join(expected))
        for col, entries in [("old_cm", rows), ("new_cm", reversed(rows))]:
            lines = ["id,site,light,cm"] + [
                f"{r['site']}{r['view']},{r['site']},{r['view']},{r[col]}" for r in entries]
            (self.root / col).write_text("\n".join(lines))
        db = self.root / ".research-mentor/memory.sqlite3"
        before = db.read_bytes()
        raw = self.cli("scan-table", "energy.tsv", "--number", "Wh", "--missing", "NA",
                       "--key", "unit", "site", "--by", "unit")
        self.assertEqual(raw["columns"]["Wh"]["finite"], 7)
        self.assertEqual(raw["groups"][0]["missing"], {"Wh": 1})
        common = ("--id", "id", "--metric", "cm", "--scale", "raw", "--panel", "site", "light",
                  "--conditions", "3", "--manifest", "planned.csv")
        r = self.cli("compare", "old_cm", "new_cm", *common, "--direction", "lower", window="B")
        self.assertEqual((r["wins"], r["ties"], r["losses"], r["mean_change"]), (7, 3, 2, -1.25))
        local = r["panel"]["local_losses"]
        self.assertEqual(local, dict(subjects=2, hidden=2, by_net_outcome=dict(win=1, tie=1, loss=0),
                         hidden_examples=[dict(subject="A", condition="d", change=3, outcome="win"),
                                          dict(subject="B", condition="f", change=2, outcome="tie")]))
        reverse = self.cli("compare", "new_cm", "old_cm", *common, "--direction", "higher")
        self.assertEqual(reverse["panel"]["local_losses"]["by_net_outcome"], local["by_net_outcome"])
        self.assertEqual(reverse["panel"]["local_losses"]["hidden_examples"][0]["change"], -3)
        self.assertEqual(db.read_bytes(), before)

    def test_subject_count_not_number_of_affected_rows(self):
        for path, scores in [("base", [1, 1, 0, 0]), ("new", [0, 0, 1, 1])]:
            (self.root / path).write_text("id,i,view,hit\n" + "".join(
                f"{j},{j//2},{j%2},{x}\n" for j, x in enumerate(scores)))
        r = self.cli("compare", "base", "new", "--id", "id", "--metric", "hit", "--direction", "higher",
                     "--scale", "fraction", "--panel", "i", "view")
        self.assertEqual(r["losses"], 2)
        self.assertEqual(r["panel"]["local_losses"], dict(subjects=1, hidden=0, hidden_examples=[],
                                                         by_net_outcome=dict(win=0, tie=0, loss=1)))
