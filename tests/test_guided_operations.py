"""Replay the bundled teaching example and project-local handoffs in temporary folders."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import test_cards
from test_cards import CardFixture


CASES = Path(__file__).resolve().parents[1] / "docs/examples/guided-operations"


def run_example(guide, folder):
    """Only run the trusted Python example in a shipped guide, never a project file or shell."""
    blocks = guide.read_text(encoding="utf-8").split("```sh\npython3 -B - <<'PY'\n")
    _, block = blocks
    source, _ = block.split("\nPY\n```", 1)
    return subprocess.run([sys.executable, "-I", "-X", "utf8", "-B", "-"], cwd=folder,
                          input=source, capture_output=True, encoding="utf-8", timeout=10)


class VisibleStepTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        skill = test_cards.CLI.parents[1]
        self.folder = Path(temp.name) / "results 1"
        subprocess.run([sys.executable, "-B", skill / "scripts/pilot.py", self.folder], check=True)
        self.source = self.folder / "rerank.csv"
        self.guide = skill / "references/experiment-analysis.md"

    def replay(self):
        return run_example(self.guide, self.folder)

    def test_student_can_find_misses_without_knowing_ids_or_column_positions(self):
        before = {f.name: f.read_bytes() for f in self.folder.iterdir()}
        result = self.replay()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[1:], ["q2 ab a b", "q5 ab c a"])
        self.assertEqual(before, {f.name: f.read_bytes() for f in self.folder.iterdir()})
        with self.source.open(encoding="utf-8", newline="") as stream:
            header, *rows = csv.reader(stream)
        with self.source.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header[::-1])
            for fields in reversed(rows):
                fields[0] = "item," + fields[0][1:]
                writer.writerow(fields[::-1])
        result = self.replay()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[1:], ["item,5 ab c a", "item,2 ab a b"])

    def test_missing_outcome_is_not_silently_counted_as_a_success(self):
        lines = self.source.read_text(encoding="utf-8").splitlines()
        lines[2] = lines[2].rsplit(",", 1)[0] + ",NA"
        self.source.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertNotEqual(self.replay().returncode, 0)


class TwoFileReplayTests(unittest.TestCase):
    def test_student_command_stops_before_reporting_losses_on_bad_pairs(self):
        with TemporaryDirectory() as tmp:
            folder = shutil.copytree(CASES / "clips", Path(tmp) / "字幕")
            guide = CASES / "README.md"
            result = run_example(guide, folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines(), ["s3 p2 1 → 0", "4 6 8"])
            path = folder / "第二版.csv"
            body = path.read_text(encoding="utf-8")
            for problem, bad in {
                "contradictory retry": body + "1,p2,s3\n",
                "duplicate masks a missing key": body.replace("0,p2,s3", "1,p1,s3"),
                "absent": body.replace("0,p2,s3\n", ""),
                "empty": body.replace("0,p2,s3", ",p2,s3"),
                "invalid": body.replace("0,p2,s3", "NA,p2,s3"),
            }.items():
                with self.subTest(problem=problem):
                    path.write_text(bad, encoding="utf-8")
                    result = run_example(guide, folder)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, "")


class GuidedHandoffTests(CardFixture):
    def test_pairing_requires_both_identity_fields_and_checks_conflicts_before_indexing(self):
        path = self.root / "第二版.csv"
        shutil.copyfile(CASES / "clips" / path.name, path)
        partial = self.cli("scan-table", path.name, "--key", "pt")
        self.assertEqual(partial["keys"]["distinct"], 2)
        args = ("scan-table", path.name, "--key", "show", "pt", "--number", "ok")
        report = self.cli(*args)
        self.assertEqual((report["rows"], report["keys"]["distinct"]), (8, 8))
        with path.open("a", encoding="utf-8", newline="") as stream:
            csv.writer(stream).writerow([1, "p2", "s3"])
        changed = self.cli(*args, window="B")
        self.assertEqual(changed["keys"]["examples"]["conflicting_key"], [[5, 10]])
        self.assertEqual(changed["keys"]["distinct"], 8)
        self.assertNotEqual(changed["files"], report["files"])

    def test_preserve_learner_boundary_across_windows_and_recheck_reordered_columns(self):
        table = self.root / "样张 明细.csv"
        shutil.copyfile(CASES / "one" / table.name, table)
        scan = self.cli("scan-table", table.name, "--key", "card", "light", "--number", "old", "new")
        self.cli("save", "R", "--rev", "0", "--question", "组会准入",
                 "--finding", "明细已核", "--next", "回到组会", "--location", "组会#结论",
                 "--files", json.dumps(scan["files"]))
        action = dict(task="R", topic="按阈值筛选", material=table.name, criterion="自己筛查",
                      area="测色", material_key="run4/limits", answer_shown="unshown", hint_level="pointer")
        self.save("exercise", "X", action, depends={"R": 1}, finding="只给表头",
                  next_step="学生自己选条件")
        self.cli("save", "P", "--rev", "0", "--question", "插查文献", "--finding", "待查",
                 "--next", "看表注")
        b = self.cli("resume", window="B")
        item, = b["exercises"]
        self.assertEqual((item["answer_shown"], item["hint_level"]), ("unshown", "pointer"))
        self.assertFalse(item["review"])
        self.assertFalse(b["coaching"])
        self.assertEqual(self.cli("resume", "X", window="B")["note"]["next_step"], "学生自己选条件")
        self.assertEqual(self.cli("resume", window="B")["stack"], [])
        with table.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.reader(stream))
        with table.open("w", encoding="utf-8", newline="") as stream:
            csv.writer(stream).writerows([a, b, old, new] for a, b, new, old in rows)
        new_item, = self.cli("resume", window="C")["exercises"]
        self.assertTrue(new_item["review"])
        self.assertIsNone(new_item["question"])
        self.assertEqual(self.cli("resume")["stack"], ["R", "P"])
        note = self.cli("back")["note"]
        self.assertEqual(note["location"], "组会#结论")
        self.assertTrue(note["review"])
        self.assertFalse(self.cli("coach", "按阈值筛选", "--area", "测色")["skills"])
