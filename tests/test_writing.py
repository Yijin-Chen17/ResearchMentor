"""End-to-end tests for writing, figure exports and revision receipts."""
import csv
import importlib.util
import json
import os
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from test_experiments import PilotFixture


def review():
    issues = [dict(issue="S1", severity="major", at="摘要", concern="5/6 归因错误",
                   impact="误读深度", criterion="同池复算"),
              dict(issue="S2", severity="blocking", at="题目", concern="未测延迟",
                   impact="不能主张加速", criterion="去掉速度承诺")]
    return dict(review_type="simulated", scope="v1", summary="分析回退", issues=issues)


def revision():
    return dict(review_id="V", round="1", remaining="无", responses=[
        dict(issue=key, response_state="verified", evidence="六条配对记录", target="v2.md",
             at=at, excerpt=text, reply="已收缩主张") for key, at, text in
        [("S1", "摘要", "同池命中 4/6"), ("S2", "题目", "重排变化")]])


class WritingTests(PilotFixture):
    def setUp(self):
        super().setUp()
        (self.root / "v1.md").write_text("更快的重排，命中5/6")
        (self.root / "v2.md").write_text("# 重排变化\n同池命中 4/6")
        self.old = self.cli("fingerprint", "v1.md")["files"]
        self.new = self.cli("fingerprint", "v2.md")["files"]

    def test_across_windows_paper_review_revision_and_drift(self):
        self.save("claim", "C", dict(statement="5/6", prior="未查新", support="pending",
                  basis="待复算", limit="深度不明", rewrite="暂缓"), kind="evidence")
        self.save("paper", "P", dict(reader="复现者", problem="误伤", story="逐对比较",
                  boundary="仅案例", sections=[dict(at="摘要", question="提高多少",
                  evidence="需核", draft="检查同池结果")]), depends={"C": 1}, files=self.old)
        self.save("review", "V", review(), depends={"P": 1}, files=self.old)
        self.assertEqual(self.cli("back")["note"]["id"], "P")
        self.assertIn("未测延迟", self.cli("report", "V", window="B"))
        payload = self.cli("schema", "revision")
        payload.update(data=revision(), files=self.new, depends={"V": 1}, state="closed")
        self.cli("card", "revision", "X", "--rev", "0", payload=payload, window="B")
        self.assertIn("原句已核", self.cli("report", "X"))
        (self.root / "v2.md").write_text("内容已变化")
        self.assertIn("待复核", self.cli("report", "X", window="C"))
        self.assertNotIn("待复核", self.cli("report", "V"))

    def test_review_coverage_and_excerpt_checks(self):
        duplicate = review()
        duplicate["issues"][1]["issue"] = "S1"
        self.save("review", "V", duplicate, code=1)
        self.save("review", "V", review())
        for mode in ("omitted", "duplicate", "unknown", "wrongquote", "missingfile", "wrongtype"):
            with self.subTest(mode=mode):
                data = revision()
                rows = data["responses"]
                if mode == "omitted":
                    rows.pop()
                elif mode == "duplicate":
                    rows[1]["issue"] = "S1"
                elif mode == "unknown":
                    rows[0]["issue"] = "S3"
                elif mode == "wrongquote":
                    rows[0]["excerpt"] = "已补充计时"
                elif mode == "missingfile":
                    rows[0]["target"] = "other.md"
                else:
                    data["review_id"] = "Other"
                self.save("revision", "X", data, depends={"V": 1}, files=self.new, code=1)
        self.save("review", "clean", dict(review(), issues=[], review_type="received"))
        self.assertIn("本轮未发现", self.cli("report", "clean"))

    def test_reopen_and_prevent_false_closure(self):
        self.save("review", "V", review(), kind="evidence")
        data = revision()
        data["responses"][1].update(response_state="in_progress", reply="待补测")
        self.save("revision", "X", data, depends={"V": 1}, files=self.new)
        self.cli("save", "X", "--rev", "1", "--state", "closed", code=1)
        self.cli("save", "X", "--rev", "1", "--state", "parked")
        self.save("revision", "X", revision(), rev=2, state="closed")
        self.save("review", "V", dict(review(), summary="新增疑问"), rev=1)
        self.assertIn("待复核", self.cli("report", "X"))
        self.cli("save", "X", "--rev", "3", "--state", "open")

    def test_claim_needs_appropriate_evidence(self):
        data = dict(statement="提高", prior="未查", support="effect", basis="同池对照",
                    limit="六条查询", rewrite="样本内提高")
        self.save("claim", "C", data, files=self.new, code=1)
        self.save("claim", "C", dict(data, support="observation"), code=1)
        self.pilot()
        result = self.compare()
        for key, arm in [("B", "baseline"), ("R", "rerank")]:
            path = f"toy/{arm}.csv"
            self.save("run", key, dict(plan="?", arm=arm, execution="completed", command="pilot",
                      environment="CPU", inputs="教学数据", artifact=path, checks="同池"),
                      files={path: result["files"][path]})
        analysis = dict(metric="hit", contrast="+1/6", uncertainty="描述", quality="comparable",
                        conclusion="supports", limit="不推广", runs=[
                            dict(run="B", role="基线", observed="3/6"),
                            dict(run="R", role="重排", observed="4/6")])
        self.save("analysis", "A", analysis, depends={"B": 1, "R": 1})
        self.save("claim", "C", data, depends={"A": 1})
        self.save("analysis", "A", dict(analysis, quality="confounded",
                                        conclusion="undetermined"), rev=1)
        self.assertIn("待复核", self.cli("report", "C"))
        self.save("claim", "C", data, depends={"A": 2}, rev=1, code=1)
        self.save("claim", "C", dict(data, support="observation", rewrite="仅描述"),
                  depends={"A": 2}, rev=1)

    def test_figure_requires_source_and_output(self):
        data = dict(purpose="看回退", source="缺", encoding="逐对点图",
                    artifact="chart.svg", caption="逐查询", inspection="待查")
        self.save("figure", "F", data, files=self.new, code=1)
        (self.root / "chart.svg").write_text("<svg/>")
        self.save("figure", "F", data, files=self.cli("fingerprint", "chart.svg")["files"], code=1)

    def plot(self, out="fig", candidate="rerank", code=0):
        return self.cli("plot", "toy/baseline.csv", f"toy/{candidate}.csv",
                        "--id", "qid", "--metric", "hit", "--direction", "higher",
                        "--scale", "fraction", "--match", "split", "depth", "truth", "candidates",
                        "--out", out, "--labels", "Original", "Rerank", "--measure", "Hit@1", code=code)

    def test_plot_rejects_unsafe_paths_and_unpaired_inputs(self):
        self.pilot()
        for path in ["../escape", ".git/plot", ".research-mentor/plot", "toy"]:
            self.plot(path, code=1)
        self.assertIn("mismatch", self.plot(candidate="deeper", code=1)["detail"])
        self.assertFalse((self.root / "fig").exists())

    @unittest.skipUnless(importlib.util.find_spec("matplotlib"), "Optional Matplotlib unavailable")
    def test_render_and_link_figures(self):
        self.pilot()
        with patch.dict(os.environ, MPLCONFIGDIR=str(self.root / "mpl")):
            out = self.plot()
            self.plot(code=1)
            folder = self.root / "fig"
            self.assertEqual(len(out["outputs"]), 5)
            self.assertTrue((folder / "change.pdf").read_bytes().startswith(b"%PDF"))
            self.assertTrue((folder / "change.png").read_bytes().startswith(b"\x89PNG"))
            self.assertTrue(ElementTree.parse(folder / "change.svg").getroot().tag.endswith("svg"))
            with (folder / "pairs.csv").open() as f:
                pairs = list(csv.DictReader(f))
            self.assertEqual(pairs[1]["id"], "q2")
            self.assertEqual(float(pairs[1]["change"]), -100)
            summary = json.loads((folder / "summary.json").read_text())
            self.assertEqual(summary["files"], self.compare()["files"])
            self.save("figure", "F", dict(purpose="误伤", source="pilot",
                      encoding="逐对差", artifact="fig/change.svg", caption="六条输入",
                      inspection="已核数值"), files=out["files"])
            for name in ["baseline", "rerank"]:
                path = self.root / f"toy/{name}.csv"
                rows = path.read_text().splitlines()
                path.write_text("\n".join([rows[0]] + [rows[1].replace("q1", f"i{i}") for i in range(21)]))
            self.assertIn("待复核", self.cli("report", "F"))
            self.assertEqual(self.plot("large")["chart"], "empirical CDF")
