"""Specialist research routes over independent CLI windows and disposable files."""
from test_cards import CLI, CardFixture
from test_discovery import paper
from test_experiments import ExperimentFixture


def theorem(status="gap", mode="lemma"):
    return dict(target="任意等长分组，组均值的均值等于总体均值", goal="exact", object="有限样本的均值",
                notation="n 为每组样本数，k 为组数", boundary="非等长时检查反例", root_step="T",
                assumptions=[dict(premise="H", condition="n,k 正整数且组等长")],
                steps=[dict(step="T", statement="两个均值相等", mode="identity", uses="L", requires="H",
                            proof_state="derived", warrant="展开求和"),
                       dict(step="L", statement="每个样本的权重都是 1/(kn)", mode=mode, uses="-",
                            requires="H", proof_state=status, warrant="核每一项的系数")])


def design():
    return dict(construct="长短文本错误率", blindspot="均值掩盖少数组", unit="按用户隔离",
                sampling="从两个难度层抽样", rights="合成，内部试用", gold="annotated",
                rubric="先独立标注再核分歧", baselines="同一输入", metric="精确匹配",
                manifest="items.csv", quotas=[dict(split=s,stratum=t,minimum=n) for s,t,n in
                [("dev","easy","1"),("test","easy","3"),("test","hard","1")]])


DEMO = CLI.parents[1] / "assets/benchmark"
ITEMS = (DEMO / "items.csv").read_text()
PRED = (DEMO / "predictions.csv").read_text()


def survey(sources):
    return dict(scope="本地教学资料",gaps="无外部搜索", queries=[
        dict(source="本地", date="2026-01-01", query="评测", outcome="命中", search_state="searched")],
        papers=[dict(title=k,source=k,decision="pending",reason="逐项审查") for k in sources])


def protocol():
    return dict(scope="同预算下比较排序", search="两份清单与引用追踪", review_mode="dual",
                synthesis_plan="同样本合并报告，异质条件分开", seeds="10.0/first",
                criteria=[dict(code="E1",stage="title",rule="任务不符"),
                          dict(code="E2",stage="fulltext",rule="无同预算比较")])


def record(source, **updates):
    row = dict(source=source,ta_a="in",ta_b="?",ta_final="-",ft_a="-",ft_b="-",ft_final="-",
               why="待核",study="-",reading="-",at="-")
    return dict(row, **updates)


def batch(*reports):
    return dict(protocol="SR", first="A", second="B", arbiter="C", records=list(reports))


def synthesis():
    return dict(protocol="SR", grouping="同预算", heterogeneity="同源报告不重复加权",
                inference="限此样本", limitations="仅一项",entries=[dict(
                    study="U",reading="R",at="§2",result="原文未给区间",bias="样本选择未知",group="同预算")])


