"""Synthetic cases. Each test creates its own disposable project."""

import json
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

from memory import Conflict, Notebook, fingerprint


class MemoryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.a = Notebook(self.root)
        self.b = Notebook(self.root)
        self.run = dict(question="重排本身有收益吗？", finding="候选数也变了，无法归因。",
                        next_step="补 50 个候选、不重排的对照。")
        self.draft = dict(question="摘要怎么写？", finding="只描述系统差异。",
                          next_step="等同预算结果，再改摘要第二句。")

    def test_fresh_process_can_resume_after_switching_topics(self):
        self.a.save("experiment", 0, **self.run, state="waiting")
        self.b.save("abstract", 0, **self.draft, depends={"experiment": 1})
        result = subprocess.check_output([
            sys.executable, "-B", "-c",
            "import json,sys; from memory import Notebook; "
            "print(json.dumps(Notebook(sys.argv[1]).resume('experiment')))",
            str(self.root)
        ], cwd=Path(__file__).parent)
        self.assertEqual(json.loads(result)["next_step"], self.run["next_step"])
        self.assertEqual({n["id"] for n in self.a.resume()}, {"abstract", "experiment"})

    def test_version_change_reopens_only_affected_outputs(self):
        self.a.save("run", 0, **self.run)
        self.a.save("claim", 0, **self.draft, depends={"run": 1})
        self.a.save("abstract", 0, **self.draft, depends={"claim": 1}, state="closed")
        self.a.save("unrelated", 0, **self.draft, state="closed")
        self.b.save("run", 1, **{**self.run, "finding": "补对照后未见稳定增益。"})
        self.assertEqual(self.a.resume("claim")["review"], ["run: v1 -> v2"])
        self.assertTrue(self.a.resume("abstract")["review"])
        self.assertEqual({n["id"] for n in self.a.resume()}, {"run", "claim", "abstract"})
        self.assertEqual(self.a.history_at("run", 1)["finding"], self.run["finding"])
        with self.assertRaises(Conflict):
            self.a.save("intro", 0, **self.draft, depends={"claim": 1})
        self.a.save("claim", 1, **self.draft, depends={"run": 2})
        self.assertTrue(self.b.resume("abstract")["review"])
        self.b.save("abstract", 1, **self.draft, depends={"claim": 2})
        self.assertEqual(self.a.resume("abstract")["review"], [])

    def test_interleaved_writing_search_and_experiment(self):
        self.a.save("E1", 0, **self.run, state="waiting")
        self.b.save("intro", 0, question="引言第二段的效果主张",
                    finding="目前两组预算不同。", next_step="回到第二段的第二句。",
                    depends={"E1": 1}, state="parked")
        self.b.save("L1", 0, question="是否首次使用这一机制？",
                    finding="只看到摘要。", next_step="核对论文方法部分。", state="waiting")
        c = Notebook(self.root)
        self.assertEqual(c.resume("E1")["state"], "waiting")
        c.save("E1", 1, question=self.run["question"], finding="增益不稳定。",
               next_step="检查逐查询差异。")
        self.assertTrue(c.resume("intro")["review"])
        self.assertEqual(c.resume("intro")["next_step"], "回到第二段的第二句。")
        self.assertEqual(c.resume("L1")["review"], [])
        self.assertEqual(c.resume("L1")["finding"], "只看到摘要。")
        with self.assertRaises(Conflict):
            self.b.save("intro", 1, **self.draft, depends={"E1": 1})
        self.assertEqual(c.resume("intro")["rev"], 1)

    def test_file_changes_before_and_after_save(self):
        path = self.root / "scores.csv"
        path.write_text("0.7")
        files = {path.name: fingerprint(self.root, path.name)}
        self.a.save("x", 0, **self.run, files=files)
        path.write_text("0.1")
        self.assertEqual(self.b.resume("x")["review"], ["scores.csv: changed"])
        with self.assertRaises(Conflict):
            self.b.save("x", 1, **self.run, files=files)
        path.unlink()
        self.assertEqual(self.a.resume("x")["review"], ["scores.csv: unavailable"])

    def test_concurrent_writers_never_silently_overwrite(self):
        self.a.save("x", 0, **self.run)
        barrier = Barrier(2)

        def update(book, content):
            barrier.wait(timeout=5)
            try:
                return book.save("x", 1, **content)
            except Conflict:
                return "conflict"

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(update, [self.a, self.b], [self.run, self.draft]))
        self.assertCountEqual(results, [2, "conflict"])
        self.assertEqual(self.a.resume("x")["rev"], 2)

    def test_other_project_and_unknown_notes(self):
        self.a.save("x", 0, **self.run)
        with TemporaryDirectory() as other:
            self.assertEqual(Notebook(other).resume(), [])
            with self.assertRaises(KeyError):
                Notebook(other).resume("x")
            (self.root / "external").symlink_to(self.a.path)
            with self.assertRaises(ValueError):
                fingerprint(self.root, "external")
            with self.assertRaises(ValueError):
                fingerprint(self.root, str(Path(other) / ".research-mentor/prototype.sqlite3"))


if __name__ == "__main__":
    unittest.main()
