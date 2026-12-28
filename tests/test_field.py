"""Regression cases from the shifted-digits study, independent of sklearn."""
from test_cards import CardFixture
from test_guidance import talk


class FieldTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.cli("save", "W", "--rev", "0", "--question", "斜向迁移吗", "--finding", "待测",
                 "--next", "核对划分")
        self.exercise = dict(task="W", topic="配对单位", material="表1", criterion="解释抽样单位")

    def test_pending_work_survives_overwritten_progress_and_does_not_imply_an_attempt(self):
        cursor = self.cli("board")["cursor"]
        self.save("exercise", "E", self.exercise, depends={"W":1}, question="怎么重抽？")
        self.assertEqual(self.cli("board")["cursor"], cursor)
        self.assertEqual(self.cli("coach")["skills"], [])
        self.cli("save", "W", "--rev", "1", "--next", "核对版本")
        self.cli("save", "W", "--rev", "2", "--next", "已出结果", window="B")
        view = self.cli("resume", window="fresh")
        self.assertEqual(view["active"]["next_step"], "已出结果")
        self.assertEqual(view["exercises"][0]["question"], "怎么重抽？")
        self.assertFalse(view["context"])
        self.assertFalse(view["exercises"][0]["review"])
        self.cli("save", "E", "--rev", "1", "--state", "closed", window="fresh")
        self.assertEqual(self.cli("resume")["stack"], ["W"])
        self.assertEqual(self.cli("resume")["exercises"], [])
        self.cli("save", "E", "--rev", "1", "--state", "open", code=3)

    def test_practice_privacy_and_evidence_change(self):
        self.save("exercise", "bad", self.exercise, code=1)
        self.save("exercise", "E", self.exercise, depends={"W":1})
        self.save("exercise", "bad", dict(self.exercise, task="E"), depends={"E":1}, code=1)
        self.save("meeting", "T", talk(), depends={"E":1}, code=1)
        self.assertTrue(self.cli("audit","E")["records"][0]["private"])
        self.cli("save","W","--rev","1","--finding","改用另一个单位")
        item = self.cli("resume")["exercises"][0]
        self.assertTrue(item["review"])
        self.assertIsNone(item["question"])
        self.cli("settings","--rev","0","--learning","off")
        self.assertFalse(self.cli("resume")["exercises"])
        self.save("exercise","E2",self.exercise,depends={"W":2},code=1)

    def panel(self, a, b, *extra, code=0):
        for path, rows in zip(("a","b"),(a,b)):
            (self.root / path).write_text("id,image,view,cost\n" + rows)
        return self.cli("compare","a","b","--id","id","--metric","cost","--direction","lower",
                        "--scale","raw","--panel","image","view",*extra,code=code)

    def test_panel_distinguishes_changed_views_from_subjects(self):
        a = "1,01,L,2\n2,01,R,2\n3,02,L,2\n4,02,R,2\n"
        b = "3,02,L,1\n4,02,R,1\n2,01,R,1\n1,01,L,3\n"
        r = self.panel(a,b,"--conditions","2","--match","image")
        self.assertEqual([r[k] for k in ("count","wins","losses","ties")], [4,3,1,0])
        self.assertEqual([r["panel"][k] for k in ("count","wins","losses","ties")], [2,1,0,1])
        self.assertEqual(r["panel"]["mean_change"], -0.5)
        self.panel(a,b,"--conditions","4",code=1)
        self.panel(a,b.replace("01,L","02,L"),code=1)

    def test_panel_checks_duplicate_and_missing_conditions_even_if_both_inputs_agree(self):
        for rows in ("1,a,L,1\n2,a,L,1\n3,a,R,1\n", "1,a,L,1\n2,a,R,1\n3,b,L,1\n",
                     "1,a,L,1\n2,b,L,1\n", "1,a,L,1\n2,a,R,1\n3,b,L,1\n4,b,X,1\n"):
            self.panel(rows, rows, code=1)
