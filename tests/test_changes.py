"""Returning to a research question never edits its earlier evidence or bookmark."""
import json
import sqlite3
from contextlib import closing

from test_cards import CardFixture
from test_discovery import paper
from test_guidance import attempt
from test_original_criteria import original
from test_panel import AUTHOR, reply
from test_research import idea


def inquiry(key, claim, at, rev=1, use="tested_by"):
    material = dict(origin="observed", source=key, at="报告第 1 行", detail="第一次测量", limit="仅本批")
    if use:
        material.update(use=use, use_at=at, claim=claim)
    return dict(question=claim, sources={key: dict(rev=rev, at=key + ".md")}, materials=[material])


def intent(**questions):
    return dict(origin="material", at="研究笔记", inquiries=questions)


class ChangeTests(CardFixture):
    @property
    def database(self):
        return self.root / ".research-mentor/memory.sqlite3"

    def view(self, key="T", rev=None, window="A"):
        args = ("resume", key) if rev is None else ("history", key, str(rev))
        return self.cli(*args, "--changes", window=window)["changes"]

    def note(self, key, rev=0, window="A", **fields):
        args = []
        if not rev:
            fields = dict({"question": key, "finding": "见两份独立报告", "next": "核命中增量",
                           "location": "结果第 1 句"}, **fields)
        for name, value in fields.items():
            args.extend(("--" + name, value if isinstance(value, str) else json.dumps(value)))
        self.cli("save", key, "--rev", str(rev), *args, window=window)

    def report(self, key, text, rev=0, **fields):
        path = key + ".md"
        (self.root / path).write_text(text)
        self.note(key, rev, kind="evidence", finding=text, files=self.cli("fingerprint", path)["files"], **fields)

    def project(self):
        self.report("S", "dev-A 原序 3/6，重排 4/6")
        self.report("K", "单独测量 8 GB")
        self.rows = {"命中": inquiry("S", "dev-A 是否改善", "结果第 1 句"),
                     "显存": inquiry("K", "占用多少", "附录 A")}
        self.note("T", intent=intent(**self.rows))
        self.note("L", question="临时查文献")
        self.note("T", 1, window="B", location="图注居中", next="改图注样式")

    def test_suspended_bookmark_distinguishes_position_from_split_and_retains_stacks(self):
        self.project()
        layout = self.view()
        self.assertEqual(layout["baseline"], "window")
        self.assertEqual(layout["previous"]["location"], "结果第 1 句")
        self.assertEqual(layout["edits"]["position"], ["location", "next_step"])
        self.assertEqual(layout["edits"]["record"], [])
        self.assertFalse(layout["current"]["questions"]["命中"]["review"])
        self.report("S", "dev-B 原序 4/8，重排 7/8", 1, window="B")
        before = self.database.read_bytes()
        view = self.view()
        self.assertEqual(view["edits"], layout["edits"])
        self.assertEqual(view["current"]["questions"]["显存"], layout["current"]["questions"]["显存"])
        effect = view["current"]["questions"]["命中"]
        self.assertEqual(effect["review"], ["S@1"])
        self.assertEqual(effect["uses"][0]["use_at"], "结果第 1 句")
        source = view["records"]["S@1"]
        self.assertEqual((source["files"]["S.md"], source["current_rev"]), ("changed", 2))
        self.assertEqual(source["edits"], ["finding", "files.S.md"])
        self.assertEqual(self.view(window="B")["previous"]["rev"], 2)
        self.assertEqual(self.cli("resume")["stack"], ["T", "L"])
        self.assertEqual(self.cli("resume", window="B")["stack"], ["T"])
        self.assertEqual(self.database.read_bytes(), before)

    def test_fresh_window_explicit_and_repeated_frames_have_distinct_baselines(self):
        self.project()
        fresh = self.view(window="C")
        self.assertEqual(fresh["baseline"], "bindings_only")
        self.assertNotIn("edits", fresh)
        explicit = self.view(rev=1, window="C")
        self.assertEqual(explicit["baseline"], "explicit")
        self.assertEqual(explicit["previous"]["rev"], 1)
        self.assertEqual(self.cli("resume", window="C")["stack"], [])
        self.cli("focus", "T")
        self.note("T", 2, next="讨论段")
        self.assertEqual(self.view()["previous"]["rev"], 3)
        self.assertEqual(self.cli("back")["note"]["id"], "L")
        self.assertEqual(self.view()["previous"]["rev"], 1)
        self.assertEqual(self.cli("back")["return_point"]["rev"], 1)

    def test_intake_literature_new_window_and_source_drift_with_unfinished_exercise(self):
        (self.root / "draft.md").write_text("重排改善命中率。")
        (self.root / "results.csv").write_text("split,hits,total\nA,4,6\n")
        materials = self.cli("resume", "--materials", "draft.md", "results.csv")["materials"]
        self.assertEqual({r["path"] for r in materials["items"]}, {"draft.md", "results.csv"})
        self.note("S", kind="evidence", files=self.cli("fingerprint", "results.csv")["files"])
        self.note("T", files=self.cli("fingerprint", "draft.md")["files"],
                  intent=intent(复现=inquiry("S", "开发集 A", "结果第一句")))
        self.save("exercise", "E", dict(task="T", inquiry="复现", material="练习原件", topic="指标",
                  criterion="核对分母", participation="joint", answer_shown="unshown", hint_level="pointer"),
                  depends={"T": 1})
        self.save("reading", "L", paper("临时查证"), kind="task")
        self.note("T", 1, window="B", location="附录")
        route = next(r for r in self.cli("trails", "T", window="C")["routes"] if r["stack"] == ["T","L"])
        self.cli("restore", route["token"], window="C")
        self.assertEqual(self.cli("back", window="C")["return_point"]["location"], "结果第 1 句")
        (self.root / "results.csv").write_text("split,hits,total\nB,7,8\n")
        before = self.database.read_bytes()
        restored = self.view(window="C")
        self.assertEqual(restored["previous"]["rev"], 1)
        self.assertEqual(restored["current"]["questions"]["复现"]["review"], ["S@1"])
        self.assertNotIn("练习原件", str(restored))
        self.assertEqual(self.cli("resume", "E")["note"]["card"]["data"]["answer_shown"], "unshown")
        self.assertEqual(self.cli("resume")["stack"], ["T", "L"])
        self.assertEqual(self.cli("resume", window="C")["stack"], ["T"])
        self.assertEqual(self.database.read_bytes(), before)

    def test_layout_only_replacement_keeps_both_originals_without_guessing_their_meaning(self):
        for i, (file, alignment) in enumerate((("old.html", "left"), ("new.html", "center"))):
            (self.root / file).write_text(f'<figcaption style="text-align:{alignment}">命中 4/6</figcaption>')
            self.note("T", i, window="B" if i else "A", files=self.cli("fingerprint", file)["files"])
        view = self.view()
        self.assertEqual(view["edits"]["record"], ["files.new.html", "files.old.html"])
        self.assertEqual(view["records"]["T@1"]["files"], {"old.html": "matches"})
        self.assertEqual(view["records"]["T@2"]["files"], {"new.html": "matches"})
        self.assertEqual(view["previous_review"], ["T@1"])
        self.assertFalse(view["current"]["shared_review"])
        (self.root / "old.html").unlink()
        view = self.view()
        self.assertEqual(view["records"]["T@1"]["files"]["old.html"], "unavailable")
        self.assertEqual(view["records"]["T@2"]["files"]["new.html"], "matches")

    def test_legacy_read_does_not_migrate_or_guess_a_revision(self):
        self.cli("save", "T", "--rev", "0", "--question", "任务", "--finding", "已有稿",
                 "--next", "看原文", "--background")
        with closing(sqlite3.connect(self.database)) as db:
            with db:
                db.execute("INSERT INTO focus VALUES (?,?)", ("A", '["T"]'))
        before = self.database.read_bytes()
        view = self.view()
        self.assertEqual(view["baseline"], "unversioned")
        self.assertNotIn("previous", view)
        self.assertEqual(before, self.database.read_bytes())

    def test_file_only_change_missing_then_restore_with_same_revision(self):
        self.project()
        original = self.view()
        path = self.root / "S.md"
        data = path.read_bytes()
        path.write_bytes(data + b"\n")
        for status in ("changed", "unavailable"):
            if status == "unavailable":
                path.unlink()
            view = self.view()
            self.assertFalse(view["records"]["S@1"]["basis_changed"])
            self.assertEqual(view["records"]["S@1"]["files"]["S.md"], status)
            self.assertEqual(view["current"]["questions"]["命中"]["review"], ["S@1"])
            self.assertFalse(view["current"]["questions"]["显存"]["review"])
        path.write_bytes(data)
        self.assertEqual(original, self.view())

    def test_update_to_new_input_does_not_transfer_the_old_warning_or_acceptance(self):
        self.project()
        self.report("S", "dev-B", 1)
        self.rows["命中"] = inquiry("S", "dev-B", "结果第 1 句", rev=2)
        self.note("T", 2, window="B", intent=intent(**self.rows))
        view = self.view()
        self.assertEqual(view["previous_questions"]["命中"]["review"], ["S@1"])
        self.assertEqual(view["current"]["questions"]["命中"]["review"], [])
        self.assertEqual(view["records"]["S@2"]["files"], {"S.md": "matches"})
        self.assertEqual(set(view["edits"]["questions"]), {"命中"})
        self.assertFalse(view["records"]["T@1"]["basis_changed"])
        self.assertNotIn("answer", view["current"]["questions"]["命中"])

    def test_question_added_removed_and_pending_do_not_imply_completion(self):
        self.project()
        del self.rows["命中"]
        self.rows["机制"] = dict(question="语义匹配？", materials=[
            dict(origin="pending", at="消融表", detail="缺同预算对照", limit="不能归因")])
        self.note("T", 2, window="B", intent=intent(**self.rows))
        view = self.view()
        self.assertEqual(view["edits"]["questions"], {"命中": "removed", "机制": "added"})
        self.assertEqual(view["previous_questions"]["命中"]["uses"][0]["id"], "S")
        self.assertEqual(view["current"]["questions"]["机制"]["pending"][0]["detail"], "缺同预算对照")

    def test_inspiration_and_unspecified_links_are_only_leads(self):
        self.report("S", "原表")
        self.note("T", intent=intent(方法=inquiry("S", "灵感", "引言", use="inspired_by"),
                                     观察=inquiry("S", "引用", "结果", use="uses"),
                                     旁注=inquiry("S", "未标", "笔记", use=None)))
        (self.root / "S.md").write_text("另一版本")
        rows = self.view()["current"]["questions"]
        for name in ("方法", "旁注"):
            self.assertFalse(rows[name]["review"])
            self.assertEqual(rows[name]["leads"][0]["review"], ["S@1"])
        self.assertEqual(rows["观察"]["review"], ["S@1"])

    def test_diamond_keeps_one_root_cause_and_ignores_related_navigation(self):
        self.report("D", "数据")
        self.report("A", "分析", depends={"D": 1})
        self.report("B", "图", depends={"D": 1})
        self.report("Z", "旁支")
        self.note("T", depends={"A": 1, "B": 1}, related=["Z"])
        self.note("D", 1, next="仅待办")
        (self.root / "Z.md").unlink()
        self.assertFalse(self.view()["current"]["shared_review"])
        self.report("D", "新数据", 2)
        view = self.view()
        self.assertEqual(view["current"]["shared_review"], ["D@1"])
        self.assertEqual(set(view["records"]), {"T@1", "D@1", "A@1", "B@1"})
        self.assertEqual(view["records"]["A@1"]["depends"], {"D": 1})

    def test_changed_parent_scope_does_not_silently_move_the_child(self):
        parent = dict(origin="researcher", at="讨论", scope={"数据": "A"})
        self.note("P", intent=parent)
        self.note("T", intent=dict(origin="researcher", at="分支", parent=dict(id="P", rev=1)))
        self.note("P", 1, window="B", intent=dict(parent, scope={"数据": "B"}))
        view = self.view()
        self.assertEqual(view["current"]["scope_sources"], [
            dict(id="P", rev=1, scope_now=2, review=["P@1"])])
        self.assertFalse(view["records"]["P@1"]["basis_changed"])
        self.assertEqual(view["records"]["P@1"]["context_edits"], ["scope"])
        self.assertEqual(self.cli("resume", "T")["note"]["focus_fields"]["intent"]["scope"], {"数据": "A"})

    def test_criterion_only_input_change_and_conflicting_account(self):
        self.report("D", "门槛")
        event = original(facts={"success":"至少 20"}, ref={"id":"D", "rev":1})
        row = dict(question="复现", criteria=[event])
        self.note("T", intent=intent(效果=row))
        row["criteria"].append(original(facts={"success":"至少 10"}))
        self.note("T", 1, window="B", intent=intent(效果=row))
        (self.root / "D.md").unlink()
        view = self.view()
        q = view["current"]["questions"]["效果"]
        self.assertEqual(q["review"], ["D@1"])
        self.assertEqual(q["criteria_review"]["A"]["conflicts"], ["success"])
        self.assertEqual(view["edits"]["criteria"]["效果"]["added"][0]["fields"], ["success"])

    def test_opposing_signals_follow_the_bound_input_not_sibling_or_old_text(self):
        self.save("idea", "S", idea())
        self.report("K", "8 GB")
        self.note("T", intent=intent(命中=inquiry("S", "能改善吗", "方法"),
                                     显存=inquiry("K", "占用多少", "附录")))
        for key, relation in (("P", "supports"), ("N", "contradicts")):
            self.save("reading", key, paper(key))
            self.save("signal", key+"x", dict(source_id=key, target_id="S", at="§2", relation=relation,
                      why="需要对照"), depends={key:1, "S":1})
        view = self.view()
        alerts = view["records"]["S@1"]["current_alerts"]
        self.assertEqual({a["source"] for a in alerts}, {"P", "N"})
        self.assertEqual(view["current"]["questions"]["命中"]["review"], ["S@1"])
        self.assertEqual(view["current"]["questions"]["显存"]["review"], [])
        self.save("idea", "S", idea("另一项预测"), rev=1)
        changed = self.view()["records"]["S@1"]
        self.assertNotIn("current_alerts", changed)
        self.assertEqual(changed["edits"], ["card.prediction"])

    def test_pending_panel_is_visible_without_closing_or_consuming_a_round(self):
        (self.root / "draft").write_text("总体4/6，全部提升")
        self.note("T", files=self.cli("fingerprint", "draft")["files"])
        self.cli("panel", "K", "open", "--rev", "0", payload=dict(
            AUTHOR, target="T", version=1, files=["draft"], scope="paper", limit=3))
        packet = self.cli("panel", "K", "packet", "--rev", "1")
        self.cli("panel", "K", packet["role"], "--rev", "1", payload=reply(packet, "reviewer"))
        before = self.database.read_bytes()
        review = self.view()["records"]["T@1"]["current_reviews"][0]
        self.assertEqual(review["pending"], ["R1.1"])
        self.assertEqual(before, self.database.read_bytes())

    def test_closed_and_private_inputs_and_mixed_views(self):
        self.note("T")
        self.note("T", 1, window="B", state="closed")
        self.assertEqual(self.view()["current"]["point"]["state"], "closed")
        self.assertIsNone(self.cli("resume")["active"])
        self.save("learning", "X", attempt("个人练习", "independent"))
        self.note("Z", depends={"X":1})
        for k in ("X", "Z"):
            for cmd in (("resume", k), ("history", k, "1")):
                self.assertNotIn("个人练习", str(self.cli(*cmd, "--changes", code=1)))
        for args in ((), ("T", "--progress"), ("T", "--evidence"), ("T", "--attempts"),
                     ("T", "--decisions"), ("T", "--materials", "."), ("T", "--offset", "0")):
            self.cli("resume", "--changes", *args, code=1)
        self.cli("history", "T", "1", "--changes", "--progress", code=1)
        self.cli("history", "T", "0", "--changes", code=1)
        self.cli("off")
        self.assertNotIn("changes", self.cli("resume", "T", "--changes"))
