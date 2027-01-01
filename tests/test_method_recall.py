"""Test located method recall through the student CLI, not an inferred learning score."""
import hashlib
import json
from pathlib import Path
from runpy import run_path

from test_cards import CardFixture

EXAMPLE = Path(__file__).resolve().parents[1] / "docs/examples/method-recall"
example = run_path(str(EXAMPLE / "prepare.py"))


def sample():
    return example["reading"](True)["data"]


class MethodRecallTests(CardFixture):
    def methods(self, *terms, field="检索", limit=5, window="B", code=0):
        return self.cli("methods", "--domain", field, "--limit", str(limit),
                        *(part for term in terms for part in ("--term", term)), window=window, code=code)

    def test_old_readings_and_abstracts_never_become_located_operations(self):
        old = example["reading"](False)["data"]
        self.save("reading", "P", old, kind="evidence")
        self.assertNotIn("methods", self.cli("schema", "reading")["data"])
        self.assertIn("methods", self.cli("schema", "reading", "--extended")["data"])
        old.update(access="abstract")
        old["evidence"][0]["level"] = "abstract"
        self.save("reading", "Q", old, kind="evidence")
        found = self.methods("组大小")["groups"]
        self.assertEqual(found["legacy"]["hits"][0]["locations"], ["§3 表注"])
        self.assertEqual(found["leads"]["hits"][0]["locations"], [])
        self.assertEqual(found["same"]["total"] + found["other"]["total"], 0)
        self.assertFalse(self.methods("不存在的词")["groups"]["legacy"]["hits"])

    def test_body_location_required_and_partial_or_duplicate_rows_fail(self):
        data = sample()
        row = data["methods"][0]
        for rows in ([], [row, row], [dict(row, at="图7")], [dict(row, unit="?")],
                     [dict(row, operation=" ")], [{"at": "§3 表注"}], ["摘要"], [dict(row, invented="x")]):
            with self.subTest(rows=rows):
                self.save("reading", "P", dict(data, methods=rows), kind="evidence", code=1)
        data["evidence"][0]["level"] = "abstract"
        self.save("reading", "P", data, kind="evidence", code=1)
        self.assertFalse(self.methods()["groups"]["same"]["hits"])
        self.methods("   ", code=1)
        self.methods(field="?", code=1)
        self.methods(limit=0, code=1)

    def test_direction_variants_and_corrected_files_remain_separate_across_windows(self):
        self.cli("save", "L", "--rev", "0", "--question", "在读表注", "--finding", "方法已核",
                 "--next", "回到图二", "--location", "图二第一个点")
        path = self.root / "paper.md"
        path.write_text("v2")
        files = self.cli("fingerprint", path.name)["files"]
        data = dict(sample(), source=path.name)
        data["methods"].append(dict(data["methods"][0], purpose="错误计数", operation="场景内分组 | 统计"))
        self.save("reading", "P", data, kind="evidence", files=files)
        self.save("idea", "I", self.idea_data(), depends={"P": 1}, window="B")
        other = sample()
        other["methods"][0]["domain"] = "检索"
        self.save("reading", "R", other, kind="evidence", window="C")
        self.assertIn(r"场景内分组 \| 统计", self.cli("report", "P"))
        before = self.cli("resume", window="B")["active"]
        found = self.methods("分组", "重复观测", "组大小", limit=1)["groups"]
        self.assertEqual(found["same"]["hits"][0]["id"], "R")
        self.assertEqual(found["other"]["total"], 2)
        item, = found["other"]["hits"]
        self.assertEqual((item["bound_files"], item["version"], item["rev"]), (["paper.md"], "修订版 v2", 1))
        self.assertEqual(self.methods("分组")["groups"]["other"]["hits"][0]["row"], 2)
        self.assertEqual(self.methods(field="图像分类")["groups"]["same"]["total"], 2)
        self.assertEqual(self.cli("resume", window="B")["active"], before)
        first = self.cli("resume")["active"]
        self.assertEqual((first["id"], first["location"]), ("L", "图二第一个点"))
        path.write_text("corrected")
        updated = self.methods()
        self.assertEqual(updated["excluded"], ["P"])
        self.assertEqual(updated["groups"]["other"]["hits"], [])
        self.assertTrue(self.cli("resume", "I")["note"]["review"])
        self.assertFalse(self.cli("resume", "R")["note"]["review"])
        data["version"] = "v3"
        self.save("reading", "P", data, kind="evidence", rev=1,
                  files=self.cli("fingerprint", "paper.md")["files"])
        self.assertEqual(self.methods()["groups"]["other"]["hits"][0]["rev"], 2)
        self.assertTrue(self.cli("resume", "I")["note"]["review"])

    def test_alias_normalization_preserves_distinct_operations_and_inactive_scope(self):
        for key, purpose in (("P", "paired score"), ("Q", "unpaired score")):
            data = sample()
            data["methods"][0].update(domain="Image-Retrieval", purpose=purpose)
            self.save("reading", key, data, kind="evidence")
        rows = self.methods("ＰＡＩＲＥＤ", "paired", field="image retrieval")["groups"]["same"]["hits"]
        self.assertEqual([r["id"] for r in rows], ["P"])
        self.assertEqual(len(rows[0]["matched"]), 1)
        self.assertEqual(self.methods("score")["groups"]["other"]["total"], 2)
        self.cli("off")
        self.methods(code=1)

    @staticmethod
    def idea_data():
        return dict(origin="图像精读", value="核权重", hypothesis="选择反转", rival="偶然",
                    prediction="新批次仍反转", test="换批次", falsifier="独立样本同向", budget="待核")

    def test_isolated_cases_match_the_actual_inputs(self):
        trials = [json.loads(line) for line in (EXAMPLE / "replies.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual({r["case"] for r in trials}, set(example["NOTES"]) | {"shift"})
        for i, trial in enumerate(trials):
            folder = self.root / str(i)
            example["generate"](folder, trial["case"], trial["version"] not in ("before", "legacy"))
            digests = {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in folder.rglob("*") if p.is_file()}
            digest = hashlib.sha256(json.dumps(digests, sort_keys=True).encode()).hexdigest()
            self.assertEqual((example["PROMPT"], digest), (trial["prompt"], trial["materials"]))
