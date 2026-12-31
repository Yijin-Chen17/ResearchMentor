"""Exercise real CLI windows and synthetic proposal reviews without creating projects."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import runpy
import sqlite3
import subprocess
import sys

from test_cards import CardFixture, CLI
from test_panel import AUTHOR, reply

EX = runpy.run_path(str(CLI.parents[2] / "docs/examples/proposal/prepare.py"))
PLAN, DISCUSS, CHECK, YES = (EX[k] for k in ("PLAN", "DISCUSSION", "RECHECK", "YES"))
STOP = dict(source="user_turn", at="回复五", quote="不再投入")


class ProposalTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.source = self.root / "notes.md"
        self.source.write_text("表一只比较固定阈值")
        for name, key, kind, depends, data in EX["RECORDS"]:
            files = self.cli("fingerprint", "notes.md")["files"] if key == "P" else {}
            self.save(name, key, data, kind=kind, files=files, depends=depends)

    def step(self, rev, action, row, code=0, window="A"):
        return self.cli("proposal", "I", action, "--rev", str(rev), payload=row, window=window, code=code)

    def ready(self):
        self.step(0, "open", PLAN)
        self.step(1, "discuss", DISCUSS, window="B")
        return self.step(2, "recheck", CHECK, window="C")

    def test_read_only_old_database_order_and_ownership(self):
        def exists():
            with closing(sqlite3.connect(self.root / ".research-mentor/memory.sqlite3")) as db:
                return db.execute("SELECT 1 FROM sqlite_master WHERE name='proposals'").fetchone()

        self.assertFalse(self.cli("resume")["proposals"])
        self.cli("proposal", "I", code=1)
        self.step(0, "open", dict(PLAN, value_rev=True), 1)
        self.cli("proposal", "P", "open", "--rev", "0", payload=PLAN, code=1)
        self.assertIsNone(exists())
        self.step(0, "open", PLAN)
        self.step(1, "recheck", CHECK, 1)
        self.step(1, "confirm", YES, 1)
        self.step(1, "discuss", dict(DISCUSS, source="mentor"), 1)
        self.step(1, "discuss", DISCUSS)
        self.step(2, "recheck", dict(CHECK, change="new_scope"), 1)
        self.step(2, "recheck", CHECK)
        for changes in [dict(at=DISCUSS["at"]), dict(reply_to="I@1/review@2"), dict(decision="pilot")]:
            self.step(3, "confirm", dict(YES, **changes), 1)
        self.assertFalse(self.cli("proposal", "I")["can_handoff"])
        self.assertEqual(self.cli("resume")["stack"], ["I"])
        self.cli("off")
        self.cli("proposal", "I", code=1)
        self.step(3, "confirm", YES, 1)

    def test_race_withdraw_history_and_window_switch(self):
        self.assertEqual(self.ready()["phase"], "confirmation")
        self.cli("save", "L", "--rev", "0", "--question", "排版", "--finding", "表头", "--next", "检查")
        self.assertEqual(self.cli("resume", window="Z")["proposals"][0]["phase"], "confirmation")

        def confirm(window):
            return subprocess.run([sys.executable, "-B", CLI, "--window", window, "proposal", "I",
                                   "confirm", "--rev", "3"], cwd=self.root, capture_output=True,
                                  input=json.dumps(YES), text=True, timeout=10).returncode

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(confirm, ("A", "B"))), [0, 3])
        self.assertTrue(self.cli("proposal", "I")["can_handoff"])
        self.step(4, "open", PLAN, 1)
        self.step(4, "withdraw", STOP)
        old = self.cli("proposal", "I", "show", "--rev", "4")
        self.assertFalse(old["current"] or old["can_handoff"])
        self.assertEqual(old["snapshot"]["confirmation"], YES)
        self.assertEqual(self.cli("resume")["stack"], ["I", "L"])
        self.step(5, "open", PLAN)
        self.step(6, "discuss", DISCUSS, 1)
        self.step(6, "pause", dict(STOP, at="回复六"))
        self.step(7, "open", PLAN)
        self.assertEqual(self.step(8, "decline", dict(STOP, at="回复七"))["phase"], "declined")

    def test_progress_edits_preserve_bound_versions_changed_file_stops_confirmation(self):
        self.cli("save", "P", "--rev", "1", "--next", "仅调整表头")
        result = self.ready()
        self.assertEqual(result["snapshot"]["sources"]["P"], 2)
        self.assertIn(dict(child="N", parent="P", bound_rev=1), result["snapshot"]["bindings"])
        self.cli("save", "V", "--rev", "1", "--next", "调整位置", window="Z")
        self.assertFalse(self.cli("proposal", "I")["review"])
        self.source.write_text("表一已经覆盖双指标损失")
        self.step(3, "confirm", YES, 3)
        self.assertTrue(self.cli("resume")["proposals"][0]["review"])
        self.step(3, "pause", STOP)

    def test_new_work_holds_handoff_without_erasing_earlier_consent(self):
        self.ready()
        self.assertTrue(self.step(3, "confirm", YES)["can_handoff"])
        self.save("reading", "X", EX["NEW"], kind="evidence", window="Z")
        view = self.cli("resume")["proposals"][0]
        self.assertTrue(view["review"])
        self.assertEqual(view["phase"], "confirmed")
        self.assertFalse(view["can_handoff"])
        self.step(4, "withdraw", STOP)

    def test_changed_assessment_and_insufficient_support(self):
        self.ready()
        self.save("value", "V", dict(EX["RECORDS"][-1][-1], verdict_next="pilot"), rev=1,
                  kind="decision", depends={"I": 1, "N": 1})
        self.assertIn("value_changed", self.cli("proposal", "I")["review"])
        self.step(3, "confirm", YES, 3)
        self.step(3, "open", dict(PLAN, value_rev=2))
        self.step(4, "discuss", dict(DISCUSS, at="再次讨论"))
        self.step(5, "recheck", CHECK, 1)
        self.step(5, "recheck", dict(CHECK, outcome="hold"))
        self.step(6, "confirm", YES, 1)

    def test_unresolved_review_of_same_idea(self):
        self.ready()
        self.cli("panel", "K", "open", "--rev", "0", payload=dict(
            AUTHOR, target="I", version=1, files=[], scope="idea", limit=2))
        packet = self.cli("panel", "K", "packet", "--rev", "1")
        self.cli("panel", "K", "attack", "--rev", "1", payload=reply(packet, quote="边界流量造成误选"))
        self.assertIn("panel:K", self.cli("proposal", "I")["review"])
        self.step(3, "confirm", YES, 3)
