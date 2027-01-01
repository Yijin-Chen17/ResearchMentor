"""Verify the installed skill can be navigated and exercised without the development checkout."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class InstalledSkillTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve() / "课题"
        self.project.mkdir()
        skills = self.project.parent / "skills"
        subprocess.run([sys.executable, "-B", ROOT / "scripts/install_skill.py", "--skills-dir", skills],
                       cwd=self.project, capture_output=True, check=True, timeout=30)
        self.skill = skills / "research-mentor"

    def test_entry_reaches_all_guides_and_resolves_local_links_inside_installation(self):
        pending, visited = [self.skill / "SKILL.md"], set()
        while pending:
            page = pending.pop()
            if page in visited:
                continue
            visited.add(page)
            body = page.read_text(encoding="utf-8")
            for href in re.findall(r"\[[^\]]+\]\(([^)]+)\)", body):
                if "://" in href:
                    continue
                path, _, anchor = href.partition("#")
                target = (page.parent / path).resolve() if path else page
                self.assertTrue(target.is_relative_to(self.skill) and target.is_file(), (page, href))
                if target.suffix == ".md":
                    pending.append(target)
                    if anchor:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
                        self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings], href)
        self.assertFalse(set((self.skill / "references").rglob("*.md")) - visited)

    def test_replay_claim_correction_and_counterexample_in_separate_windows(self):
        def cli(*args, window="first", code=0):
            proc = subprocess.run([sys.executable, "-B", self.skill / "scripts/mentor.py",
                                   "--window", window, *args], cwd=self.project,
                                  capture_output=True, timeout=30)
            self.assertEqual(proc.returncode, code, proc.stderr)
            return json.loads(proc.stderr if code else proc.stdout)

        def compare(folder, method, code=0):
            return cli("compare", f"{folder}/baseline.csv", f"{folder}/{method}.csv",
                       "--id", "qid", "--metric", "hit", "--direction", "higher", "--scale", "fraction",
                       "--match", "split", "depth", "candidates", "truth", code=code, window=folder)

        self.assertFalse(cli("resume")["enabled"])
        self.assertFalse((self.project / ".research-mentor").exists())
        self.assertTrue(cli("start")["initialized"])
        pilot = self.skill / "scripts/pilot.py"
        for args in (["toy"], ["challenge", "--challenge"]):
            subprocess.run([sys.executable, "-B", pilot, *args], cwd=self.project, check=True, timeout=30)
        demo = compare("toy", "rerank")
        self.assertAlmostEqual(demo["baseline_mean"], 3/6)
        self.assertAlmostEqual(demo["candidate_mean"], 4/6)
        self.assertEqual([e["id"] for e in demo["regressed_examples"]], ["q2"])
        self.assertIn("depth", compare("toy", "deeper", code=1)["detail"])
        with (self.project / "toy/rerank.csv").open(encoding="utf-8") as f:
            miss = next(row for row in csv.DictReader(f) if row["qid"] == "q5")
        self.assertNotIn(miss["truth"], miss["candidates"])
        guarded = compare("toy", "guarded")
        self.assertAlmostEqual(guarded["candidate_mean"], 5/6)
        cli("save", "gate", "--rev", "0", "--question", "门控是否总能保护首位",
            "--finding", "仅在示范样例中没有退步", "--next", "构造反例",
            "--files", json.dumps(guarded["files"]))
        note = cli("resume", "gate", window="second")["note"]
        self.assertEqual(note["next_step"], "构造反例")
        challenge = compare("challenge", "guarded")
        self.assertEqual(challenge["mean_change"], -25)
        self.assertEqual(challenge["regressed_examples"][0]["id"], "q8")
        cli("save", "gate", "--rev", str(note["rev"]), "--finding", "q8 推翻普遍保护",
            "--next", "收缩论断", "--files", json.dumps({**note["files"], **challenge["files"]}),
            window="second")
        self.assertEqual(cli("resume", "gate")["note"]["finding"], "q8 推翻普遍保护")
        cli("off")
        self.assertFalse(cli("start", window="third")["enabled"])
