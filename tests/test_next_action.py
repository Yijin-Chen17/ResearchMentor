"""Recompute the A1.2 decision inputs, without scoring the prose of any reply."""
import csv
import hashlib
import json
import re
import shutil
import runpy
from fractions import Fraction
from pathlib import Path

from test_cards import CardFixture


EXAMPLE = Path(__file__).resolve().parents[1] / "docs/examples/next-action"
exercise = runpy.run_path(str(EXAMPLE / "prepare.py"))
prepare = exercise["prepare"]


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class NextActionTests(CardFixture):
    def test_replay_uses_the_original_materials_and_prompts(self):
        lines = (EXAMPLE / "first-replies.jsonl").read_text(encoding="utf-8").splitlines()
        replies = [json.loads(line) for line in lines]
        recorded = {reply["case"] for reply in replies}
        self.assertEqual(recorded, set(exercise["CASES"]))
        for case in recorded:
            folder = self.root / case
            prompt = prepare(case, folder)
            with self.assertRaises(FileExistsError):
                prepare(case, folder)
            hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}
            digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
            for reply in replies:
                if reply["case"] == case:
                    self.assertEqual((reply["prompt"], reply["materials"]), (prompt, digest))

    def test_observed_contrast_survives_service_evidence_and_window_switch(self):
        for case, window in [("b", "one"), ("e", "two"), ("f", "one")]:
            folder = self.root / case
            prepare(case, folder)
            self.cli("resume", window=window)
            for arm in ("old", "new"):
                events = rows(folder / (arm + ".csv"))
                self.assertTrue(all(r["status"] in ("ok", "timeout") for r in events))
                hits = {int(r["qid"]) for r in events if r["status"] == "ok"
                        and int(r["ms"]) <= 200 and r["first_hit"] == "1"}
                if arm == "new":
                    late = {int(r["qid"]) for r in events if r["status"] == "timeout"}
                    self.assertEqual(late, set(range(81, 101)))
                    self.assertEqual(len(hits), 72)
                else:
                    self.assertEqual(len(hits), 75)
                scored = ["qid,hit"] + [f"{r['qid']},{int(int(r['qid']) in hits)}" for r in events]
                (self.root / f"{arm}.csv").write_text("\n".join(scored))
            report = self.cli("compare", "old.csv", "new.csv", "--id", "qid", "--metric", "hit",
                              "--scale", "fraction", "--direction", "higher",
                              "--manifest", f"{case}/assignment.csv", window=window)
            self.assertEqual(report["mean_change"], -3)
            if case == "f":
                cache = (folder / "cache.md").read_text(encoding="utf-8")
                ids = cache.split("ID 为 ")[1].split("。")[0]
                eligible = set(map(int, re.findall(r"\d+", ids)))
                self.assertEqual(len(hits | (late & eligible)), 74)

    def test_same_apparent_gain_but_only_one_verified_comparison(self):
        for case in ("x", "y", "z"):
            folder = self.root / case
            prepare(case, folder)
            jobs = rows(folder / "job-log.csv")
            self.assertEqual({j["requested"] for j in jobs}, {"J9"})
            dispatch = (folder / "dispatch.md").read_text()
            actual = dict(re.findall(r"\| (P\d+) \| K3 \| (J\d+) \|", dispatch))
            self.assertEqual(all(actual[j["job"]] == "J9" for j in jobs), case != "y")
            records = rows(folder / "table2.csv")
            self.assertEqual(len(records), 8)
            pending = [(r["drawing"], j["job"]) for r in records for j in jobs
                       if r[f"{j['job']}_geometry"] != "ok"]
            self.assertEqual(pending, [("G04", "P42")] if case == "z" else [])
            b, q = ([int(r[key + "_mm"]) for r in records] for key in ("P41", "P42"))
            self.assertEqual(1 - Fraction(sum(q), sum(b)), Fraction(1, 8))
            self.assertEqual(max(Fraction(y, x) for x, y in zip(b, q)), Fraction(103, 100))

    def test_revisit_old_recommendation_without_moving_either_bookmark(self):
        folder = self.root / "study"
        prepare("b", folder)

        def inputs():
            names = [f"study/{path.name}" for path in sorted(folder.iterdir())]
            return json.dumps(self.cli("fingerprint", *names)["files"])

        self.cli("save", "K", "--rev", "0", "--question", "K 批固定负载的限时命中，R 值得继续吗",
                 "--finding", "旧系统 75/100，新系统 72/100，后端状况未知。导师建议预留 2 小时对照，未获授权。",
                 "--next", "考虑是否补受控回放", "--files", inputs())
        self.cli("save", "L", "--rev", "0", "--question", "查文献", "--finding", "暂无原文",
                 "--next", "查方法与对照")
        prepare("switch", self.root / "later")
        for name in ("service.log", "cache.md"):
            shutil.copyfile(self.root / "later" / name, folder / name)
        self.cli("save", "K", "--rev", "1", "--finding", "已补充两份归档原件，未追加实验。",
                 "--files", inputs(), window="B")
        db = self.root / ".research-mentor/memory.sqlite3"
        before = db.read_bytes()
        view = self.cli("history", "K", "1", "--changes", window="C")["changes"]
        self.assertEqual(view["previous"]["rev"], 1)
        self.assertEqual(view["current"]["point"]["rev"], 2)
        self.assertCountEqual(view["edits"]["record"],
                              ["finding", "files.study/cache.md", "files.study/service.log"])
        for window, stack in (("A", ["K", "L"]), ("B", ["K"]), ("C", [])):
            self.assertEqual(self.cli("resume", window=window)["stack"], stack)
        self.assertEqual(before, db.read_bytes())
