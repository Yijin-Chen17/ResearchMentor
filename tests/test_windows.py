"""Exercise Windows interoperability without accessing an installed skill or real project."""
import json
import os
from pathlib import Path, PureWindowsPath
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "research-mentor/scripts/mentor.py"
sys.path.insert(0, str(CLI.parent))
import memory
from workspace_paths import internal_path, project_relative


class WindowsCompatibilityTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "实验 #1 中文"
        self.root.mkdir()
        self.cli = CLI

    def call(self, *args, stdin=b"", encoding="cp1252", code=0, window="A"):
        proc = subprocess.run([sys.executable, "-B", self.cli, "--window", window, *args],
                              cwd=self.root, input=stdin, capture_output=True, timeout=30,
                              env=dict(os.environ, PYTHONIOENCODING=encoding, PYTHONUTF8="0"))
        self.assertEqual(proc.returncode, code, proc.stderr)
        return json.loads((proc.stderr if code else proc.stdout).decode("utf-8"))

    def test_installed_copy_and_piped_json_across_windows(self):
        skills = self.base / "用户 profile" / ".agents" / "skills"
        install = [sys.executable, "-B", ROOT / "scripts/install_skill.py", "--skills-dir", skills]
        subprocess.run(install, cwd=self.base, check=True, capture_output=True)
        self.cli = skills / "research-mentor/scripts/mentor.py"
        self.assertFalse(self.cli.parent.parent.is_symlink())
        self.assertTrue((self.cli.parent.parent / "SKILL.md").is_file())
        self.assertNotEqual(subprocess.run(install, cwd=self.base, capture_output=True).returncode, 0)
        self.assertTrue(self.call("start")["initialized"])
        source = "实验 1.csv"
        (self.root / source).write_bytes("编号,结果\r\n1,0.75\r\n".encode("utf-8-sig"))
        files = self.call("fingerprint", source)["files"]
        intent = {"origin": "researcher", "at": "会议📊", "subject": "比较两个模型"}
        body = json.dumps(dict(files=files, intent=intent), ensure_ascii=False).encode("utf-8-sig")
        self.call("save", "A", "--rev", "0", "--question", "结论？", "--finding", "Δ 结果 📊",
                  "--next", "复查", "--json-stdin", stdin=body)
        note = self.call("resume", "A", encoding="gbk", window="B")["note"]
        self.assertEqual(note["finding"], "Δ 结果 📊")
        self.assertEqual(note["intent"]["at"], "会议📊")
        self.assertEqual(note["files"], files)
        self.assertEqual(self.call("scan-table", source, "--number", "结果")["rows"], 1)
        self.call("save", "A", "--rev", "1", "--files", "{}", "--json-stdin", stdin=body, code=1)
        self.call("save", "A", "--rev", "1", "--json-stdin", stdin=b'{"rev": 0}', code=1)
        self.assertEqual(self.call("resume", "A")["note"]["rev"], 1)

    def test_git_checkout_line_endings_do_not_break_activation(self):
        entry = self.root / "AGENTS.override.md"
        prior = "# 团队\r\n保留正文".encode("utf-8-sig")
        entry.write_bytes(prior)
        self.call("start")
        self.assertNotIn(b"\n", entry.read_bytes().replace(b"\r\n", b""))
        for end in (b"\n", b"\r\n"):
            converted = entry.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", end)
            entry.write_bytes(converted)
            self.assertNotIn("warning", self.call("status"))
            self.assertTrue(self.call("on")["enabled"])
            self.assertEqual(entry.read_bytes(), converted)
            self.assertNotIn("warning", self.call("off"))
            self.assertEqual(entry.read_bytes(), prior.replace(b"\r\n", end))
            self.assertFalse(self.call("start")["enabled"])
            self.call("on")
        self.assertTrue(self.call("resume", window="B")["enabled"])

    def test_mixed_block_removal_preserves_user_bytes_and_detects_edits(self):
        entry = self.root / "AGENTS.md"
        self.call("start")
        block = entry.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n", 4)
        entry.write_bytes(b"before\r\n" + block + b"after\n")
        self.assertNotIn("warning", self.call("off"))
        self.assertEqual(entry.read_bytes(), b"before\r\nafter\n")
        self.call("on")
        edited = entry.read_bytes().replace(b"Skip unrelated", b"Edited")
        entry.write_bytes(edited)
        self.assertIn("warning", self.call("off"))
        self.assertEqual(entry.read_bytes(), edited)

    def test_drive_relative_and_reserved_windows_paths(self):
        for name in ("C:logs", "C:/logs", "/logs", r"\logs", r"\\host\share\test",
                     "data:stream", "NUL.txt", "trailing."):
            self.assertFalse(project_relative(PureWindowsPath(name)), name)
        self.assertTrue(project_relative(PureWindowsPath(r"数据\a b.csv")))
        for name in (".GIT/config", ".Research-Mentor/memory.sqlite3"):
            self.assertTrue(internal_path(PureWindowsPath(name)))

    def test_windows_publication_does_not_require_hardlinks_or_replace_a_competing_file(self):
        folder = self.root / ".research-mentor"
        ignore = folder / ".gitignore"

        def competing_writer(source, target):
            self.assertEqual(source.read_bytes(), b"*\n")
            target.write_bytes(b"*.log\n")
            raise FileExistsError

        with patch.object(memory, "os", SimpleNamespace(name="nt")), \
                patch.object(Path, "hardlink_to", side_effect=AssertionError):
            with patch.object(Path, "rename", competing_writer):
                with self.assertRaisesRegex(ValueError, "gitignore"):
                    memory.Notebook(self.root, create=True)
            self.assertEqual(ignore.read_bytes(), b"*.log\n")
            self.assertEqual(list(folder.iterdir()), [ignore])
            ignore.unlink()
            memory.Notebook(self.root, create=True)
            self.assertEqual(ignore.read_bytes(), b"*\n")

    @unittest.skipUnless(os.name == "nt", "Requires Windows directory junctions")
    def test_junctions_do_not_redirect_memory_or_inventory(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "sample.csv").touch()
        for name in (".research-mentor", "linked"):
            junction = self.root / name
            subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", name, r"..\outside"],
                           cwd=self.root, check=True, capture_output=True)
            try:
                if name == ".research-mentor":
                    self.call("start", code=1)
                    self.assertFalse((outside / "memory.sqlite3").exists())
                else:
                    self.call("start")
                    self.assertFalse(self.call("resume", "--materials", name)["materials"]["items"])
                    self.call("fingerprint", r"linked\sample.csv", code=1)
            finally:
                junction.rmdir()

    @unittest.skipUnless(os.name == "nt", "Requires native PowerShell")
    def test_powershell_unicode_and_json(self):
        self.call("start")
        shells = [name for name in ("powershell.exe", "pwsh.exe") if shutil.which(name)]
        if not shells:
            self.skipTest("No PowerShell executable available")
        script = """
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
@{intent=@{origin='researcher';at='会议📊';subject='样本'}} | ConvertTo-Json -Compress |
    & $env:MENTOR_PYTHON -B $env:MENTOR_CLI save $env:MENTOR_ID --rev 0 --question '样本' --finding '分层' --next '查证' --json-stdin
exit $LASTEXITCODE
"""
        for executable in shells:
            with self.subTest(executable=executable):
                key = Path(executable).stem
                proc = subprocess.run([executable, "-NoProfile", "-NonInteractive", "-Command", script],
                                      env=dict(os.environ, MENTOR_PYTHON=sys.executable, MENTOR_CLI=str(CLI),
                                               MENTOR_ID=key),
                                      cwd=self.root, capture_output=True, timeout=30)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                note = self.call("resume", key)["note"]
                self.assertEqual(note["intent"]["at"], "会议📊")
