"""Check source identity, historical provenance and numerical counterexamples via CLI."""
import csv
import shutil

from test_cards import CLI, CardFixture
from test_guidance import attempt
from test_writing import review, revision


def reading(source, level="body"):
    return dict(title="文本样例", source=source, version="初稿",
                access="full" if level == "body" else "abstract", method="按组比较",
                evidence=[dict(at="表1", level=level, claim="平均变化", observation="4/6", limit="小样本")])


class EvidenceTests(CardFixture):
    def test_matrix_keeps_versions_and_quarantines_drift(self):
        src = self.root / "paper"
        src.write_text("初稿")
        self.save("reading", "P", reading("arXiv:2501.12345v1"), files=self.cli("fingerprint", "paper")["files"])
        self.save("reading", "Q", reading("https://arxiv.org/pdf/2501.12345v2.pdf", "abstract"))
        self.save("reading", "R", reading("doi:10.1000/ABC"))
        self.save("reading", "S", reading("https://doi.org/10.1000/abc"))
        result = self.cli("matrix", "P", "Q", "R", "S")
        self.assertEqual(result["shared_sources"], [["P", "Q"], ["R", "S"]])
        self.assertEqual([p["body_locations"] for p in result["papers"][:2]], [["表1"], []])
        self.assertEqual(self.cli("audit", "Q")["findings"][0]["code"], "no_body")
        src.write_text("新稿")
        old = self.cli("matrix", "P")["papers"][0]
        self.assertTrue(old["review"])
        self.assertIsNone(old["method"])
        self.assertEqual(old["evidence"], [])
        self.cli("matrix", "P", "P", code=1)

    def test_audit_uses_cited_version_not_replacement_or_navigation(self):
        def save(key, rev, **extra):
            self.cli("save", key, "--rev", str(rev), "--question", "依据", "--finding", key,
                     "--next", "回原文", *[v for k, x in extra.items() for v in ("--"+k, x)])
        save("OLD", 0)
        save("NEW", 0)
        save("C", 0, depends='{"OLD":1}')
        save("W", 0, depends='{"C":1}', related='["NEW"]')
        self.cli("save", "C", "--rev", "1", "--next", "另一处")
        self.assertEqual(self.cli("audit", "W")["findings"], [])
        save("C", 2, depends='{"NEW":1}')
        stack = self.cli("resume")["stack"]
        result = self.cli("audit", "W")
        self.assertEqual([(n["id"], n["rev"]) for n in result["records"]], [("OLD",1),("C",1),("W",1)])
        self.assertEqual([f["code"] for f in result["findings"]], ["superseded", "stale"])
        self.assertEqual(self.cli("resume")["stack"], stack)
        self.cli("matrix", "W", code=1)

    def test_duplicate_bytes_are_a_warning_not_a_verdict(self):
        ids = ["A", "B"]
        for key in ids:
            (self.root / key).write_text("same content")
            self.save("run", key, dict(plan="?", arm=key, execution="completed", command="test",
                      environment="CPU", inputs="合成", artifact=key, checks="两条"),
                      files=self.cli("fingerprint", key)["files"])
        self.save("analysis", "Z", dict(metric="hit", contrast="0", uncertainty="未知", quality="comparable",
                  conclusion="undetermined", limit="仅两条", runs=[dict(run=k, role=k, observed="1") for k in ids]),
                  depends={"A":1,"B":1})
        result = self.cli("audit", "Z", window="B")
        self.assertEqual([r["items"] for r in result["findings"] if r["code"] == "same_bytes"], [ids])
        (self.root / "A").write_text("changed")
        self.assertEqual([r["id"] for r in self.cli("audit", "Z")["findings"] if r["code"] == "stale"], ["A", "Z"])

    def test_revision_receipts_use_original_criteria(self):
        self.save("review", "V", review())
        data = revision()
        data["responses"][0]["response_state"] = "defended"
        data["responses"][1]["response_state"] = "in_progress"
        data["responses"].reverse()
        self.save("revision", "X", data, depends={"V":1})
        result = self.cli("audit", "X")
        self.assertEqual(result["receipts"][0]["criterion"], "去掉速度承诺")
        self.assertEqual(result["receipts"][1]["state"], "defended")
        self.assertEqual({f["code"] for f in result["findings"]}, {"draft_version","defense","unresolved"})

    def test_error_recurrence_and_private_record_boundary(self):
        for k in "ABCD":
            self.save("learning", k, attempt(k, "miss", "分母") if k in "AB" else attempt(k, "independent"))
        pattern = self.cli("coach")["skills"][0]["patterns"][0]
        self.assertEqual(pattern, dict(slip="分母", examples=["B", "A"], independent_since=["D", "C"]))
        self.assertEqual(self.cli("audit", "A")["records"], [dict(id="A", rev=1, private=True)])
        self.cli("off")
        for cmd in ("matrix", "audit"):
            self.cli(cmd, "A", code=1)

    def compare(self, expected, code=0):
        return self.cli("compare", "a", "b", "--id", "id", "--metric", "hit", "--scale", "fraction",
                        "--direction", "higher", "--group", "site", "--expect-change", expected, code=code)

    def test_group_harm_hidden_by_overall_gain_and_display_precision(self):
        (self.root / "a").write_text("id,hit,site\n1,0,a\n2,0,a\n3,1,b\n")
        (self.root / "b").write_text("id,hit,site\n3,0,b\n2,1,a\n1,1,a\n")
        result = self.compare("+33.33")
        self.assertTrue(result["change_check"]["matches"])
        self.assertEqual(result["matched"], ["site"])
        self.assertEqual([(r["value"],r["mean_change"],r["count"]) for r in result["groups"]],
                         [("a",100,2),("b",-100,1)])
        self.assertFalse(self.compare("33.34")["change_check"]["matches"])
        self.compare("33%", code=1)
        (self.root / "b").write_text("id,hit,site\n1,1,b\n2,1,a\n3,0,b\n")
        self.assertIn("Control mismatch", self.compare("33", code=1)["detail"])

    def test_signed_tie_and_zero(self):
        (self.root / "a").write_text("id,hit,site\n1,0.10005,a\n")
        (self.root / "b").write_text("id,hit,site\n1,0.1,a\n")
        self.assertTrue(self.compare("-0.01")["change_check"]["matches"])
        self.assertEqual(self.compare("0.0")["change_check"]["calculated"], "0.0")

    def test_worked_example_recompute_labels_and_weighting_reversal(self):
        folder = CLI.parents[1] / "assets/slices"
        for src in ("original.csv", "revised.csv"):
            shutil.copyfile(folder / src, self.root / src)
            with (self.root / src).open() as f:
                for row in csv.DictReader(f):
                    self.assertEqual(row["label"] == row["reference"], bool(int(row["hit"])))
        result = self.cli("compare", "original.csv", "revised.csv", "--id", "id", "--metric", "hit",
                          "--scale", "fraction", "--direction", "higher", "--group", "length",
                          "--match", "reference", "--expect-change", "12.5")
        self.assertTrue(result["change_check"]["matches"])
        self.assertEqual(result["regressed_examples"][0]["id"], "t8")
        self.assertAlmostEqual(result["equal_group_mean_change"], -100/12)
