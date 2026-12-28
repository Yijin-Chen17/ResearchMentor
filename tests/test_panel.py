"""Exercise isolated review packets and coordinator windows with synthetic receipts."""
import json
from concurrent.futures import ThreadPoolExecutor

from test_cards import CLI, CardFixture
from test_discovery import comparison, paper, value
from test_research import idea, contract


AUTHOR = dict(actor="writer", context="author-A", family="codex")


def point(quote="4/6", **edits):
    return dict(dict(source="S1", quote=quote, concern="对照条件不同", severity="major",
                     criterion="写出同池重排命中"), **edits)


def reply(packet, context="first", *, issues=None, outcomes=None, missed=None, quote="4/6", **options):
    attack = packet["role"] == "attack"
    data = dict(token=packet["token"], actor="critic" if attack else "chair",
                context=context, family="Claude" if attack else "human",
                access="blind", read=list(packet["sources"]), complete=True, memo="主要论证")
    if attack:
        data["points"] = [point(quote)] if issues is None else issues
    else:
        outcomes = outcomes or {}
        data.update(source="S1", quote=quote, missed=missed or [], rulings=[
            dict(issue=k, source="S1", quote=quote, verdict=outcomes.get(k, "answered"),
                 reason="当前表格", action="补充同池对照") for k in packet["issues"]])
    return dict(data, **options)


class PanelTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.file = "author-personal-name.md"
        self.draft(1, "总体4/6，全部提升")
        self.opening = dict(AUTHOR, target="writer-note", version=1, files=[self.file], scope="paper", limit=3)

    def draft(self, rev, text):
        (self.root / self.file).write_text(text)
        self.cli("save", "writer-note", "--rev", str(rev-1), "--question", "作者自评",
                 "--finding", "作者看法绝不能进包", "--next", "修改", "--location", "第六段",
                 "--files", json.dumps(self.cli("fingerprint", self.file)["files"]), window="writer")

    def panel(self, action="show", rev=None, payload=None, window="desk", code=0):
        extra = [] if rev is None else ["--rev", str(rev)]
        return self.cli("panel", "K", action, *extra, payload=payload, window=window, code=code)

    def start(self, **changes):
        return self.panel("open", 0, dict(self.opening, **changes))

    def submit(self, rev, context, **options):
        p = self.panel("packet", rev)
        return self.panel(p["role"], rev, reply(p, context, **options))

    def revise(self, rev, version, ids, **kwargs):
        body = dict(AUTHOR, files=[self.file], version=version, changes=[
            dict(issue=k, action="作者私有修改说明", test="对照结果表") for k in ids])
        return self.panel("revise", rev, body, **kwargs)

    def test_blind_packets_preserve_criteria_across_three_windows_and_catch_regression(self):
        self.cli("save","other","--rev","0","--question","插入查新","--finding","待查","--next","读稿",
                 window="writer")
        self.start()
        self.cli("save", "writer-note", "--rev", "1", "--next", "另一处", "--background", window="lab")
        before = self.cli("resume",window="writer")["stack"]
        p = self.panel("packet", 1, window="lab")
        self.assertEqual(p["sources"], {"S1":"总体4/6，全部提升"})
        for secret in (str(self.root), self.file, "作者看法", "writer-note", "第六段", "author-A"):
            self.assertNotIn(secret, json.dumps(p, ensure_ascii=False))
        issues = [point(), point("全部提升", criterion="删除全称", severity="blocking")]
        self.submit(1, "review-1", issues=issues, memo="最强反对意见")
        chair = self.panel("packet", 2, window="writer")
        self.assertEqual(chair["attack"], "最强反对意见")
        self.assertNotIn("review-1", str(chair))
        self.assertEqual(self.cli("resume", window="fresh")["panels"][0]["pending"], ["R1.1","R1.2"])
        r = self.submit(2, "chair-1", outcomes={"R1.2":"open"})
        self.assertEqual((r["phase"], r["blocking"]), ("improve", ["R1.2"]))
        self.assertEqual(self.panel()["priorities"][0]["criterion"], "删除全称")
        self.assertEqual(self.cli("resume", window="writer")["stack"], before)
        self.assertEqual(self.cli("back", window="writer")["note"]["location"], "第六段")
        self.draft(3, "改为部分样本提升，5/6")
        self.revise(3, 3, [], code=1)
        self.revise(3, 3, ["R1.2"], window="fresh")
        packet = self.panel("packet", 4)
        for text in ("作者私有", "最强反对意见", "R1.1", "删除全称", "总体4/6"):
            self.assertNotIn(text, str(packet))
        self.submit(4,"review-2",issues=[])
        chair = self.panel("packet", 5)
        self.assertEqual(chair["issues"]["R1.1"], {"criterion":"写出同池重排命中"})
        self.assertNotIn("最强反对意见", str(chair))
        state = self.submit(5,"chair-2", outcomes={"R1.1":"worse"}, quote="5/6")
        self.assertEqual(state["regressions"], ["R1.1"])
        self.assertEqual(state["phase"], "improve")
        self.assertEqual(self.panel(rev=3)["verdicts"]["R1.1"], "answered")
        self.draft(4, "同池4/6，部分样本提升")
        self.revise(6,4,["R1.1"])
        self.submit(7,"review-3",issues=[])
        final = self.submit(8,"chair-3")
        self.assertEqual(final["phase"], "reviewed")
        self.assertEqual(final["assurance"], "declared_separate")
        self.assertEqual(self.cli("resume")["panels"], [])
        self.assertEqual(self.cli("audit","writer-note")["panels"][0]["round"], 3)
        self.draft(5,"另一个版本")
        self.assertEqual(self.cli("resume")["panels"][0]["assurance"], "stale")

    def test_provenance_does_not_infer_independence_from_roles(self):
        self.start()
        self.submit(1, "author-A", actor="WRITER", family="GPT-5", access="self")
        result = self.submit(2, "author-A", access="exposed", family="unknown")
        self.assertEqual(result["phase"], "needs_independent")
        state = self.panel()
        self.assertEqual(set(state["attack"]["risks"]), {"self","same_actor","reused_context","shared_family"})
        self.assertIn("exposed", state["judge"]["risks"])
        self.assertIn("unknown_identity", state["judge"]["risks"])
        self.panel("packet", 3, code=1)
        self.panel("recheck", 3)
        self.submit(4, "new-room", issues=[])
        self.assertIn("R1.1", self.panel("packet", 5)["issues"])
        done = self.submit(5, "second-room")
        self.assertEqual((done["round"],done["remaining"],done["phase"]), (2,1,"reviewed"))
        self.panel("recheck",6,code=1)

    def test_receipt_binding_coverage_and_atomicity(self):
        self.start()
        packet = self.panel("packet",1)
        valid = reply(packet)
        for update in [dict(token="another"),dict(points=[point("5/6")]),dict(complete=False),
                       dict(read=[]),dict(read=["S1","S1"]),dict(points=[point(severity="ok")])]:
            self.panel("attack",1,dict(valid,**update),code=1)
        self.panel("judge",1,valid,code=1)
        def write(window):
            import subprocess, sys
            return subprocess.run([sys.executable,"-B",CLI,"--window",window,"panel","K","attack","--rev","1"],
                                  input=json.dumps(valid), text=True, capture_output=True, cwd=self.root).returncode
        with ThreadPoolExecutor(2) as workers:
            self.assertEqual(sorted(workers.map(write, ["left","right"])), [0,3])
        judge = reply(self.panel("packet",2),"judge")
        for update in [dict(rulings=[]),dict(rulings=judge["rulings"]*2),dict(token=packet["token"]),
                       dict(quote="不可定位"),dict(rulings=[dict(judge["rulings"][0], criterion="移动目标")])]:
            self.panel("judge",2,dict(judge, **update),code=1)
        self.assertEqual(self.panel()["rev"], 2)
        self.panel("judge",2,judge)

    def test_pause_reissue_no_progress_and_budget(self):
        self.start()
        p = self.panel("packet",1)
        self.panel("pause",1,dict(reason="缺附录"),window="lab")
        self.panel("packet",2,code=1)
        self.panel("continue",2)
        self.panel("attack",3,reply(p),code=1)
        self.submit(3,"r")
        self.submit(4,"j",outcomes={"R1.1":"open"})
        self.draft(2,"  总体4/6，全部提升  ")
        self.revise(5,2,["R1.1"],code=1)
        self.draft(3,"4/6，换个标题")
        self.revise(5,3,["R1.1"])
        self.submit(6,"r",issues=[])
        self.assertIn("reused_context", self.panel()["attack"]["risks"])
        out = self.submit(7,"new-chair",outcomes={"R1.1":"open"})
        self.assertEqual(out["phase"], "stalled")
        self.revise(8,3,["R1.1"],code=1)
        self.assertEqual(self.panel(rev=2)["reason"], "缺附录")

    def test_judge_can_reject_an_empty_attack_and_budget_does_not_reset(self):
        self.start(limit=1)
        self.submit(1,"first",issues=[])
        out = self.submit(2,"second",missed=[point()])
        self.assertEqual(out["outstanding"], ["J1.1"])
        self.assertEqual(out["phase"], "limit")
        self.panel("open",3,self.opening,code=3)
        self.revise(3,1,["J1.1"],code=1)
        body = dict(AUTHOR, version=1, files=[self.file], changes=[
            dict(issue="J1.1",action="把所有改为部分",test="核对原句")], limit=2,reason="确认追加一轮")
        self.panel("reopen",3,body,code=1)
        self.draft(2,"同池4/6，部分提升")
        self.panel("reopen",3,dict(body,version=2))
        self.submit(4,"new-r",issues=[])
        self.assertIn("J1.1",self.panel("packet",5)["issues"])
        self.assertEqual(self.submit(5,"new-j")["phase"],"reviewed")

    def test_reopened_review_with_new_criticism_is_not_stalled(self):
        self.start()
        self.submit(1, "review-1")
        self.assertEqual(self.submit(2, "judge-1")["phase"], "reviewed")
        self.draft(2, "总体4/6，尚未量延迟却称更快")
        self.panel("reopen", 3, dict(AUTHOR, version=2, files=[self.file], changes=[],
                                     reason="新增速度声明", limit=3))
        self.submit(4, "review-2", issues=[point("更快", concern="缺少计时", criterion="撤回速度主张或测量")])
        state = self.submit(5,"judge-2",outcomes={"R2.1":"open"})
        self.assertEqual(state["phase"], "improve")
        self.assertEqual(state["blocking"], ["R2.1"])

    def test_changed_material_during_review_retains_unjudged_issues(self):
        self.start()
        self.submit(1,"first")
        p = self.panel("packet",2)
        (self.root/self.file).write_text("4/6 已核对")
        self.panel("packet",2,code=3)
        self.panel("judge",2,reply(p),code=3)
        self.draft(2,"4/6 已核对")
        self.revise(2,2,["R1.1"])
        self.submit(3,"second",issues=[])
        self.assertIn("R1.1",self.panel("packet",4)["issues"])
        self.panel("stop",4,dict(reason="等待新数据"))
        self.panel("packet",5,code=1)
        self.cli("off")
        self.panel(code=1)
        self.cli("on")
        self.assertEqual(self.panel()["phase"],"stopped")

    def test_idea_projection_and_value_hold(self):
        self.save("idea","I",dict(idea(), value="作者不公开的评价"))
        self.save("idea","J",idea())
        self.save("contract","K2",contract(),depends={"I":1,"J":1})
        self.save("reading","P",paper("参考"),kind="evidence")
        self.save("overlap","N",dict(scope="范围",position="差异",comparisons=[
            comparison(c,"P","different") for c in ("规则","用途")]),kind="evidence",depends={"I":1,"P":1})
        self.save("value","V",value("retain","retain","continue"),depends={"I":1,"N":1})
        self.start(scope="idea",target="I",files=[])
        self.assertNotIn("作者不公开", str(self.panel("packet",1)))
        self.submit(1,"first",quote="同候选比较")
        self.submit(2,"second",quote="同候选比较",outcomes={"R1.1":"partial"})
        self.assertIsNone(self.cli("assess","V")["decision"])
        self.assertIsNone(self.cli("portfolio","K2")["candidates"][0]["assessments"][0]["advice"])

    def test_boundaries_exclude_private_and_unpinned_material(self):
        self.cli("save","private","--rev","0","--kind","profile","--question","个人",
                 "--finding","私人材料","--next","留存","--files", json.dumps(self.cli("fingerprint",self.file)["files"]))
        for change in [dict(target="private"),dict(files=["../x"]),dict(files=[]),dict(limit=True),
                       dict(files=[self.file]*2),dict(scope="arbitrary instructions")]:
            self.panel("open",0,dict(self.opening,**change),code=1)
        self.assertEqual(self.cli("resume")["panels"], [])

    def test_digits_two_round_self_review_with_real_manuscript_evidence(self):
        case = CLI.parents[2] / "docs/examples/digit-shifts"
        self.draft(2, (case / "draft.md").read_text())
        self.start(version=2,limit=2)
        quote = "1,347 张原图，或 6,735 张原图及副本"
        attack = point(quote, concern="库容差异可能解释观察，不能全归因于方向",
                       criterion="给出等库比较并说明残余混杂，或把结论限定为组合变化")
        self.submit(1,"author-A",access="self",issues=[attack],memo="库容与方向没有分离")
        p = self.panel("packet",2)
        response = reply(p,"author-A",access="self",quote=quote,outcomes={"R1.1":"open"})
        response["rulings"][0].update(reason="初稿的两个库容量不同",action="等库复跑并收缩因果表述")
        self.panel("judge",2,response)
        self.draft(3,(case/"revised.md").read_text())
        self.panel("revise",3,dict(AUTHOR, version=3,files=[self.file],changes=[
            dict(issue="R1.1",action="在原切分用斜向库作同容量对照",test="同配额复算并明确探索范围")]))
        self.submit(4,"author-A",access="self",issues=[],memo="未见新的致命问题")
        response = reply(self.panel("packet",5),"author-A",access="self",quote="无法分离纯方向效应")
        response["rulings"][0].update(reason="3.1 给出等容量比较并保留长度与裁切混杂",
                                      action="不得将探索性结果解释成方向的因果效应")
        final = self.panel("judge",5,response)
        self.assertEqual(final["phase"],"needs_independent")
        self.assertEqual(final["remaining"],0)
        self.panel("recheck",6,code=1)