class TheoryTests(CardFixture):
    def test_review_packet_and_superseded_basis(self):
        self.save("theory", "T", theorem(), finding="作者的猜想")
        self.save("benchmark", "B", dict(design(), manifest="?"), depends={"T": 1})
        self.assertEqual(self.cli("route", "B")["routes"][0]["next"], "L")
        self.cli("panel", "K", "open", "--rev", "0", payload=dict(
            actor="writer", context="author", family="codex", target="T", version=1,
            scope="theory", files=[], limit=2))
        packet = self.cli("panel", "K", "packet", "--rev", "1")
        self.assertIn("展开求和", packet["sources"]["S1"])
        self.assertNotIn("作者的猜想", str(packet))
        self.save("theory", "T", theorem("derived"), rev=1)
        audit = self.cli("audit", "B")
        self.assertIn("superseded", [f["code"] for f in audit["findings"]])
        self.assertNotIn("T", [r["id"] for r in audit["routes"]])

    def test_topological_blocking_and_bound_citation(self):
        self.save("theory","T",theorem(),location="T.tex L")
        view = self.cli("route","T")
        self.assertEqual(view["order"],["L","T"])
        self.assertEqual(view["affected"]["T"]["blocked_by"],["L"])
        self.assertEqual(self.cli("resume",window="new")["routes"][0]["next"],"L")
        self.assertIn("论证缺口", self.cli("report","T"))
        for i,(state,mode,why) in enumerate([("derived","approximation","approximation_only"),
                                              ("derived","interpretation","interpretation_only"),
                                              ("refuted","lemma","refuted")],1):
            self.save("theory","T",theorem(state,mode),rev=i)
            self.assertEqual(self.cli("route","T")["blockers"][0]["reasons"],[why])
        self.save("reading","P",paper("引理"),kind="evidence")
        data = theorem("cited")
        self.save("theory","T",data,rev=4,depends={"P":1},code=1)
        data["steps"][1]["warrant"]="P@§2"
        self.save("theory","T",data,rev=4,depends={"P":1})
        self.assertEqual(self.cli("route","T")["citations"],["L"])
        self.save("reading","P",dict(paper("引理"),version="v2"),rev=1)
        self.assertEqual(self.cli("route","T")["blockers"],["stale"])

    def test_cycle_unknowns_and_target_changes(self):
        for field, value in [("step","T"),("uses","T"),("requires","Z"),("uses","M"),("uses","T,T")]:
            data = theorem()
            data["steps"][-1][field] = value
            self.save("theory","T",data,code=1)
        self.save("theory","T",theorem())
        self.save("theory","T",dict(theorem(),target="变更"),rev=1,code=1)
        self.save("theory","T",dict(theorem(),target="变更"),rev=1,reason="缩小范围")
        self.assertEqual(self.cli("history","T","1")["historical"]["card"]["data"]["target"],theorem()["target"])
        self.cli("off")
        self.cli("route","T",code=1)


class BenchmarkTests(ExperimentFixture):
    def bench(self, text=ITEMS, rev=0, data=None):
        (self.root/"items.csv").write_text(text)
        self.save("benchmark","B",data or design(),rev=rev,files=self.cli("fingerprint","items.csv")["files"])

    def test_denominator_and_rank_reversal(self):
        self.bench()
        (self.root/"out.csv").write_text(PRED)
        view = self.cli("route","B","--predictions","out.csv",window="D")
        self.assertEqual(view["agreement"],dict(pairs=5,same=4,rate=.8))
        self.assertEqual(view["scores"]["micro_best"],["A"])
        self.assertEqual(view["scores"]["macro_best"],["B"])
        self.assertTrue(view["scores"]["leaders_changed"])
        a, b = view["scores"]["results"]
        self.assertEqual((a["micro"], a["macro"], b["micro"], b["macro"]), (.75, .5, .5, 2/3))
        self.assertEqual(self.cli("resume",window="D")["stack"],[])
        for invalid in [PRED.replace("b,A,Y\n",""),PRED+"a,A,Y\n",PRED+"d,B,Y\n"]:
            (self.root/"out.csv").write_text(invalid)
            self.cli("route","B","--predictions","out.csv",code=1)
        self.cli("route","B","--predictions","../out.csv",code=1)
        (self.root/"items.csv").write_text("changed")
        self.assertTrue(self.cli("route","B")["review"])
        self.assertEqual(self.cli("resume")["routes"][0]["next"], "recheck_sources")

    def test_quality_issues_and_duplicate_ids(self):
        bad = ITEMS.replace("u1,text1","u0,DEV").replace("核对标签后选 Y","-").replace("Y,-,y","Y,-,z")
        self.bench(bad)
        out = self.cli("route","B","--predictions","missing.csv")
        self.assertNotIn("scores",out)
        self.assertTrue({"leak_entity","leak_content","leak_cluster","adjudicate"} <= {b["code"] for b in out["blockers"]})
        self.save("plan","P",self.plan(),depends={"B":1})
        self.assertIn("route_attention:B",self.cli("checkpoint","P")["blockers"])
        self.assertIn("route_attention",[r["code"] for r in self.cli("audit","P")["findings"]])
        self.bench(ITEMS.replace("u3","u2"),rev=1)
        self.assertEqual(self.cli("route","B")["blockers"][0]["code"],"shortfall")
        self.bench(ITEMS.replace("b,u2","a,u2"),rev=2)
        self.cli("route","B",code=1)
        self.assertEqual(self.cli("resume")["routes"][0]["next"],"check_format")


