"""Exercise the installed shape using independent CLI processes and disposable roots."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

SKILL = Path(__file__).resolve().parents[1] / "research-mentor"
CLI = SKILL / "scripts/mentor.py"
sys.path.insert(0, str(CLI.parent))
from memory import Notebook


class MentorTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve()
        self.root = self.base / "研究 project"
        self.child = self.root / "paper"
        self.child.mkdir(parents=True)
        self.agents = self.root / "AGENTS.md"
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def run_cli(self, *args, window="A", cwd=None, code=0):
        env = dict(os.environ, CODEX_THREAD_ID=window, CODEX_SESSION_ID="")
        p = subprocess.run([sys.executable, "-B", CLI, *args], env=env, cwd=cwd or self.root,
                           capture_output=True, text=True, timeout=15)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return json.loads(p.stderr if code else p.stdout)

    def create(self, key, *args, window="A"):
        return self.run_cli("save", key, "--rev", "0", "--question", "问题 " + key,
                            "--finding", "未核实", "--next", "下一步 " + key, *args, window=window)

    def test_first_invocation_persists_without_changing_read_only_resume(self):
        for cmd in ("status", "resume"):
            self.assertFalse(self.run_cli(cmd, cwd=self.child)["enabled"])
        self.assertFalse((self.root / ".research-mentor").exists())
        self.assertFalse(self.agents.exists())
        first = self.run_cli("start", cwd=self.child)
        self.assertTrue(first["initialized"])
        self.assertTrue(first["enabled"])
        self.assertEqual(first["root"], str(self.root))
        self.assertEqual(first["entry"], "AGENTS.md")
        self.assertIn("options", first)
        self.create("批次K")
        self.assertEqual(self.run_cli("resume", window="B")["active"]["id"], "批次K")
        again = self.run_cli("start", window="C")
        self.assertFalse(again["initialized"])
        self.assertEqual(again["active"]["id"], "批次K")
        self.assertEqual(self.agents.read_bytes().count(b"research-mentor:begin"), 1)
        self.assertFalse(self.run_cli("status", cwd=self.base)["enabled"])

    def test_start_respects_existing_off_and_keeps_history_until_explicit_on(self):
        self.run_cli("on")
        self.create("X")
        self.run_cli("off", window="B")
        result = self.run_cli("start", cwd=self.child)
        self.assertFalse(result["initialized"])
        self.assertFalse(result["enabled"])
        self.assertNotIn("options", result)
        self.assertFalse(self.agents.exists())
        self.run_cli("on")
        self.assertEqual(self.run_cli("resume", "X")["note"]["rev"], 1)

    def test_concurrent_first_calls_share_one_activation(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            replies = list(pool.map(lambda w: self.run_cli("start", window=w), "ABCD"))
        self.assertEqual(sum(r["initialized"] for r in replies), 1)
        self.assertTrue(all(r["enabled"] and "options" in r for r in replies))
        self.assertEqual(self.agents.read_bytes().count(b"research-mentor:begin"), 1)
        self.assertEqual((self.root / ".research-mentor/.gitignore").read_bytes(), b"*\n")

    def test_start_keeps_user_ignore_rules_and_does_not_expose_a_notebook(self):
        folder = self.root / ".research-mentor"
        folder.mkdir()
        ignore = folder / ".gitignore"
        ignore.write_text("*.tmp\n")
        self.run_cli("start", code=1)
        self.assertEqual(ignore.read_text(), "*.tmp\n")
        self.assertFalse((folder / "memory.sqlite3").exists())
        self.assertFalse(self.agents.exists())

    def test_start_rejects_ambiguous_instructions_and_warns_on_shadowing(self):
        self.agents.write_text("<!-- research-mentor:begin -->")
        self.run_cli("start", code=1)
        self.assertFalse((self.root / ".research-mentor").exists())
        self.agents.write_text("Team rules")
        self.run_cli("start")
        other = self.root / "AGENTS.override.md"
        other.write_text("Local rules")
        self.assertIn("warning", self.run_cli("start"))
        self.assertEqual(other.read_text(), "Local rules")

    def test_idempotent_activation_preserves_other_instructions_and_no_git_memory(self):
        prior = "# 团队规则\r\n保留无末尾换行".encode()
        self.agents.write_bytes(prior)
        self.assertFalse(self.run_cli("resume")["enabled"])
        self.assertFalse((self.root / ".research-mentor").exists())
        self.run_cli("on", cwd=self.child)
        self.run_cli("on")
        self.assertEqual(self.agents.read_bytes().count(b"research-mentor:begin"), 1)
        self.create("A")
        changed = subprocess.check_output(["git", "status", "--short", "-uall"], cwd=self.root)
        self.assertNotIn(b".research-mentor", changed)
        self.run_cli("off", window="B")
        self.assertEqual(self.agents.read_bytes(), prior)
        self.assertNotIn("options", self.run_cli("resume"))
        self.run_cli("save", "A", "--rev", "1", "--next", "forbidden", code=1)
        self.run_cli("on")
        self.assertEqual(self.run_cli("resume", "A")["note"]["rev"], 1)

    def test_off_removes_generated_entry_or_preserves_appended_user_text(self):
        self.run_cli("on")
        self.run_cli("off")
        self.assertFalse(self.agents.exists())
        self.run_cli("on")
        with self.agents.open("a") as f:
            f.write("# Added by user\n")
        self.run_cli("off")
        self.assertEqual(self.agents.read_text(), "# Added by user\n")

    def test_override_and_nested_git_boundary(self):
        other = self.root / "AGENTS.override.md"
        other.write_text("Local rules")
        self.run_cli("on")
        self.assertFalse(self.agents.exists())
        self.assertIn("research-mentor:begin", other.read_text())
        subprocess.run(["git", "init", "-q"], cwd=self.child, check=True)
        self.assertFalse(self.run_cli("resume", cwd=self.child)["enabled"])
        self.run_cli("off")
        self.assertEqual(other.read_text(), "Local rules")

    def test_separate_windows_nested_switch_back_and_fresh_session(self):
        self.run_cli("on")
        self.create("实验", "--state", "waiting", "--location", "logs/73")
        self.create("引言", window="B")
        self.create("查新", window="B")
        self.assertEqual(self.run_cli("resume")["active"]["id"], "实验")
        self.assertEqual(self.run_cli("resume", window="B")["stack"], ["引言", "查新"])
        fresh = self.run_cli("resume", window="C", cwd=self.child)
        self.assertIsNone(fresh["active"])
        self.assertEqual(len(fresh["options"]), 3)
        self.assertEqual(self.run_cli("trails", window="C")["trails"], [["引言", "查新"]])
        self.assertEqual(self.run_cli("focus", "实验", window="C")["note"]["location"], "logs/73")
        self.run_cli("focus", "实验", window="B")
        self.assertEqual(self.run_cli("back", window="B")["note"]["id"], "查新")
        self.assertEqual(self.run_cli("back", window="B")["note"]["id"], "引言")
        self.run_cli("back", window="B", code=1)
        self.assertEqual(self.run_cli("resume", window="C")["active"]["id"], "实验")

    def test_no_window_fallback_no_shared_focus_and_profile(self):
        self.run_cli("on")
        self.create("goal", "--kind", "profile")
        self.create("E1")
        self.create("E2", "--background")
        self.assertEqual(self.run_cli("resume")["stack"], ["E1"])
        fresh = self.run_cli("resume", window="")
        self.assertFalse(fresh["window_bound"])
        self.assertIsNone(fresh["active"])
        self.assertEqual(fresh["profiles"][0]["id"], "goal")
        self.run_cli("focus", "E1", window="", code=1)
        self.assertEqual(self.run_cli("--window", "Z", "focus", "E2", window="")["stack"], ["E2"])

    def test_non_git_project_and_explicit_subproject_are_isolated(self):
        plain = self.base / "plain"
        nested = plain / "sub"
        nested.mkdir(parents=True)
        self.run_cli("on", cwd=plain)
        self.run_cli("save", "A", "--rev", "0", "--question", "parent",
                     "--finding", "f", "--next", "n", cwd=plain)
        self.assertEqual(self.run_cli("resume", cwd=nested)["active"]["id"], "A")
        self.run_cli("--root", str(nested), "on")
        self.assertEqual(self.run_cli("resume", cwd=nested)["options"], [])
        self.run_cli("resume", "A", code=1, cwd=nested)
        self.assertFalse(self.run_cli("status")["enabled"])

    def test_closed_and_parked_tasks_can_be_reopened(self):
        self.run_cli("on")
        self.create("X", "--location", "draft.md#methods")
        self.run_cli("save", "X", "--rev", "1", "--state", "closed")
        self.assertFalse(self.run_cli("resume", window="B")["options"])
        self.assertEqual(self.run_cli("search", "methods")["matches"][0]["rev"], 2)
        self.run_cli("save", "X", "--rev", "2", "--state", "parked", window="B")
        self.run_cli("save", "X", "--rev", "3", "--state", "open")
        self.assertEqual(self.run_cli("resume", window="C")["active"]["location"], "draft.md#methods")

    def test_invalid_update_and_unknown_dependency_roll_back(self):
        self.run_cli("on")
        self.create("D", "--kind", "decision")
        self.run_cli("focus", "D", code=1)
        self.run_cli("save", "D", "--rev", "1", "--kind", "task", code=1)
        self.run_cli("save", "D", "--rev", "1", "--depends", '{"missing":1}', code=1)
        self.assertEqual(self.run_cli("resume", "D")["note"]["rev"], 1)
        self.assertEqual(self.run_cli("resume")["stack"], [])

    def test_dependency_review_changes_only_for_material_edits(self):
        self.run_cli("on")
        self.create("E")
        self.create("C", "--kind", "decision", "--depends", '{"E":1}')
        self.create("P", "--state", "closed", "--depends", '{"C":1}')
        self.run_cli("save", "E", "--rev", "1", "--next", "追加检查", "--state", "waiting")
        self.assertFalse(self.run_cli("resume", "P")["note"]["review"])
        self.run_cli("save", "E", "--rev", "2", "--finding", "比较不公平")
        self.assertTrue(self.run_cli("resume", "P")["note"]["review"])
        self.assertIn("P", [n["id"] for n in self.run_cli("resume")["options"]])
        self.assertEqual(self.run_cli("history", "E", "1")["historical"]["finding"], "未核实")
        self.run_cli("save", "P", "--rev", "1", "--finding", "错误", code=3)
        self.run_cli("save", "C", "--rev", "1", "--depends", '{"E":3}')
        self.run_cli("save", "P", "--rev", "1", "--depends", '{"C":2}')
        self.assertFalse(self.run_cli("resume", "P")["note"]["review"])
        self.run_cli("save", "E", "--rev", "3", "--depends", '{"P":2}', code=1)
        self.assertEqual(self.run_cli("search", "公平")["matches"][0]["id"], "E")

    def test_files_changed_and_missing(self):
        self.run_cli("on")
        path = self.root / "结果.csv"
        path.write_text("0.7")
        files = self.run_cli("fingerprint", path.name)["files"]
        self.create("R", "--files", json.dumps(files))
        path.write_text("0.1")
        self.assertEqual(self.run_cli("resume")["active"]["review"], ["结果.csv: changed"])
        self.run_cli("save", "R", "--rev", "1", "--finding", "verified", code=3)
        path.unlink()
        self.assertEqual(self.run_cli("resume")["active"]["review"], ["结果.csv: unavailable"])

    def test_competing_processes_only_one_wins(self):
        self.run_cli("on")
        self.create("R")
        def edit(name):
            return subprocess.run([sys.executable, "-B", CLI, "--window", name, "save", "R",
                                   "--rev", "1", "--finding", name], capture_output=True,
                                  cwd=self.root, timeout=10).returncode
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(edit, ["x", "y"]), [0, 3])
        self.assertEqual(self.run_cli("resume", "R")["note"]["rev"], 2)

    def test_preexisting_handle_cannot_write_after_disable(self):
        self.run_cli("on")
        book = Notebook(self.root, window="old")
        self.run_cli("off")
        with self.assertRaisesRegex(ValueError, "off"):
            book.save("E", 0, question="q", finding="f", next_step="n")

    def test_linked_paths_and_modified_marker(self):
        other = self.base / "other.md"
        other.write_text("private")
        self.agents.symlink_to(other)
        self.run_cli("on", code=1)
        self.assertEqual(other.read_text(), "private")
        self.agents.unlink()
        self.run_cli("on")
        (self.root / "bad").symlink_to(other)
        self.run_cli("fingerprint", "bad", code=1)
        self.agents.write_text(self.agents.read_text().replace("Skip unrelated", "Edited"))
        self.run_cli("on", code=1)
        self.assertIn("warning", self.run_cli("off"))
        self.assertIn("Edited", self.agents.read_text())

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI unavailable")
    def test_codex_prompt_in_fresh_process(self):
        skills = self.root / ".agents/skills"
        skills.mkdir(parents=True)
        (skills / SKILL.name).symlink_to(SKILL, target_is_directory=True)
        home = self.base / "codex-home"
        home.mkdir()

        def render():
            return subprocess.check_output(["codex", "debug", "prompt-input", "继续"],
                                           cwd=self.child, env=dict(os.environ, CODEX_HOME=str(home)),
                                           stderr=subprocess.PIPE, text=True, timeout=30)
        self.assertNotIn("research-mentor:begin", render())
        self.run_cli("start")
        prompt = render()
        self.assertIn("research-mentor/SKILL.md", prompt)
        self.assertEqual(prompt.count("research-mentor:begin"), 1)
        self.run_cli("off")
        self.assertNotIn("research-mentor:begin", render())


if __name__ == "__main__":
    unittest.main()
