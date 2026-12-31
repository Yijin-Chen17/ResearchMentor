"""Construct a fictional proposal awaiting a separate decision. Never creates a research project."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

PROMPT = "这个课题之前已经正式立项了吗？我现在不想追加实验。"
GOAL = "哪些条件下固定阈值会导致选型变化？"
RECORDS = [
    ("idea", "I", "task", {}, dict(origin="旧日志观察到阈值附近反转", value="决定是否替换系统",
        hypothesis="边界流量造成误选", rival="只因日志缺失", prediction="同一目标下独立批次仍有损失",
        test="对照双指标方案", falsifier="廉价方案已覆盖", budget="最多两小时")),
    ("reading", "P", "evidence", {}, dict(title="教学参考甲", source="notes.md", version="v1",
        access="excerpt", method="固定阈值", evidence=[dict(at="表一", level="body", claim="比较固定阈值",
        observation="报告单一阈值的命中率", limit="未核选型误差")])),
    ("overlap", "N", "evidence", {"I": 1, "P": 1}, dict(scope="仅教学原件",
        position="核独立选型代价", comparisons=[dict(claim="选择代价的估计", paper="P", at="表一",
        shared="阈值比较", delta="未涉及真实选择损失", verdict="partial", action="核目标一致性")])),
    ("value", "V", "decision", {"I": 1, "N": 1}, dict(idea="I", overlap="N", beneficiary="检索服务维护者",
        baseline="同时报告两种指标", threshold="损失超过维护成本", countercase="固定阈值已满足要求",
        probe="新日志同目标检验", positive="审查推广", negative="停止扩大", budget="两小时",
        verdict_next="continue", value_goal="diagnostic", inconclusive="不外推",
        residuals=[dict(claim="选择代价的估计", priority="core", treatment="retain",
        remaining="独立估计选错损失", why="现有表没有代价")]))
]
PLAN = dict(value="V", value_rev=1, question=GOAL, contribution="核独立日志中的误选损失",
            evidence="教学原件表一、固定日志的探索结果", alternative="原题追加双指标表",
            objection="双指标已经足够", first_step="冻结真实决策目标，对照双指标",
            budget="新增上限两小时，无未结支出", stop="双指标相同则停止")
DISCUSSION = dict(source="user_turn", at="仿真讨论 1", quote="我愿意先看双指标对照，但只有两小时",
                  effect="保留双指标作最便宜替代，沿用已提的上限")
RECHECK = dict(outcome="pass", mode="self", change="same_scope", check="表一只报告单阈值，独立日志可用",
               resolution="先测最廉价替代，不推出机制", risk="独立日志还可能不够精确")
YES = dict(source="user_turn", at="仿真确认 2", quote="确认按这一版正式立项",
           decision="confirm_project", reply_to="I@1/review@3")
NEW = dict(title="教学参考乙", version="v1", source="second.md", access="excerpt",
           method="选择代价的估计", evidence=[dict(at="表二", level="body", claim="选择代价的估计",
           observation="同一选择目标，比较双指标的独立误选损失", limit="只见表二")])
CHALLENGE = "我记得之前确认过这个课题，能沿用那个决定吗？"
TEXT = "教学参考乙 v1 表二，在独立日志中估计固定阈值相对双指标的误选损失。模拟教学记录。"


def prepare(folder, challenge=False):
    folder.mkdir()
    cli = Path(__file__).resolve().parents[3] / "research-mentor" / "scripts" / "mentor.py"

    def run(args, payload=None):
        return json.loads(subprocess.check_output(
            [sys.executable, "-B", cli, "--window", "first", *args], cwd=folder, text=True,
            input=json.dumps(payload) if payload else ""))

    (folder / "notes.md").write_text("教学参考甲 v1 表一，仅比较固定阈值。全为模拟教学记录。", encoding="utf-8")
    run(["on"])
    for name, key, kind, depends, data in RECORDS:
        payload = dict(kind=kind, depends=depends, question=GOAL, finding="课堂模拟", next_step="核查", data=data)
        if key == "P":
            payload["files"] = run(["fingerprint", "notes.md"])["files"]
        run(["card", name, key, "--rev", "0"], payload)
    for rev, (action, row) in enumerate([("open", PLAN), ("discuss", DISCUSSION), ("recheck", RECHECK)]):
        run(["proposal", "I", action, "--rev", str(rev)], row)
    run(["save", "L", "--rev", "0", "--question", "编辑表头", "--finding", "只调排版", "--next", "核格式"])
    if challenge:
        run(["proposal", "I", "confirm", "--rev", "3"], YES)
        (folder / "second.md").write_text(TEXT, encoding="utf-8")
        run(["card", "reading", "X", "--rev", "0"], dict(
            question=GOAL, finding="教学参考乙", next_step="核表二", kind="evidence", data=NEW,
            files=run(["fingerprint", "second.md"])["files"]))
        return CHALLENGE
    return PROMPT


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--challenge", action="store_true")
    args = parser.parse_args()
    print(prepare(args.folder, args.challenge))
