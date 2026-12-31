"""Old project handoff and real student decisions, using independent CLI processes."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from test_cards import CardFixture
from test_guidance import attempt


class MaterialListingTests(CardFixture):
    def listing(self, *paths):
        return self.cli("resume", "--materials", *paths, window="new")["materials"]

    def test_boundaries_and_read_only_listing(self):
        with TemporaryDirectory() as other:
            (Path(other) / "outside.md").write_text("unrelated")
            (self.root / "linked").symlink_to(other, target_is_directory=True)
            (self.root / "alias").symlink_to(Path(other) / "outside.md")
            for name in ("nested/.git", "different/.research-mentor", "private", ".cache", "node_modules"):
                (self.root / name).mkdir(parents=True)
            for name in ("nested/draft.md", "different/test.csv", "private/file", ".env", "credentials.csv",
                         "node_modules/lib.js", "logs/export.txt", "实验/配置.yml", "稿件.tex", "results/table.csv"):
                p = self.root / name
                p.parent.mkdir(exist_ok=True)
                p.write_text("do not reveal this content")
            (self.root / "run.py").write_text('open("executed", "w")')
            before = self.cli("resume")
            db = self.root / ".research-mentor/memory.sqlite3"
            snapshot = db.read_bytes()
            page = self.listing(".", "logs", "run.py")
            roles = {i["path"]: i["role_hint"] for i in page["items"]}
            self.assertEqual(roles, {"logs/export.txt": "log", "run.py": "material", "稿件.tex": "draft",
                                     "实验/配置.yml": "config", "results/table.csv": "result"})
            self.assertEqual(page["skipped"]["nested_project"], 2)
            self.assertEqual(page["skipped"]["link_or_special"], 2)
            self.assertNotIn("reveal", str(page))
            self.assertFalse((self.root / "executed").exists())
            hidden = self.listing("linked/outside.md", "nested/draft.md", "different/test.csv",
                                  "private/file", ".research-mentor/memory.sqlite3", "missing")
            self.assertEqual(hidden["items"], [])
            self.assertEqual(hidden["skipped"]["unavailable"], 1)
            self.assertEqual(self.listing("logs/export.txt", "logs")["items"], page["items"][:1])
            self.assertEqual(db.read_bytes(), snapshot)
            self.assertEqual(self.cli("resume"), before)

    def test_paging_and_invalid_scope(self):
        for n in range(65):
            (self.root / f"row{n:02}.json").touch()
        page = self.listing(".")
        self.assertEqual(page["next_offset"], len(page["items"]))
        end = self.listing(".", "--offset", str(page["next_offset"]))
        self.assertIsNone(end["next_offset"])
        self.assertEqual([i["path"] for i in page["items"] + end["items"]], [f"row{n:02}.json" for n in range(65)])
        for args in (("--materials", "../"), ("--materials", str(self.root)), ("--materials", ""),
                     ("T", "--materials", "."), ("--offset", "0"), ("--materials", ".", "--offset", "-1")):
            self.cli("resume", *args, code=1)
        self.cli("off")
        self.assertNotIn("materials", self.cli("resume", "--materials", "."))


class ProjectIntakeTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.original = self.root / "config.csv"
        self.original.write_text("old,20\nnew,50")
        files = self.cli("fingerprint", "config.csv")["files"]
        self.cli("save", "F", "--rev", "0", "--kind", "evidence", "--question", "配置",
                 "--finding", "两行", "--next", "查对应运行", "--files", json.dumps(files))
        self.row = dict(question="能否归因于排序", route="method", sources={"F": dict(rev=1, at="运行参数")},
                        materials=[dict(origin="reported", at="交接记录", detail="五次", limit="未见清单"),
                                   dict(origin="document", at="稿件第2行", detail="声称提速", limit="缺附录"),
                                   dict(origin="observed", source="F", at="配置两行", detail="20 和 50", limit="版本待核"),
                                   dict(origin="inference", at="配置两行", detail="候选可能不同", limit="待核列表")])
        self.intent = dict(origin="material", at="原稿表2",
                           inquiries={"排序": self.row, "成本": dict(question="成本如何", materials=[
                               dict(origin="pending", at="附录 C", detail="应有成本表", limit="当前范围未见")])})
        self.cli("save", "T", "--rev", "0", "--question", "结果能写吗", "--finding", "待核",
                 "--next", "核查询集", "--intent", json.dumps(self.intent))
        self.exercise = dict(task="T", inquiry="排序", participation="joint", answer_shown="unshown",
                             hint_level="pointer", material="配置两行", topic="对照归因", criterion="能否排除另一种解释")

    def turn(self, window="B"):
        item, = self.cli("resume", window=window)["exercises"]
        return item

    def test_sources_and_limits_are_separate_from_intent_and_authority(self):
        view = self.cli("resume", "T", window="C")
        self.assertEqual(view["note"]["depends"], {})
        rows = view["inquiry"]["inquiries"]
        self.assertEqual(rows["成本"]["material_state"], "no_pointers")
        self.assertNotIn("materials", rows["排序"]["stated"])
        self.assertEqual(rows["排序"]["materials"][2], dict(self.row["materials"][2], review=[]))
        self.assertEqual(rows["排序"]["material_state"], "inspect_originals")
        self.original.unlink()
        rows = self.cli("history", "T", "1")["inquiry"]["inquiries"]
        self.assertEqual(rows["排序"]["material_state"], "recheck")
        self.assertIn("unavailable", str(rows["排序"]["materials"][2]["review"]))
        self.assertFalse(rows["排序"]["materials"][0]["review"])
        self.assertEqual(rows["成本"]["material_state"], "no_pointers")

    def test_reject_unlocated_items_and_cross_question_sources(self):
        item = self.row["materials"][2]
        for bad in ([], {}, ["F"], [dict(item, source="X")], [dict(item, source=[])],
                    [dict(item, at="")], [dict(item, origin="verified")], [dict(item, limit="?")],
                    [dict(item, answer="student")]):
            self.row["materials"] = bad
            self.cli("save", "T", "--rev", "1", "--intent", json.dumps(self.intent), code=1)
        self.assertEqual(self.cli("resume", "T")["note"]["rev"], 1)

    def test_student_argument_across_windows_leaves_project_task_and_privacy_intact(self):
        self.save("exercise", "E", self.exercise, depends={"T": 1})
        self.cli("save", "W", "--rev", "0", "--question", "写作", "--finding", "有草稿", "--next", "改引言")
        first = self.turn()
        self.assertEqual((first["turn"], first["task_rev"], first["inquiry"]), ("invite", 1, "排序"))
        attempt = dict(self.exercise, student_attempt="私有理由是同一批查询")
        self.save("exercise", "E", attempt, rev=1, window="B")
        current = self.cli("resume", window="C")
        self.assertEqual(current["exercises"][0]["turn"], "compare")
        self.assertNotIn("私有理由", str(current))
        self.assertNotIn("私有理由", str(self.cli("board")))
        self.assertEqual(self.cli("resume", "E")["note"]["card"]["data"], attempt)
        self.assertEqual(self.cli("resume")["stack"], ["T", "W"])
        self.assertEqual(self.cli("resume", "T")["note"]["next_step"], "核查询集")
        self.save("exercise", "E", self.exercise, rev=1, code=3)
        self.save("exercise", "E", dict(attempt, participation="hint_only", hint_level="contrast"), rev=2)
        self.assertEqual(self.turn()["turn"], "hint_only")
        self.save("exercise", "E", dict(attempt, answer_shown="shown", hint_level="contrast"), rev=3)
        self.assertEqual(self.turn()["turn"], "revisit")
        self.assertEqual(self.cli("coach")["skills"], [])
        self.cli("save", "E", "--rev", "4", "--state", "closed")
        self.assertEqual(self.cli("resume")["exercises"], [])

    def test_scope_and_progress_edits_have_different_effects(self):
        self.save("exercise", "E", self.exercise, depends={"T": 1})
        self.intent["inquiries"]["成本"]["question"] = "批量成本如何"
        self.cli("save", "T", "--rev", "1", "--intent", json.dumps(self.intent), "--next", "核附录", window="B")
        self.assertEqual(self.turn()["turn"], "invite")
        self.row["materials"][0]["detail"] = "三次"
        self.cli("save", "T", "--rev", "2", "--intent", json.dumps(self.intent), window="C")
        self.assertEqual(self.turn()["turn"], "recheck")
        self.assertIsNone(self.turn()["question"])
        self.assertIn("inquiry_changed", self.cli("resume", "E")["participation"]["review"])
        self.assertNotIn("participation", self.cli("history", "E", "1"))
        self.assertFalse(self.cli("resume", "T")["note"]["review"])

    def test_recheck_file_and_source_changes_even_without_scientific_edge(self):
        self.save("exercise", "E", dict(self.exercise, participation="hint_only"), depends={"T": 1})
        self.original.write_text("different")
        self.assertEqual(self.turn()["turn"], "recheck")
        observation = dict(attempt("配置两行", "miss", "归因", topic="对照归因"),
                           exercise_ref="E@1", help_given="prompted")
        self.save("learning", "L", observation, code=1)
        self.original.write_text("old,20\nnew,50")
        self.cli("save", "F", "--rev", "1", "--next", "再核")
        self.assertEqual(self.turn()["turn"], "hint_only")
        self.save("learning", "L", observation)
        self.cli("save", "F", "--rev", "2", "--finding", "不同来源")
        self.assertIsNone(self.turn()["question"])
        self.assertIn("inquiry_needs_review", self.turn()["review"])
        self.assertEqual(self.cli("resume", "E")["participation"]["turn"], "recheck")

    def test_inherited_scope_change_and_explicit_review(self):
        parent = dict(origin="researcher", at="会议", scope={"查询集": "H"})
        self.cli("save", "P", "--rev", "0", "--question", "评测范围", "--finding", "原方案",
                 "--next", "核输入", "--intent", json.dumps(parent))
        self.intent["parent"] = dict(id="P", rev=1)
        self.cli("save", "T", "--rev", "1", "--intent", json.dumps(self.intent))
        self.save("exercise", "E", self.exercise, depends={"T": 2})
        self.assertEqual(self.turn()["turn"], "invite")
        parent["scope"]["查询集"] = "A"
        self.cli("save", "P", "--rev", "1", "--intent", json.dumps(parent), window="B")
        self.assertEqual(self.turn()["turn"], "recheck")
        self.intent["parent"]["rev"] = 2
        self.cli("save", "T", "--rev", "2", "--intent", json.dumps(self.intent))
        self.assertEqual(self.turn()["turn"], "recheck")
        self.save("exercise", "E", self.exercise, rev=1, depends={"T": 3}, reason="已复核新范围")
        self.assertEqual(self.turn()["turn"], "invite")

    def test_legacy_and_disabled_and_malformed_bindings(self):
        self.assertNotIn("participation", self.cli("schema", "exercise")["data"])
        self.assertIn("joint", self.cli("schema", "exercise", "--extended")["data"]["participation"])
        for edit in (dict(inquiry="不存在"), dict(participation="autonomous"), dict(student_attempt="-")):
            self.save("exercise", "E", dict(self.exercise, **edit), depends={"T": 1}, code=1)
        self.exercise.pop("hint_level")
        self.save("exercise", "E", self.exercise, depends={"T": 1}, code=1)
        self.exercise["hint_level"] = "unknown"
        self.save("exercise", "E", self.exercise, depends={"T": 1})
        self.assertEqual(self.turn()["turn"], "clarify")
        self.save("exercise", "E", dict(self.exercise, inquiry="成本"), rev=1, code=1)
        self.cli("settings", "--rev", "0", "--learning", "off")
        self.assertEqual(self.cli("resume")["exercises"], [])
        self.save("exercise", "E", dict(self.exercise, student_attempt="同查询"), rev=1, code=1)
