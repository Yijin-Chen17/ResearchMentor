"""Re-run real experiments and exercise ResearchMentor CLI windows in a disposable project."""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CASE = Path(__file__).resolve().parent
CLI = CASE.parents[2] / "research-mentor/scripts/mentor.py"


def run(root):
    for filename in ("prior.md", "protocol.md", "draft.md", "review.md", "revised.md", "response.md",
                     "results.png", "study.py", "chart.py"):
        shutil.copyfile(CASE / filename, root / filename)

    def m(*args, payload=None):
        result = subprocess.run([sys.executable, "-B", CLI, "--window", window, *args], cwd=root,
                                input=json.dumps(payload) if payload else None, text=True, capture_output=True)
        if result.returncode:
            raise RuntimeError((window, args, result.stderr))
        return json.loads(result.stdout)

    def card(module, key, question, finding, action, data, deps=(), files=(), **extra):
        refs = {k: m("resume", k)["note"]["rev"] for k in deps}
        hashes = m("fingerprint", *files)["files"] if files else {}
        body = dict(question=question, finding=finding, next_step=action, data=data, files=hashes,
                    depends=refs, **extra)
        m("card", module, key, "--rev", "0", payload=body)

    def resume_window(name):
        nonlocal window
        window = name
        state = m("resume")
        print(window, "stack", state["stack"], "pending", [e["id"] for e in state["exercises"]])
        return state

    def measure(directory, *args):
        subprocess.run([sys.executable, "-B", "study.py", directory, *args], cwd=root,
                       stdout=subprocess.DEVNULL, check=True)
        data = json.loads((root / directory / "summary.json").read_text())
        assert data == json.loads((CASE / (directory + ".json")).read_text())
        return data

    window = "reading"
    m("on")
    resume_window(window)
    card("survey", "S", "已有平移增强吗", "已有直接近邻示例", "核对循环", dict(
        scope="定向检索，详见 prior.md", gaps="非系统综述",
        queries=[dict(date="2026-12-28", source="网页和教程原文", query="shift_image", outcome="定位单元97",
                      search_state="searched")],
        papers=[dict(title="Hands-On ML 3", source="prior.md", decision="keep", reason="四方向")]),
        files=["prior.md"])
    card("reading", "L", "增强作用在哪里", "训练库扩充", "比较偏移集合", dict(
        title="Hands-On ML 3, ch.3", source="https://github.com/ageron/handson-ml3/blob/main/03_classification.ipynb",
        version="第三版", access="excerpt", method="四向增强", evidence=[dict(
            at="cell 97", level="body", claim="构造扩充训练集", observation="上下左右", limit="没有直接枚举斜移")]),
        files=["prior.md"], related=["S"])
    assert m("matrix", "L")["papers"][0]["body_locations"] == ["cell 97"]
    assert m("back")["note"]["id"] == "S"
    card("overlap", "O", "能主张方法首创吗", "撤回", "限定为压力测试", dict(
        scope="prior.md 定向核查", position="仅复现", comparisons=[dict(claim="四向扩充", paper="L",
        at="cell 97", shared="相同偏移", delta="测试条件不同", verdict="same", action="收缩")]),
        ["L"], kind="evidence")
    card("idea", "I", "轴向能迁移吗", "待验证", "先定单位", dict(origin="偏移集合不同", value="选择训练库",
        hypothesis="斜移改善", rival="仅见过的偏移改善", prediction="斜移差为正", test="底图配对",
        falsifier="增量不为正", budget="一次切分"), ["O"])
    card("contract", "K", "能否跨方向迁移", "先复现实验", "核原图保护线", dict(
        problem="轴向增强对斜移是否有用", primary="I", authority="researcher", comparator="原图训练库",
        criterion="下界为正，原图至多降一个百分点", seen="按原始实验时点回放", resource="次切分",
        cap="1", spent="0", change="按事前局部方案",
        candidates=[dict(idea="I", cost="1", rationale="可在本机验证", restart="取得可重放划分")]), ["I"])
    card("exercise", "E", "450 张底图各有四个斜移，如何重抽？", "待回答", "提示核对重复单位",
         dict(task="I", topic="配对单位", material="protocol.md 主指标", criterion="说明配对保留方法"),
         ["I"], ["protocol.md"])
    m("save", "I", "--rev", "1", "--next", "回填实验条件")
    resume_window("lab")
    m("focus", "I")
    m("save", "I", "--rev", "2", "--next", "开始核对原图")
    card("plan", "P", "斜移能否改善", "协议已记录", "跑两组", dict(
        hypothesis="斜移改善", rival="只在轴向有效", unit="底图", split="分层42", controls="同测试图",
        dataset="digits-42", exposure="fresh",
        metric="准确率差，百分点", uncertainty="底图重抽", criterion="下界为正且原图下降不超过1个百分点",
        budget="1次", arms=[dict(arm=n, change=n, purpose="对照") for n in ("base","aug")]),
        ["I"], ["protocol.md"])
    assert resume_window("student")["exercises"][0]["id"] == "E"
    assert m("resume", "E")["note"]["card"]["data"]["task"] == "I"
    card("learning", "M", "如何重抽", "模拟回答把视图当独立单位", "同一底图一起抽", dict(
        topic="配对单位", material="四方向", performance="miss", observed="回答1800", slip="重复测量",
        practice="改成每张图三次曝光"), related=["E"])
    m("save", "E", "--rev", "1", "--state", "closed")
    assert not resume_window("lab")["exercises"]
    assert m("resume")["active"]["id"] == "P"
    primary = measure("primary")
    def predictions(name):
        with (root / "primary" / name).open() as stream:
            return {r["view"]: r["pred"] for r in csv.DictReader(stream)}
    assert predictions("original-base.csv") == predictions("original-aug.csv")
    assert predictions("diagonal-base.csv")["1412:2"] == "9"
    assert predictions("diagonal-aug.csv")["1412:2"] == "2"
    with (root / "primary/diagonal-base.csv").open() as source:
        sample = next(row for row in csv.DictReader(source) if row["view"] == "1412:2")
        assert sample["image"] == "1412" and sample["truth"] == "9"
    files = ["primary/diagonal-base.csv", "primary/diagonal-aug.csv"]
    result = m("compare", *files, "--id", "view", "--metric", "hit", "--direction", "higher",
               "--scale", "fraction", "--panel", "image", "offset", "--conditions", "4",
               "--match", "truth", "--expect-change", "35.11")
    d = primary["diagonal"]
    assert result["change_check"]["matches"] and result["count"] == 1800
    assert [result["panel"][k] for k in ("count","wins","losses","ties")] == [450,350,17,83]
    local = result["panel"]["local_losses"]
    assert local["by_net_outcome"] == {"win": 16, "tie": 23, "loss": 17}
    assert local["subjects"] == 56 and local["hidden"] == 39
    for path in files:
        scan = m("scan-table", path, "--key", "image", "offset", "--number", "hit", "--by", "offset")
        assert scan["rows"] == scan["keys"]["distinct"] == scan["columns"]["hit"]["finite"] == 1800
        assert sorted(g["rows"] for g in scan["groups"]) == [450] * 4
    assert [result["wins"],result["losses"]] == [d["flips_up"], d["flips_down"]]
    assert d["ci"][0] > 0 and primary["original"]["pp"] >= -1
    for arm, path in zip(("base", "aug"), files):
        card("run", arm, "斜移评测", "已完成", "逐图复算", dict(plan="P", arm=arm, execution="completed",
             command="python3 study.py primary", environment="本机 CPU", inputs="load_digits, seed 42",
             artifact=path, checks="首图逐方向核对"), ["P"], [path,"study.py"], kind="evidence")
    finished = m("resume", "P", "--progress")["progress"]
    assert finished["current_work"]["covered"] == 2 and not finished["current_work"]["analyses"]
    assert finished["records"][0]["answer"]["state"] == "unestablished"
    recipe = dict(at="-", excerpt="+35.11 pp", baseline=files[0], candidate=files[1], unit="view",
                  metric="hit", direction="higher", scale="fraction", match="truth,image,offset",
                  count="1800", stat="change", expected="+35.11")
    card("analysis", "A", "是否改善", "配对差为正", "核负例", dict(metric="命中率", contrast="+35.11 pp",
         test_role="primary_test", integrity="checked", precision="adequate", protection="met",
         judgment="原图预测相同，按底图重抽下界为正。只讨论原切分", numbers=[recipe],
         uncertainty="见 primary/summary.json", quality="comparable", conclusion="supports", limit="仅本切分",
         runs=[dict(run=k,role=k,observed=str(d[k+"_hits"])) for k in ("base","aug")]),
         ["base","aug"], ["primary/summary.json", *files], kind="evidence")
    assert m("checkpoint", "A")["route"] == "review_support"
    analyzed = m("resume", "P", "--progress")["progress"]
    assert analyzed["current_work"]["analyses"] == ["A"]
    assessment = next(r for r in analyzed["records"] if r["id"] == "A")
    assert assessment["verification"]["numbers"][0]["calculated"] == "35.11"
    assert assessment["answer"]["state"] == "review_support"
    assert assessment["answer"]["limit"] == "仅本切分"
    assert m("portfolio", "K")["primary"] == "I"
    resume_window("writing")
    m("focus", "P")
    card("claim", "C", "如何表述", "局部改善", "限制外推", dict(statement="斜移命中提高", prior="四向已知",
         support="effect", basis="A", limit="本样本", rewrite="部分迁移"), ["A","O"], kind="evidence")
    card("paper", "W", "短文", "已起草", "回到讨论", dict(reader="学生", problem="斜移", story="对照实测",
         boundary="一次切分", sections=[dict(at="摘要", question="何种迁移", evidence="A", draft="部分迁移")]),
         ["C"], ["draft.md"], location="draft.md 讨论")
    issues = [dict(issue=f"R{i}", severity="major", at=at, concern=q, impact="影响解释", criterion=test)
              for i,(at,q,test) in enumerate([("方法","库容","等库复跑"),("结果","分母","按底图"),
                                               ("讨论","反例","核预测")],1)]
    card("review", "V", "模拟审稿", "三项意见", "R1追加对照", dict(review_type="simulated", scope="draft.md",
         summary="方案区分两种平移", issues=issues), ["W"], ["review.md"])
    m("focus", "P")
    resume_window("revision")
    token = m("trails", "V")["routes"][0]["token"]
    assert m("restore", token)["stack"] == ["P","W","V","P"]
    measure("revision", "--revision")
    for file in files:
        assert (root/file).read_bytes() == (root/"revision"/Path(file).name).read_bytes()
    assert m("back")["note"]["id"] == "V"
    assert m("back")["note"]["id"] == "W"
    card("figure", "F", "结果如何展示", "两面板", "检查分母", dict(purpose="显示退步", source="chart.py",
         encoding="百分比及计数", artifact="results.png", caption="斜移变化", inspection="核对17张回退"),
         ["A"], ["results.png","revision/summary.json","chart.py"], kind="evidence")
    phrases = ["固定库容、原图、测试视图和近邻规则", "先对同一底图四个视图的命中差求均值", "索引 1412 的标签是 9"]
    rows = [dict(issue=r["issue"],response_state="verified",evidence=r["criterion"],target="revised.md",
                 at=loc,excerpt=text,reply=reply) for r,loc,text,reply in zip(issues,["§3.1","§2","§4"],phrases,
                  ["斜向库命中1768/1800","按底图重抽","报告翻错样本"])]
    extra = ["revision/diagonal-aug.csv", "revision/diagonal-diaglib.csv"]
    checks = [dict(recipe, at="revised.md", excerpt="从 1330/1800 增至 1768/1800，差 24.33 个百分点",
                   baseline=extra[0], candidate=extra[1], stat=s, expected=x)
              for s, x in [("baseline_hits","1330/1800"), ("candidate_hits","1768/1800"), ("change","24.33")]]
    checks.append(dict(checks[1], at="-", excerpt=rows[0]["reply"]))
    card("revision", "X", "逐条复核", "已回读", "保留限制", dict(review_id="V", round="模拟第一轮",
         remaining="外部验证未做", responses=rows, numbers=checks), ["V","F"], ["revised.md","response.md",*extra])
    assert resume_window("referee")["active"] is None
    check = m("audit","X")
    # Index and class label are identifiers, checked against the raw sample, not aggregate statistics.
    assert [(f["id"], f["code"], f["items"]) for f in check["findings"]] == [
        ("X", "unverified_numbers", ["1412", "9"])]
    assert len(check["receipts"]) == 3 and not check["alerts"]
    assert len(check["numbers"]) == 5 and all(r["matches"] for r in check["numbers"])
    # The manuscript claim and the figure use one analysis, not two replications.
    evidence = m("resume", "X", "--evidence")["evidence"]
    shared = next(row for row in evidence["shared_inputs"] if row["id"] == "A")
    assert {r["id"] for r in shared["references"]} == {"C", "F"}
    bound = {r["id"]: r for r in evidence["records"]}
    assert bound["C"]["recorded"]["basis"] == "A"
    assert bound["A"]["recorded"]["runs"] == [
        dict(run=k, role=k, observed=str(d[k + "_hits"])) for k in ("base", "aug")]
    assert bound["aug"]["recorded"]["artifact"] == files[1]
    assert bound["X"]["recorded"]["responses"][0]["at"] == "§3.1"
    assert "revision/diagonal-diaglib.csv" not in bound["A"]["files"]
    progress = m("resume", "X", "--progress")["progress"]
    assert progress["records"][0]["execution"]["responses"] == dict.fromkeys(("R1","R2","R3"), "verified")
    assert progress["records"][0]["answer"]["state"] == "unestablished"
    original_view = m("resume", "X", "--changes")["changes"]
    assert original_view["baseline"] == "bindings_only"
    assert not original_view["current"]["shared_review"]
    assert m("resume")["stack"] == []
    # Change only a disposable copy and make sure the revision no longer looks current.
    source = root / files[1]
    original = source.read_bytes()
    source.write_bytes(original + b"\n")
    changed = m("history", "X", "1", "--evidence")["evidence"]
    assert {r["id"] for r in changed["records"] if r["files"].get(files[1]) == "changed"} == {"aug", "A"}
    old = m("resume", "A", "--progress")["progress"]["records"][0]
    assert all(r["state"] == "completed" for r in old["execution"]["runs"])
    assert old["verification"]["state"] == "recheck" and old["answer"]["state"] == "withhold"
    drift = m("history", "X", "1", "--changes")["changes"]
    assert set(drift["current"]["shared_review"]) == {"A@1", "aug@1"}
    assert drift["records"]["aug@1"]["execution"] == "completed"
    assert drift["records"]["A@1"]["files"][files[1]] == "changed"
    assert drift["records"]["base@1"]["files"][files[0]] == "matches"
    flags = {f["id"] for f in m("audit", "X")["findings"] if f["code"] == "stale"}
    assert flags == {"aug", "A", "C", "W", "V", "F", "X"}
    source.write_bytes(original)
    assert m("resume", "X", "--evidence")["evidence"] == evidence
    assert m("resume", "X", "--progress")["progress"] == progress
    assert m("resume", "X", "--changes")["changes"] == original_view
    assert m("audit", "X") == check
    assert resume_window("writing")["active"]["id"] == "P"
    assert m("back")["note"]["id"] == "V"
    assert m("back")["note"]["location"] == "draft.md 讨论"
    print("Replayed six windows. Verified both experiments and three revision receipts.")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder))
