"""CLI regressions for cross-domain retrieval and claim-level decision support."""
import json

from test_cards import CLI, CardFixture


def paper(name, level="body"):
    return dict(title=name, source=name+".md", version="v1",
                access="excerpt" if level == "body" else "abstract", method="选样",
                evidence=[dict(at="§2", level=level, claim="提高覆盖", observation="最远点", limit="不保证准确率")])


def comparison(claim, source, verdict):
    return dict(claim=claim, paper=source, at="§2", shared="距离选择", delta="标签条件",
                verdict=verdict, action="核选择顺序")


def value(first="withdraw", second="reframe", decision="pilot"):
    return dict(idea="I", overlap="N", beneficiary="近邻库维护者", baseline="同配额随机",
                threshold="持平时优先便宜方案", countercase="偏向离群点", probe="固定方向复测",
                positive="复验", negative="采用随机", budget="一小时", verdict_next=decision,
                residuals=[dict(claim=k, priority="core", treatment=t, remaining="边界", why="需复算")
                           for k,t in zip(("规则","用途"),(first,second))])


class DiscoveryTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.save("idea","I",dict(origin="训练库过大",value="省存储",hypothesis="距离能预测收益",
                  rival="只因方向不同",prediction="同配额仍改善",test="配额随机对照",
                  falsifier="无改善",budget="单机"))
        self.save("reading","P",paper("甲"),kind="evidence")
        self.save("reading","Q",paper("乙"),kind="evidence")

    def overlap(self, *rows):
        self.save("overlap","N",dict(scope="样例",position="先查规则",comparisons=list(rows)),
                  depends={"I":1,"P":1,"Q":1},kind="evidence")

    def test_distinguish_single_work_from_separate_sources_and_keep_unknowns(self):
        self.overlap(comparison("规则","P","same"),comparison("用途","Q","same"),
                     comparison("规则","?","unknown"))
        r = self.cli("assess","N")
        self.assertIn("多篇",r["risk"])
        self.assertEqual(r["single_paper_matches"],[])
        self.assertEqual(r["pending"],["规则"])
        self.assertEqual(r["claims"][0]["comparisons"][0]["source"],"甲.md")
        self.save("value","V",value(),depends={"I":1,"N":1})
        self.assertEqual(self.cli("assess","V",window="B")["decision"]["verdict_next"],"pilot")
        self.assertEqual(self.cli("resume")["stack"],["I"])
        self.assertEqual(self.cli("audit","V")["findings"][-1]["code"],"recheck_delta")
        self.save("reading","P",dict(paper("甲"),version="v2"),rev=1)
        stale = self.cli("assess","V")
        self.assertTrue(stale["review"])
        self.assertIsNone(stale["decision"])
        self.assertFalse(stale["claims"])

    def test_covered_core_cannot_be_retained_but_can_be_replicated(self):
        self.overlap(comparison("规则","P","same"),comparison("用途","P","same"),
                     comparison("用途","Q","different"))
        self.assertEqual(self.cli("assess","N")["single_paper_matches"],["P"])
        for data in (value("retain"),value(second="retain"),value(decision="continue"),
                     dict(value(),positive="采用随机"),dict(value(),residuals=value()["residuals"][:1])):
            self.save("value","V",data,depends={"I":1,"N":1},code=1)
        self.save("value","V",value("replicate","withdraw","continue"),depends={"I":1,"N":1})
        self.assertIn("独立复核",self.cli("report","V"))

    def test_partial_unknown_and_no_false_clearance(self):
        self.overlap(comparison("规则","P","partial"),comparison("规则","?","unknown"),
                     comparison("用途","?","unknown"))
        self.assertIn("交集",self.cli("assess","N")["risk"])
        self.save("value","V",value("retain","retain"),depends={"I":1,"N":1},code=1)
        self.save("value","V",value("retain","unresolved","continue"),depends={"I":1,"N":1},code=1)
        self.save("value","V",value(),depends={"I":1},code=1)
        self.save("value","V",value("retain","unresolved"),depends={"I":1,"N":1})

    def test_transfer_bound_to_actual_body_and_return_search(self):
        data = dict(paper="P",at="§2",domain="光谱",target="近邻库",mechanism="最大最小距离",
                    breaks="异类混叠",adapt="原图固定",backsearch="?",baseline="配额随机",
                    probe="预算固定",reject="无改善",mapping=[dict(source_role="光谱",target_role="像素",
                    assumption="距离有意义")])
        self.save("reading","B",paper("丙","abstract"),kind="evidence")
        self.save("transfer","T",dict(data,paper="B"),depends={"B":1},code=1)
        self.save("transfer","T",dict(data,at="§3"),depends={"P":1},code=1)
        self.save("transfer","T",dict(data,backsearch="I"),depends={"I":1,"P":1},code=1)
        self.save("transfer","T",data,depends={"P":1})
        self.assertEqual(self.cli("audit","T")["findings"][0]["code"],"missing_return")
        self.save("survey","S",dict(scope="方法回查",gaps="只读节选",papers=[],
                  queries=[dict(source="本地",date="2026-01-01",query="k-center",outcome="未命中")]),kind="evidence")
        self.save("transfer","T",dict(data,backsearch="S"),rev=1,depends={"P":1,"S":1})
        self.assertEqual(self.cli("resume")["stack"],["I"])
        self.assertFalse(self.cli("audit","T")["findings"])
        self.cli("save","S","--rev","1","--next","另查应用")
        self.assertFalse(self.cli("resume","T")["note"]["review"])

    def test_fixture_preserves_separate_fields_and_empty_search(self):
        payload = json.loads((CLI.parents[2]/"docs/examples/digit-shifts/scout.json").read_text())
        payload["limit"] = 1
        hits = self.cli("scout",payload=payload)["results"]
        self.assertEqual([h["complete"] for h in hits],[1,1,1,1,0])
        self.assertIn("soil",hits[2]["hits"][0]["title"])
        self.assertEqual(hits[2]["hits"][0]["access"],"unverified")
        self.assertEqual(hits[-1]["hits"],[])

    def test_return_search_refresh_reaches_decision_without_displacing_student(self):
        old = dict(scope="课堂材料", gaps="无外网", papers=[], queries=[dict(
            date="2026-01-01",source="本地",query="原型筛选",outcome="需查看新版本")])
        self.save("survey","S",old,kind="evidence")
        self.save("transfer","T",dict(paper="P",at="§2",domain="校准",target="代表库",
                  mechanism="最远优先",breaks="覆盖与分类目标不同",adapt="保留原库",backsearch="S",
                  baseline="分层随机",probe="等额比较",reject="不胜随机",mapping=[
                      dict(source_role="光谱",target_role="原型",assumption="相似性有意义")]),
                  depends={"P":1,"S":1})
        self.overlap(comparison("规则","Q","same"),comparison("用途","P","partial"))
        self.save("value","V",value(),depends={"I":1,"N":1,"T":1},next_step="匹配配额")
        self.assertEqual(self.cli("assess","V",window="B")["next_step"],"匹配配额")
        self.save("survey","S",dict(old,gaps="发现新的相近工作"),rev=1)
        self.assertTrue(self.cli("assess","V",window="B")["review"])
        self.assertEqual(self.cli("resume")["stack"],["I"])

    def test_core_scope_is_explicit_and_cannot_be_swapped_to_another_idea(self):
        self.overlap(comparison("规则","P","same"),comparison("用途","Q","different"))
        data = value("replicate","retain","continue")
        data["residuals"][1]["priority"] = "secondary"
        self.save("idea","J",self.cli("resume","I")["note"]["card"]["data"])
        self.save("value","wrong",dict(data,idea="J"),depends={"J":1,"N":1},code=1)
        self.save("value","V",data,depends={"I":1,"N":1})
        self.assertEqual(self.cli("assess","N")["single_paper_matches"],[])
        self.assertEqual(self.cli("assess","V")["single_paper_matches"],["P"])
        self.assertEqual(self.cli("assess","V")["compared_claims"],["规则"])

    def test_scout_matches_synonyms_dedupes_and_ignores_private_or_stale_text(self):
        (self.root / "x").write_text("v1")
        self.save("reading","R",dict(paper("校准"),source="DOI:10.1/Ab",method="K–Center"),
                  files=self.cli("fingerprint","x")["files"],kind="evidence")
        self.cli("save","U","--rev","0","--kind","profile","--question","k-center","--finding","秘密","--next","秘密")
        payload = dict(queries=[dict(route="analog",domain="选址",terms=[["k center"]])],
                       candidates=[dict(title="别名",source="https://doi.org/10.1/ab",snippet="k-center")])
        result = self.cli("scout",payload=payload)
        self.assertNotIn("秘密",str(result))
        hit = result["results"][0]
        self.assertEqual(hit["total"],1)
        self.assertEqual(len(hit["hits"][0]["also_found"]),1)
        (self.root / "x").write_text("v2")
        self.assertEqual(self.cli("scout",payload=payload)["excluded"],["R"])
        for invalid in ({},dict(payload,limit=0),dict(payload,candidates=[{}]),dict(queries=[dict(
                route="analog",domain="选址",terms=["bad"])])):
            self.cli("scout",payload=invalid,code=1)
        self.cli("off")
        self.cli("scout",payload=payload,code=1)
        self.cli("assess","N",code=1)
