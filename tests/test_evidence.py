"""Trace exact research uses in synthetic notebooks via separate CLI processes."""
import json

from test_discovery import paper
from test_experiments import ExperimentFixture
from test_guidance import attempt
from test_research import idea
from test_routes import theorem


def material(**fields):
    row = dict(origin="document", source="R", at="§2", detail="两个班成绩不同", limit="课时未控制",
               use="uses", use_at="结果第 2 段", claim="乙班成绩较高")
    return dict(row, **fields)


def question(*items, rev=1):
    row = dict(question="能否解释表现差异", sources={"R": dict(rev=rev, at="原表")})
    if items:
        row["materials"] = list(items)
    return row


def records(view):
    return {(r["id"], r["rev"]): r for r in view["records"]}


class EvidenceTests(ExperimentFixture):
    def view(self, key="W", rev=None):
        args = ("resume", key) if rev is None else ("history", key, str(rev))
        return self.cli(*args, "--evidence", window="B")["evidence"]

    def task(self, key="W", rev=0, rows=None, code=0, window="A", **extra):
        args = []
        if rows:
            extra["intent"] = dict(origin="material", at="稿件", inquiries=rows)
        for name, data in extra.items():
            args.extend(("--" + name, json.dumps(data)))
        return self.cli("save", key, "--rev", str(rev), "--question", "稿件", "--finding", "待核",
                        "--next", "查原表", *args, code=code, window=window)

    def test_same_paper_different_uses_and_unbound_pointers(self):
        self.save("reading", "R", paper("alpha"), kind="evidence")
        first = material(use="inspired_by", use_at="引言", claim="反馈有帮助吗")
        self.task(rows={"起因": question(first), "描述": question(material(), material(use_at="附录")),
                        "机制": question()})
        view = self.view()
        self.assertEqual(set(records(view)), {("W", 1), ("R", 1)})
        self.assertFalse(records(view)["W", 1]["depends"])
        self.assertFalse(self.cli("trace", "W")["upstream"])
        rows = view["inquiries"]
        self.assertEqual(rows["起因"]["materials"], [dict(first, source_rev=1, matching_rows=[1])])
        self.assertEqual([m["use_at"] for m in rows["描述"]["materials"]], ["结果第 2 段", "附录"])
        self.assertFalse(rows["机制"]["materials"])
        self.assertEqual(len(view["shared_inputs"][0]["references"]), 3)
        use, = self.view("R")["current_consumers"]
        self.assertIsNone(use["bound_rev"])
        self.assertEqual(set(use["pointers"]), set(rows))
        self.assertEqual(use["pointers"]["起因"]["uses"], [first])
        self.assertEqual(use["pointers"]["机制"]["uses"], [])
        self.save("reading", "R", paper("alpha2"), rev=1)
        self.assertFalse(self.view("R")["current_consumers"][0]["pointers"]["描述"]["same_basis"])
        self.assertTrue(self.view("R", 1)["current_consumers"][0]["pointers"]["描述"]["same_basis"])
        self.assertFalse(view["current_signals"])

    def test_location_must_be_checked_even_for_a_recorded_use(self):
        data = paper("alpha", "abstract")
        data["evidence"].append(dict(data["evidence"][0], observation="另一个数字"))
        self.save("reading", "R", data)
        self.task(rows={"现象": question(material(), material(at="附录"))})
        view = self.view()
        first, second = view["inquiries"]["现象"]["materials"]
        self.assertEqual(first["matching_rows"], [1, 2])
        self.assertFalse(second["matching_rows"])
        self.assertEqual(records(view)["R", 1]["recorded"]["access"], "abstract")
        self.assertFalse(view["current_signals"])

    def test_no_guessing_use_or_upgrading_intake_reports(self):
        self.save("reading", "R", paper("alpha"))
        item = material()
        for patch in (dict(origin="reported"), dict(origin="pending"), dict(origin="inference"),
                      dict(claim=" "), dict(use_at="?"), dict(use="supports"), dict(source="X"),
                      dict(use=[]), dict(source=None), dict(stance="against")):
            with self.subTest(patch=patch):
                self.task(rows={"问题": question(dict(item, **patch))}, code=1)
        for k in ("claim", "source", "use_at", "use"):
            self.task(rows={"问题": question({f: v for f, v in item.items() if f != k})}, code=1)
        pending = dict(origin="pending", detail="应有记录", at="附件", limit="暂缺")
        self.task(rows={"问题": question(pending)})
        self.assertEqual(self.view()["inquiries"]["问题"]["materials"], [pending])

    def test_cross_window_revision_and_exercise_survive_read_only_recovery(self):
        self.save("reading", "R", paper("alpha"), kind="evidence")
        self.task(rows={"描述": question(material())})
        self.save("exercise", "E", dict(task="W", inquiry="描述", material="私有练习", topic="原表",
                  criterion="独立判断", participation="joint", answer_shown="unshown", hint_level="pointer"),
                  depends={"W": 1})
        self.task("X")
        self.task(rev=1, rows={"描述": question(material(use_at="方法"))}, window="C")
        self.task(rev=1, rows={"描述": question()}, window="A", code=3)
        db = self.root / ".research-mentor/memory.sqlite3"
        before = db.read_bytes()
        old, new = self.view(rev=1), self.view()
        self.assertTrue(old["inquiries_changed"])
        self.assertFalse(new["inquiries_changed"])
        self.assertNotIn("私有练习", str(old))
        self.assertFalse(old["current_consumers"])
        self.assertEqual([v["inquiries"]["描述"]["materials"][0]["use_at"] for v in (old, new)],
                         ["结果第 2 段", "方法"])
        for win, stack in (("A", ["W", "X"]), ("B", []), ("C", ["W"])):
            self.assertEqual(self.cli("resume", window=win)["stack"], stack)
        self.assertEqual(db.read_bytes(), before)
        self.assertEqual(self.cli("back")["return_point"]["changed_focus"], ["intent.inquiries.描述"])

    def test_old_paper_reads_bound_graph_and_old_bytes_not_current_parents(self):
        path = self.root / "r"
        path.write_text("original")
        self.save("reading", "R", paper("alpha"), files=self.cli("fingerprint", "r")["files"])
        self.save("claim", "C", dict(statement="甲乙差异", prior="R", support="observation",
                  basis="R §2", limit="分班", rewrite="描述"), depends={"R": 1})
        self.task(depends={"C": 1})
        self.save("reading", "Z", paper("replacement"))
        self.save("claim", "C", dict(statement="另一观察", prior="Z", support="observation",
                  basis="Z §2", limit="分班", rewrite="描述"), rev=1, depends={"Z": 1})
        self.cli("save", "R", "--rev", "1", "--next", "改待办")
        result = records(self.view())
        self.assertEqual(set(result), {("W", 1), ("C", 1), ("R", 1)})
        self.assertTrue(result["C", 1]["basis_changed"])
        self.assertFalse(result["R", 1]["basis_changed"])
        self.assertEqual(result["C", 1]["recorded"]["basis"], "R §2")
        self.assertEqual(result["R", 1]["files"], {"r": "matches"})
        path.write_text("replacement")
        self.save("reading", "R", paper("changed"), rev=2, files=self.cli("fingerprint", "r")["files"])
        self.assertEqual(records(self.view())["R", 1]["files"]["r"], "changed")
        path.unlink()
        self.assertEqual(records(self.view())["R", 1]["files"]["r"], "unavailable")

    def test_converging_paths_original_versions_and_file_aliases(self):
        for key in ("R", "S"):
            (self.root / key).write_text("identical")
            url = "DOI:10.1000/X" if key == "R" else "https://doi.org/10.1000/x"
            self.save("reading", key, dict(paper(key), source=url), files=self.cli("fingerprint", key)["files"])
        self.task("C1", depends={"R": 1, "S": 1})
        self.cli("save", "R", "--rev", "1", "--next", "待办")
        self.task("C2", depends={"R": 2, "S": 1})
        self.task(depends={"C1": 1, "C2": 1})
        view = self.view()
        self.assertEqual(set(records(view)), {("W", 1), ("C1", 1), ("C2", 1), ("R", 1), ("R", 2), ("S", 1)})
        self.assertEqual(view["shared_inputs"], [dict(id="S", rev=1, references=[
            dict(id="C1", rev=1), dict(id="C2", rev=1)])])
        self.assertEqual(len(view["shared_sources"][0]), 3)
        self.assertEqual({r["path"] for r in view["shared_files"][0]}, {"R", "S"})

    def test_existing_judgments_are_scoped_to_target_basis_not_votes(self):
        self.save("idea", "I", idea())
        self.task(depends={"I": 1})
        for key, source, relation in (("S", "R", "supports"), ("N", "Z", "contradicts")):
            self.save("reading", source, paper(source))
            self.save("signal", key, dict(source_id=source, target_id="I", at="§2", relation=relation,
                      why="核查条件"), depends={source: 1, "I": 1})
        self.save("reading", "Z", paper("new"), rev=1)
        self.save("idea", "I", idea("新预测"), rev=1)
        self.save("signal", "T", dict(source_id="Z", target_id="I", at="§2", relation="investigate",
                  why="待复核"), depends={"Z": 2, "I": 2})
        view = self.view()
        self.assertEqual(set(records(view)), {("W", 1), ("I", 1)})
        self.assertEqual(view["compare_signals"], [dict(target_id="I", target_basis=1,
                         supports=["S"], contradicts=["N"])])
        signals = {r["id"]: r for r in view["current_signals"]}
        self.assertFalse(signals["T"]["same_target_basis"])
        self.assertTrue(signals["N"]["source_basis_changed"])
        self.assertEqual(signals["N"]["source_rev"], 1)
        self.assertFalse(self.view("I")["compare_signals"])
        self.assertEqual(self.view("I", 1)["compare_signals"], view["compare_signals"])

    def test_signal_file_change_without_a_card_edit_and_reverse_lookup(self):
        path = self.root / "table"
        path.write_text("old")
        self.save("reading", "R", paper("alpha"), files=self.cli("fingerprint", "table")["files"])
        self.save("idea", "I", idea(), related=["R"])
        verdict = dict(source_id="R", target_id="I", at="§2", relation="contradicts", why="原始对照不同")
        self.save("signal", "D", verdict, depends={"I": 1, "R": 1})
        self.assertEqual(self.view("I")["current_signals"][0]["source_files"], {"table": "matches"})
        path.write_text("new")
        signal, = self.view("I")["current_signals"]
        self.assertEqual(signal["source_files"], {"table": "changed"})
        self.assertFalse(signal["source_basis_changed"])
        origin = self.view("R")
        self.assertEqual(origin["current_related"], ["I"])
        ref, = origin["current_consumers"]
        self.assertTrue(ref["same_basis"])
        self.assertEqual(ref["assessment"], dict(verdict, target_rev=1))
        path.unlink()
        self.assertEqual(self.view("I")["current_signals"][0]["source_files"], {"table": "unavailable"})

    def test_tested_is_not_supported_and_analysis_stays_with_its_run(self):
        self.save("plan", "P", self.plan())
        self.pilot()
        for key, arm in (("B", "baseline"), ("R", "rerank")):
            self.save("run", key, self.attempt(arm), depends={"P": 1},
                      files=self.cli("fingerprint", f"toy/{arm}.csv")["files"])
        self.task(rows={"效果": question(material(use="tested_by", use_at="分析记录", at="第 2 行"))})
        self.assertFalse(self.view()["current_signals"])
        for i, verdict in enumerate(("against", "mixed", "undetermined", "supports")):
            self.save("analysis", "A", dict(self.analysis(), conclusion=verdict), rev=i, depends={"B": 1, "R": 1})
        self.save("run", "R", self.attempt("rerank", "failed"), rev=1, depends={"P": 1})
        current = {v["id"]: v for v in self.view("R")["current_consumers"]}
        self.assertFalse(current["A"]["same_basis"])
        self.assertEqual(current["A"]["observations"], self.analysis()["runs"][1:])
        for i, verdict in enumerate(("against", "mixed", "undetermined", "supports"), 1):
            graph = records(self.view("A", i))
            self.assertEqual(graph["A", i]["recorded"]["conclusion"], verdict)
            self.assertEqual(graph["A", i]["recorded"]["runs"][1]["role"], "新")
            self.assertEqual(graph["R", 1]["recorded"]["execution"], "completed")
            self.assertTrue(graph["R", 1]["basis_changed"])
            self.assertNotIn("conclusion", graph["P", 1]["recorded"])

    def test_empirical_signal_cannot_close_a_proof_gap(self):
        self.save("theory", "T", theorem())
        self.save("reading", "R", paper("example"))
        self.save("signal", "S", dict(source_id="R", target_id="T", at="§2", relation="supports",
                  why="只有一个算例"), depends={"R": 1, "T": 1})
        view = self.view("T")
        self.assertEqual(view["current_signals"][0]["relation"], "supports")
        self.assertEqual(records(view)["T", 1]["recorded"]["steps"][1]["proof_state"], "gap")
        self.assertTrue(self.cli("route", "T")["blockers"])

    def test_a_cited_lemma_has_its_own_source_and_step(self):
        self.save("reading", "R", paper("lemma"), kind="evidence")
        derivation = theorem("cited")
        derivation["steps"][1]["warrant"] = "R@§2"
        self.save("theory", "T", derivation, depends={"R": 1})
        self.save("reading", "R", paper("another version"), rev=1)
        bound = records(self.view("T"))
        self.assertEqual(bound["T", 1]["recorded"]["steps"][1]["warrant"], "R@§2")
        self.assertEqual(bound["R", 1]["recorded"]["source"], "lemma.md")
        self.assertTrue(bound["R", 1]["basis_changed"])

    def test_related_and_private_branches_are_not_sources(self):
        self.save("reading", "R", paper("not cited"))
        self.save("learning", "L", attempt("hidden", "independent"))
        self.cli("save", "M", "--rev", "0", "--kind", "profile", "--question", "private",
                 "--finding", "secret", "--next", "none")
        self.task(depends={"L": 1}, related=["R", "M"])
        self.task("Q", depends={"M": 1})
        view = self.view()
        self.assertEqual(view["related"], ["R"])
        self.assertEqual(set(records(view)), {("W", 1)})
        self.assertTrue(records(view)["W", 1]["has_excluded_inputs"])
        self.assertNotIn("hidden", str(view))
        self.assertNotIn("secret", str(view))
        self.assertNotIn("not cited", str(view))
        for key in ("L", "M"):
            self.cli("resume", key, "--evidence", code=1)
            self.cli("history", key, "1", "--evidence", code=1)

    def test_invalid_combinations_and_disabled_project(self):
        self.task()
        for args in ((), ("W", "--attempts"), ("W", "--decisions"), ("W", "--materials", "."),
                     ("W", "--offset", "0")):
            self.cli("resume", "--evidence", *args, code=1)
        self.cli("history", "W", "2", "--evidence", code=1)
        self.cli("off")
        self.assertNotIn("evidence", self.cli("resume", "W", "--evidence"))
        self.cli("history", "W", "1", "--evidence", code=1)