class SystematicTests(CardFixture):
    def setUp(self):
        super().setUp()
        self.save("survey","S",survey(["10.0/first","pre","third","fourth","fifth"]),kind="evidence")
        self.save("survey","S2",survey(["https://doi.org/10.0/FIRST"]),kind="evidence")
        self.save("systematic","SR",protocol(),depends={"S":1,"S2":1},location="表 1")
        for key,source in [("R","10.0/first"),("R2","pre")]:
            self.save("reading",key,dict(paper(source),source=source,access="full"),kind="evidence")
        self.primary = record("10.0/first",ft_a="in",ft_b="in",reading="R",study="U",at="§2")
        self.pre = dict(self.primary,source="pre",reading="R2")
        self.excluded = record("third",ta_a="E1",ta_b="E1")
        self.full = record("fourth",ft_a="E2",ft_b="E2",at="§3")
        self.missing = record("fifth",ft_a="missing",ft_b="missing",at="未拿到正文")

    def screen(self):
        self.save("screen","B1",batch(self.primary,self.pre),depends={"SR":1,"R":1,"R2":1},window="left")
        self.save("screen","B2",batch(self.excluded,self.full,self.missing),depends={"SR":1},window="right")

    def test_accounting_independent_studies_and_version_changes(self):
        self.screen()
        sr = self.cli("route","SR")
        self.assertEqual(sr["agreement"]["ft"], dict(pairs=4, same=4))
        self.assertEqual(sr["agreement"]["ta"], dict(pairs=5, same=1))
        self.assertEqual(sr["exclusions"],{"ta":{"E1":1},"ft":{"E2":1}})
        self.assertEqual([sr["counts"][f] for f in ("identified","duplicates","unique","fulltext_sought",
                         "not_retrieved","included_reports","included_studies")],[6,1,5,4,1,2,1])
        self.assertEqual(self.cli("resume",window="left")["stack"],[])
        self.save("screen","B3",batch(self.missing),depends={"SR":1},code=1)
        self.save("synthesis","Z",synthesis(),depends={"SR":1,"B1":1},code=1)
        deps={"SR":1,"B1":1,"B2":1}
        self.save("synthesis","Z",dict(synthesis(),entries=synthesis()["entries"]*2),depends=deps,code=1)
        self.save("synthesis","Z",synthesis(),depends=deps)
        self.assertEqual(self.cli("route","Z")["entries"][0]["study"],"U")
        self.assertNotIn("screen", [f["code"] for f in self.cli("audit", "Z")["findings"]])
        self.assertIn("screen", [f["code"] for f in self.cli("audit", "S")["findings"]])
        self.save("reading","R",dict(paper("论文"),version="v2"),rev=1)
        self.assertEqual(self.cli("route","SR")["stale_batches"],["B1"])
        self.assertIn("screen", [f["code"] for f in self.cli("audit", "Z")["findings"]])
        self.assertEqual(self.cli("route","Z")["blockers"],["stale"])

    def test_conflicts_cannot_bypass_adjudication_or_fulltext(self):
        conflict=record("third",ta_a="E1",ta_b="in")
        self.save("screen","B",batch(conflict),depends={"SR":1})
        self.assertEqual(self.cli("route","B")["batch_pending"][0]["stage"],"ta_conflict")
        for wrong in [dict(conflict,ta_a="E2"),dict(conflict,ft_a="in"),
                      dict(self.primary,at="abstract"),dict(self.primary,reading="R2")]:
            self.save("screen","other",batch(wrong),depends={"SR":1,"R":1,"R2":1},code=1)
        resolved = dict(conflict,ta_final="in",ft_a="?",ft_b="in")
        self.save("screen","B",dict(batch(resolved),arbiter="-"),rev=1,depends={"SR":1},code=1)
        self.save("screen","B",batch(resolved),rev=1,depends={"SR":1})
        self.assertEqual(self.cli("route","B")["batch_pending"][0]["stage"],"ft_conflict")
        self.save("screen","B",batch(dict(resolved,ft_final="E2",at="§3")),rev=2,depends={"SR":1})
        self.assertFalse(self.cli("route","B")["batch_pending"])
        self.save("systematic","SR",dict(protocol(),scope="改变范围"),rev=1,reason="异质性",depends={"S":1,"S2":1})
        self.assertEqual(self.cli("route","SR")["stale_batches"],["B"])
        self.save("screen","B",batch(self.excluded),rev=3,depends={"SR":2},code=1)

    def test_single_reviewer_seed_recovery_and_empty_review(self):
        self.save("systematic", "Q", dict(protocol(), seeds="absent", review_mode="single"), depends={"S2": 1})
        self.assertEqual(self.cli("route", "Q")["seed_check"], ["absent"])
        data = dict(batch(record("10.0/first", ta_a="E1", ta_b="-")), protocol="Q", second="-", arbiter="-")
        self.save("screen", "Q1", data, depends={"Q": 1})
        empty = dict(synthesis(), protocol="Q", entries=[], inference="没有可纳入研究")
        self.save("synthesis", "Z", empty, depends={"Q": 1, "Q1": 1}, code=1)
        self.save("systematic", "Q", dict(protocol(), seeds="-", review_mode="single"),
                  rev=1, reason="示例种子不满足纳入标准", depends={"S2": 1})
        self.assertEqual(self.cli("route", "Q")["stale_batches"], ["Q1"])
        self.save("screen", "Q1", data, rev=1, depends={"Q": 2}, reason="按新协议再核")
        self.assertEqual(self.cli("route", "Q")["next"], "report_empty")
        self.save("synthesis", "Z", empty, depends={"Q": 2, "Q1": 2})
        self.assertIn("不能推断", self.cli("report", "Z"))

    def test_competing_windows_preserve_disagreement_and_unsearched_queries(self):
        self.save("screen", "X", batch(self.primary), depends={"SR": 1, "R": 1}, window="left")
        self.save("screen", "X", batch(self.excluded), depends={"SR": 1}, window="right", code=3)
        self.assertIn("U", self.cli("route", "SR", window="right")["studies"])
        self.save("screen", "Y", batch(dict(self.primary, source="https://doi.org/10.0/FIRST")),
                  depends={"SR": 1, "R": 1}, window="right", code=1)
        search = survey([])
        search["queries"][0]["search_state"] = "unknown"
        self.save("survey", "todo", search, kind="evidence")
        self.save("systematic", "Q", dict(protocol(), seeds="-"), depends={"todo": 1})
        self.assertIn("search_incomplete", self.cli("route", "Q")["blockers"])
        self.save("synthesis", "Z", dict(synthesis(), protocol="Q", entries=[]), depends={"Q": 1}, code=1)

    def test_cross_route_reentry_and_propagation(self):
        self.screen()
        self.save("synthesis","Z",synthesis(),depends={"SR":1,"B1":1,"B2":1})
        self.save("theory","T",theorem(),depends={"Z":1},location="T.tex#L")
        self.save("benchmark","B",dict(design(),manifest="?"),depends={"T":1},location="样本争议")
        self.cli("focus","T")
        token=self.cli("trails","T",window="fresh")["routes"][0]["token"]
        self.assertEqual(self.cli("restore",token,window="fresh")["stack"],["SR","Z","T","B","T"])
        self.cli("route","B",window="fresh")
        self.assertEqual(self.cli("back",window="fresh")["note"]["id"],"B")
        self.assertEqual(self.cli("back",window="fresh")["note"]["location"],"T.tex#L")
        self.assertEqual(self.cli("resume")["stack"],["SR","Z","T","B","T"])
        self.save("screen","B2",batch(self.excluded,self.full,dict(self.missing,why="复查未得")),
                  rev=1,depends={"SR":1},window="left")
        for key in ("Z","T","B"):
            self.assertTrue(self.cli("route",key)["review"])
