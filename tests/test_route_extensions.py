"""Rehearse a fourth, test-only research route in a disposable installation."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]

# Use the same goal field and exact label as theory, with a different meaning.
EXAMPLE = '''
TITLES = {"practice_example": "样本回查"}
FIELDS = {"practice_example": {"sample": "样本", "goal": "核查方式"}}
TABLES = {"practice_example": {}}
CODES = {"goal": ("exact", "manual")}
LABELS = {"exact": "逐项核对", "manual": "人工核对"}
ANCHORS = {"practice_example": ("sample",)}


def validate_route(note, old, key, graph, read):
    if note["card"]["data"]["sample"] == "?":
        raise ValueError("No sample")


def inspect_route(key, graph, read, root, predictions, split):
    data = graph.notes[key]["card"]["data"]
    if data["sample"] == "broken":
        return dict(next="pass", blockers=[], review=[])
    return dict(next="revisit_sample", blockers=["need_record"], sample=data["sample"])
'''


class ExtensionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.project = root / "课题"
        self.project.mkdir()
        subprocess.run([sys.executable, "-B", ROOT / "scripts/install_skill.py",
                        "--skills-dir", root / "skills"], check=True, capture_output=True, timeout=30)
        self.scripts = root / "skills/research-mentor/scripts"

    def register_example(self):
        (self.scripts / "practice_fixture.py").write_text(EXAMPLE, encoding="utf-8")
        router = self.scripts / "routes.py"
        text = router.read_text(encoding="utf-8")
        marker = "OWNERS = _registry(EXTENSIONS)"
        self.assertIn(marker, text)
        router.write_text(text.replace(marker, "import practice_fixture\nEXTENSIONS += (practice_fixture,)\n"
                                       + marker), encoding="utf-8")

    def cli(self, *args, code=0, body=None, window="A"):
        result = subprocess.run([sys.executable, "-B", self.scripts / "mentor.py", "--window", window, *args],
                                input=json.dumps(body).encode(), cwd=self.project, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, code, result.stderr)
        if args[0] == "report" and not code:
            return result.stdout.decode()
        return json.loads(result.stderr if code else result.stdout)

    def test_existing_project_then_add_route_and_return_across_windows(self):
        self.assertTrue(self.cli("start")["initialized"])
        original = self.cli("schema", "theory")
        self.cli("save", "draft", "--rev", "0", "--question", "能否写", "--finding", "待核", "--next", "改摘要")
        self.register_example()
        self.assertEqual(original, self.cli("schema", "theory"))
        self.assertEqual(self.cli("schema", "practice_example")["data"]["goal"], "exact | manual")
        path = self.project / "table.csv"
        path.write_text("sample\nG\n", encoding="utf-8")
        files = self.cli("fingerprint", path.name)["files"]

        def save(sample, rev, code=0, **fields):
            body = dict(question="核哪个对象", finding="测试记录", next_step="回到记录",
                        data=dict(sample=sample, goal="manual"), files=files, **fields)
            return self.cli("card", "practice_example", "Q", "--rev", str(rev), body=body,
                            code=code, window="B" if rev else "A")

        self.assertIn("No sample", save("?", 0, code=1)["detail"])
        save("G", 0)
        self.assertIn("人工核对", self.cli("report", "Q"))
        self.assertEqual(self.cli("resume", window="B")["routes"][0]["next"], "revisit_sample")
        self.assertEqual(self.cli("route", "Q", window="B")["sample"], "G")
        self.assertEqual(self.cli("audit", "Q")["routes"][0]["blockers"], 1)
        self.assertEqual(self.cli("resume")["stack"], ["draft", "Q"])
        self.assertIn("reason", save("H", 1, code=1)["detail"])
        save("H", 1, reason="换待查样本")
        self.assertEqual(self.cli("route", "Q")["rev"], 2)
        self.assertEqual(self.cli("history", "Q", "1")["historical"]["card"]["data"]["sample"], "G")
        path.write_text("new", encoding="utf-8")
        stale = self.cli("route", "Q")
        self.assertEqual(stale["next"], "recheck_sources")
        self.assertNotIn("sample", stale)
        self.assertEqual(self.cli("back")["note"]["id"], "draft")
        self.cli("off")
        self.assertIn("off", self.cli("route", "Q", code=1)["detail"])

    def test_invalid_view_cannot_override_version_checks(self):
        self.register_example()
        self.cli("start")
        body = dict(question="核查", finding="未定", next_step="test",
                    data=dict(sample="broken", goal="exact"))
        self.cli("card", "practice_example", "Q", "--rev", "0", body=body)
        self.assertIn("Invalid route view", self.cli("route", "Q", code=1)["detail"])
        self.assertEqual(self.cli("resume")["routes"][0]["next"], "check_format")

    def test_reject_duplicate_types_missing_handlers_and_bad_protocol_fields(self):
        self.register_example()
        fixture = self.scripts / "practice_fixture.py"
        for broken, message in [
            (EXAMPLE.replace("practice_example", "theory"), "Duplicate route type"),
            (EXAMPLE.replace("practice_example", "plan"), "Duplicate card types"),
            (EXAMPLE.replace("def validate_route", "def other"), "Missing route handlers"),
            (EXAMPLE.replace('("sample",)', '("absent",)'), "Unknown protocol field"),
            (EXAMPLE.replace('"sample"', '"numbers"'), "Reserved or ambiguous route fields"),
            (EXAMPLE.replace('"manual": "人工核对"', '"absent": "不存在"'), "Missing route labels"),
        ]:
            with self.subTest(message=message):
                fixture.write_text(broken, encoding="utf-8")
                result = subprocess.run([sys.executable, "-B", self.scripts / "mentor.py", "start"],
                                        cwd=self.project, capture_output=True, timeout=30)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr.decode())
                self.assertFalse((self.project / ".research-mentor").exists())
