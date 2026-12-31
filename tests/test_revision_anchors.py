"""A past source match is not a present or independent review."""
import json

from test_cards import CardFixture
from test_writing import review, revision


class RevisionAnchorTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.save("review", "V", review())
        self.draft = self.root / "v2.md"

    def revise(self, text, code=0, path="v2.md"):
        (self.root / path).write_text(text)
        data = revision()
        for row in data["responses"]:
            row["target"] = path
        self.save("revision", "X", data, depends={"V": 1},
                  files=self.cli("fingerprint", path)["files"], code=code)

    def test_hidden_edits_do_not_count_as_finished(self):
        for hidden in ("<!--同池命中 4/6-->", "~~同池命中 4/6~~", "<del>同池命中 4/6</del>"):
            self.revise("# 重排变化\n" + hidden, code=1)
        self.revise("重排变化\n% 同池命中 4/6", path="v2.tex", code=1)
        self.revise("重排变化\n比例 5\\% 同池命中 4/6", path="v2.tex")
        self.assertEqual(self.cli("audit", "X")["receipts"][0]["anchor_check"], "source_only")

    def test_ambiguous_and_stale_are_not_clearance(self):
        self.revise("# 重排变化\n同池命中 4/6\n同池命中 4/6")
        before = self.cli("audit", "X", window="B")
        self.assertEqual([r["anchor_check"] for r in before["receipts"]], ["ambiguous", "source_only"])
        self.draft.write_text("移除了原句")
        after = self.cli("audit", "X")
        self.assertEqual([r["anchor_check"] for r in after["receipts"]], ["stale_basis"] * 2)
        self.assertEqual([r["state"] for r in after["receipts"]], ["verified"] * 2)

    def test_revised_mapping_preserves_separately_bound_reply(self):
        (self.root / "batch").write_text("所有请求")
        (self.root / "map").write_text("90/10")
        for name in ("batch", "map"):
            self.cli("save", name, "--rev", "0", "--question", name, "--finding", name, "--next", "核对",
                     "--files", json.dumps(self.cli("fingerprint", name)["files"]))
        self.draft.write_text("两位用户。超时计失败。")
        for key, evidence, issue, at, text in [("G", "map", "S1", "分组", "两位用户"),
                                               ("R", "batch", "S2", "协议", "超时计失败")]:
            question = dict(issue=issue, severity="major", at=at, concern=at,
                            impact="结果表", criterion=text)
            self.save("review", key+"V", dict(review(), issues=[question]))
            reply = dict(issue=issue, response_state="verified", target="v2.md", evidence=evidence,
                         excerpt=text, at=at, reply="见"+at)
            self.save("revision", key, dict(revision(), review_id=key+"V", responses=[reply]),
                      depends={key+"V": 1, evidence: 1}, files=self.cli("fingerprint", "v2.md")["files"])
        (self.root / "map").write_text("50/50")
        self.assertEqual(self.cli("audit", "G", window="A")["receipts"][0]["anchor_check"], "stale_basis")
        self.assertEqual(self.cli("audit", "R", window="B")["receipts"][0]["anchor_check"], "source_only")
