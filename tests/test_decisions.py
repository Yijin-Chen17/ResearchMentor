"""Decision recovery across independent CLI processes over fictional projects."""
import json

from test_cards import CardFixture
from test_guidance import attempt, direction
from test_research import contract, idea


def source(status="confirmed", at="讨论记录第 1 行", **fields):
    origin = "mentor" if status == "advice" else "user_turn"
    result = dict(status=status, at=at, scope="开发集一轮", proposed_by="mentor", source=origin)
    result.update(fields)
    return result


class DecisionTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.intent = dict(origin="material", at="计划第一段",
                           inquiries={"批次": dict(question="选哪一批"), "方向": dict(question="主线是什么")})
        self.cli("save", "T", "--rev", "0", "--question", "检索", "--finding", "原计划",
                 "--next", "对照", "--intent", json.dumps(self.intent))
        self.target = dict(id="T", rev=1, inquiry="批次")

    def record(self, key, status="confirmed", *, rev=0, finding="只试 J", window="A",
               at="讨论记录第 1 行", code=0, args=(), **fields):
        fields.setdefault("target", self.target)
        event = source(status, at, **fields)
        return self.cli("save", key, "--rev", str(rev), "--kind", "decision", "--question", "是否试 J",
                        "--finding", finding, "--next", "核原件", "--decision", json.dumps(event), *args,
                        code=code, window=window)

    def view(self, key="T", window="B"):
        return self.cli("resume", key, "--decisions", window=window)["decisions"]

    def test_original_scope_and_partial_response_survive_task_switches(self):
        self.record("P", "advice", finding="建议换主线", target=dict(self.target, inquiry="方向"))
        self.record("C", "confirmed", at="本人回复第一句", args=("--reason", "等设备"))
        self.record("B", "delegated", finding="导师选 dev-b2", at="本人回复第二句",
                    limit="一小时，只选开发集批次")
        self.cli("save", "W", "--rev", "0", "--question", "引言", "--finding", "未完", "--next", "改首段")
        db = self.root / ".research-mentor/memory.sqlite3"
        before = db.read_bytes()
        result = self.view()
        self.assertEqual(result["compare"], [["B", "C"]])
        rows = {r["id"]: r["timeline"][-1] for r in result["records"]}
        self.assertEqual(rows["P"]["status"], "advice")
        self.assertIsNone(rows["P"]["decided_by"])
        self.assertEqual(rows["C"]["decided_by"], "researcher")
        self.assertEqual(rows["C"]["provenance"]["proposed_by"], "mentor")
        self.assertEqual(rows["B"]["decided_by"], "mentor")
        self.assertEqual(rows["B"]["provenance"]["limit"], "一小时，只选开发集批次")
        self.assertEqual(self.cli("resume", window="A")["stack"], ["T", "W"])
        self.assertEqual(self.cli("resume", window="B")["stack"], [])
        self.assertEqual(self.cli("resume", "T")["note"]["next_step"], "对照")
        self.assertEqual(before, db.read_bytes())

    def test_changes_do_not_rewrite_reasons_or_lift_a_prior_stop(self):
        self.record("D", "advice", args=("--reason", "预计成本低"))
        self.record("D", "intent", rev=1, at="讨论第 2 行")
        self.record("D", "confirmed", rev=2, at="讨论第 3 行", decided_at="2026-08-03",
                    alternative="继续 I", affects="只涉及开发集", args=("--reason", "只剩一小时"))
        self.cli("save", "D", "--rev", "3", "--next", "查原表", window="C")
        self.record("D", "paused", rev=4, at="讨论第 4 行", finding="暂停 J", revisit="设备恢复",
                    args=("--reason", "集群排队"), window="B")
        self.record("D", "withdrawn", rev=5, at="讨论第 5 行", finding="撤回 J", window="C")
        self.cli("save", "D", "--rev", "6", "--state", "closed")
        record, = self.view()["records"]
        self.assertEqual(record["rev"], 7)
        rows = record["timeline"]
        self.assertEqual([r["rev"] for r in rows], [1, 2, 3, 5, 6])
        self.assertEqual([r["status"] for r in rows], ["advice", "intent", "confirmed", "paused", "withdrawn"])
        self.assertEqual([r["reason"] for r in rows], ["预计成本低", None, "只剩一小时", "集群排队", None])
        self.assertEqual(rows[3]["provenance"]["revisit"], "设备恢复")
        self.assertIn("status", rows[-1]["changed"])
        self.assertEqual(self.cli("history", "D", "3")["historical"]["decision"]["alternative"], "继续 I")
        self.record("D", "confirmed", rev=5, code=3)

    def test_reject_fabricated_authority_while_accepting_unresolved_reports(self):
        for mode in ("confirmed", "delegated", "paused", "rejected", "withdrawn", "intent"):
            for origin in ("report", "artifact", "mentor"):
                self.record("F", mode, source=origin, limit="一小时", code=1)
        self.record("F", "delegated", code=1)
        self.record("F", "unresolved", source="report", proposed_by="unknown")
        self.record("G", "conflict", source="artifact", at="论文和摘要互相矛盾")
        self.assertTrue(all(r["timeline"][0]["decided_by"] is None for r in self.view()["records"]))

    def test_cannot_reuse_confirmation_or_swap_inquiry(self):
        self.record("D")
        self.cli("save", "D", "--rev", "1", "--finding", "全部切换", code=1)
        self.record("D", rev=1, scope="所有评测", code=1)
        self.record("D", rev=1, finding="全部切换", code=1)
        self.record("D", rev=1, at="新消息", target=dict(self.target, inquiry="方向"), code=1)
        self.record("D", "advice", rev=1, at="新消息", code=1)
        self.record("D", rev=1, scope="新批准范围", at="新消息", source="user_record")
        self.assertIn("scope", self.view("D")["records"][0]["timeline"][-1]["changed"])

    def test_inquiry_edits_and_stale_evidence_are_not_retroactive(self):
        (self.root / "source").write_text("原始测量")
        files = self.cli("fingerprint", "source")["files"]
        self.record("D", args=("--files", json.dumps(files)))
        self.intent["inquiries"]["方向"]["question"] = "另一方向"
        self.cli("save", "T", "--rev", "1", "--intent", json.dumps(self.intent))
        self.assertFalse(self.view()["records"][0]["review"])
        self.intent["inquiries"]["批次"]["question"] = "换到测试集"
        self.cli("save", "T", "--rev", "2", "--intent", json.dumps(self.intent), window="C")
        (self.root / "source").unlink()
        row, = self.view()["records"]
        self.assertIn("inquiry_changed", row["review"])
        self.assertIn("source: unavailable", row["review"])
        self.assertEqual(row["timeline"][0]["status"], "confirmed")
        self.assertEqual(row["timeline"][0]["provenance"]["target"], self.target)
        self.assertFalse(self.cli("resume", "T")["note"]["review"])

    def test_legacy_labels_and_closed_records_have_no_presumed_confirmation(self):
        self.save("idea", "I", idea())
        self.save("idea", "J", idea("延迟降低"))
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1})
        self.cli("save", "D", "--kind", "decision", "--rev", "0", "--question", "改线",
                 "--finding", "已同意", "--reason", "转述", "--state", "closed",
                 "--next", "复查", "--related", '["K"]')
        linked, original = self.view("K")["records"]
        self.assertEqual(linked["links"], ["related"])
        self.assertEqual(original["timeline"][0]["declared_authority"], "researcher")
        for record in (linked, original):
            self.assertEqual(record["timeline"][0]["status"], "unverified")
            self.assertIsNone(record["timeline"][0]["decided_by"])
        self.assertEqual(self.cli("portfolio", "K")["primary"], "I")

    def test_contract_switch_is_bound_to_original_choice_and_budget(self):
        self.save("idea", "I", idea())
        self.save("idea", "J", idea("延迟降低"))
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1}, decision=source("advice"), code=1)
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1}, decision=source())
        self.cli("save", "W", "--rev", "0", "--question", "写稿", "--finding", "初稿",
                 "--next", "结论", "--depends", '{"K":1}')
        self.save("contract", "K", dict(contract(), spent="3"), rev=1)
        pivot = dict(contract(), primary="J", spent="4", change="匹配后无优势，改查时延")
        self.save("contract", "K", pivot, rev=2, code=1)
        self.save("contract", "K", pivot, rev=2, decision=source(), code=1)
        self.save("contract", "K", pivot, rev=2, decision=source(at="本人转向决定"), window="C")
        current, = self.view("W")["records"]
        self.assertEqual(current["bound"], [dict(rev=1, basis=1, changed=True)])
        self.assertEqual([r["contract"]["primary"] for r in current["timeline"]], ["I", "I", "J"])
        self.assertEqual(current["timeline"][-1]["contract"]["spent"], "4")
        self.assertEqual(current["timeline"][1]["changed"], ["spent"])
        self.assertFalse(current["timeline"][1]["choice_changed"])
        self.assertTrue(current["timeline"][2]["choice_changed"])
        self.assertIn("primary", current["timeline"][-1]["changed"])
        self.assertEqual(self.cli("portfolio", "K")["remaining"], 4)

    def test_contract_target_and_sourcing_without_new_evidence_edge(self):
        self.save("idea", "I", idea())
        self.save("idea", "J", idea("延迟降低"))
        self.save("contract", "K", contract(), depends={"I": 1, "J": 1}, decision=source())
        intent = dict(self.intent, purpose="核方向", targets={"K": dict(rev=1, ideas=["I"])})
        self.cli("save", "T", "--rev", "1", "--intent", json.dumps(intent))
        linked, = self.view()["records"]
        self.assertEqual(linked["links"], ["contract"])
        self.assertFalse(linked["bound"][0]["changed"])
        self.assertEqual(self.cli("resume", "T")["note"]["depends"], {})
        self.save("idea", "I", idea("不同的预测"), rev=1)
        self.assertTrue(self.view()["records"][0]["review"])
        updated = dict(contract(), change="主张已改")
        self.save("contract", "K", updated, rev=1, depends={"I": 2, "J": 1}, decision=source(), code=1)
        self.save("contract", "K", updated, rev=1, depends={"I": 2, "J": 1}, decision=source(at="重新确认"))
        latest, = self.view()["records"]
        self.assertTrue(latest["bound"][0]["changed"])
        self.assertTrue(latest["timeline"][-1]["choice_changed"])

    def test_direction_advice_and_personal_response_are_distinct(self):
        self.save("direction", "A", direction("pause"), decision=source("advice", target=self.target))
        self.record("R", "rejected", at="本人不采纳", finding="不同意暂停")
        items = self.view()["records"]
        self.assertEqual(items[0]["timeline"][0]["direction"]["stop_rule"], "新数据到达再考虑")
        self.assertEqual(items[0]["timeline"][0]["status"], "advice")
        self.assertEqual(items[1]["timeline"][0]["status"], "rejected")
        self.assertEqual(self.cli("resume")["stack"], ["T"])

    def test_boundaries_invalid_payloads_and_disabled_project(self):
        self.save("learning", "L", attempt("私人材料", "independent"))
        for target in (dict(id="L", rev=1), dict(id="T", rev=True), dict(self.target, inquiry="不存在"),
                       dict(id="T", rev=99), dict(id="D", rev=1), [], {}):
            self.record("D", target=target, code=1)
        for patch in (dict(at="?"), dict(status="done"), dict(decided_at="2026-13-09"),
                      dict(proposed_by="robot"), dict(scope=""), dict(unknown="x")):
            self.record("D", code=1, **patch)
        self.record("D", args=("--depends", '{"L":1}'), code=1)
        self.cli("save", "T", "--rev", "1", "--decision", json.dumps(source()), code=1)
        self.cli("resume", "L", "--decisions", code=1)
        self.cli("resume", "--decisions", code=1)
        self.cli("resume", "T", "--decisions", "--attempts", code=1)
        self.cli("resume", "T", "--decisions", "--materials", ".", code=1)
        self.assertEqual(self.view()["records"], [])
        self.cli("off")
        self.assertNotIn("decisions", self.cli("resume", "T", "--decisions"))
