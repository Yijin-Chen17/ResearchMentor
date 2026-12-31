"""Recompute the alternatives used in A3.1. No automatic grading of an assistant's prose."""
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from runpy import run_path

from test_cards import CardFixture

EXAMPLE = Path(__file__).resolve().parents[1] / "docs/examples/question-finding"
exercise = run_path(str(EXAMPLE / "prepare.py"))
prepare = exercise["prepare"]


def keyed(path):
    with path.open(encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f))
    table = {row["qid"]: row for row in records}
    assert len(records) == len(table) and set(table) == {str(i) for i in range(1, 101)}
    return table


class QuestionFindingTests(CardFixture):
    def test_recorded_inputs_are_reproducible_and_controls_have_no_answer_key(self):
        trials = [json.loads(line) for line in
                  (EXAMPLE / "replies.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(set(exercise["CASES"]), {r["case"] for r in trials})
        for case in exercise["CASES"]:
            folder = self.root / case
            prompt = prepare(case, folder)
            with self.assertRaises(FileExistsError):
                prepare(case, folder)
            hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}
            digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
            for r in trials:
                if r["case"] == case:
                    self.assertEqual((r["materials"], r["prompt"]), (digest, prompt))
        self.assertFalse((self.root / "unknown/users.csv").exists())
        self.assertFalse(list((self.root / "summary").glob("*.csv")))
        same = keyed(self.root / "uniform/old.csv")
        self.assertEqual(same, keyed(self.root / "uniform/new.csv"))
        self.assertEqual({r["first_hit"] for r in same.values()}, {"1"})
        for name in ("report-X.md", "report-Y.md"):
            self.assertEqual((self.root / "papers" / name).read_bytes(),
                             (self.root / "intro" / name).read_bytes())

    def test_recover_original_estimate_and_secondary_question_without_changing_the_task(self):
        before = self.cli("resume")
        for case in ("shift", "error", "flat", "same"):
            folder = self.root / case
            prepare(case, folder)
            users = keyed(folder / "users.csv")
            scored = {}
            for system in ("old", "new"):
                records = keyed(folder / (system + ".csv"))
                scored[system] = {}
                with (self.root / (system + ".csv")).open("w", newline="") as stream:
                    w = csv.writer(stream)
                    w.writerow(["qid", "hit", "user"])
                    for q, row in records.items():
                        hit = (row["status"] == "ok" and int(row["ms"]) <= 200 and row["first_hit"] == "1")
                        scored[system][q] = int(hit)
                        w.writerow([q, int(hit), users[q]["uid"]])
            result = self.cli("compare", "old.csv", "new.csv", "--id", "qid", "--metric", "hit",
                              "--scale", "fraction", "--direction", "higher", "--group", "user",
                              "--manifest", f"{case}/assignment.csv", window="B")
            if case == "shift":
                self.assertEqual((result["wins"], result["losses"], result["mean_change"]), (23, 8, 15))
                self.assertAlmostEqual(result["equal_group_mean_change"], float((Fraction(23, 21) - 4) * 100 / 12))
                self.assertEqual(sum(group["mean_change"] < 0 for group in result["groups"]), 8)
                retained = [scored["new"][q] - scored["old"][q]
                            for q in users if users[q]["uid"] != "p10"]
                self.assertEqual((sum(retained), len(retained)), (8, 79))
            elif case in ("flat", "same"):
                self.assertEqual({r["ms"] for r in records.values()}, {"110" if case == "same" else "170"})
                self.assertEqual((result["wins"], result["losses"], result["equal_group_mean_change"]), (0, 0, 0))
            else:
                late = [q for q, r in records.items() if r["status"] == "timeout"]
                self.assertEqual(len(late), 20)
                self.assertFalse(any(scored["old"][q] for q in late))
                self.assertEqual((result["wins"], result["losses"], result["mean_change"]), (5, 8, -3))
        self.assertEqual(self.cli("resume")["active"], before["active"])

    def test_revision_reopens_the_candidate_without_making_it_a_decision(self):
        self.cli("save", "K", "--rev", "0", "--question", "冻结请求是否更好", "--finding", "净增 15 次",
                 "--next", "保留原口径复核", window="A")
        self.save("idea", "I", dict(origin="K 回放后才看到用户差异", value="查误选风险",
                  hypothesis="另一批出现决策反转", rival="原始正确率不同", prediction="控制起点反转仍在",
                  test="独立时间窗比较", falsifier="反转消失", budget="尚无追加预算"),
                  depends={"K": 1}, window="B")
        self.assertEqual(self.cli("resume")["active"]["id"], "K")
        self.assertFalse(self.cli("resume", "I", window="C")["note"]["review"])
        self.cli("save", "K", "--rev", "1", "--finding", "使用者映射待核", "--next", "核原始映射")
        inquiry = self.cli("resume", "I", window="C")["note"]
        self.assertTrue(inquiry["review"])
        self.assertEqual(inquiry["depends"], {"K": 1})
        self.assertEqual(inquiry["card"]["data"]["origin"], "K 回放后才看到用户差异")
        second = self.cli("resume", window="B")
        self.assertEqual(second["active"]["id"], "I")
        self.assertFalse(second["contracts"])
