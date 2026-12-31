"""Seed a synthetic reading in one window, then analyze a different batch in another."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from runpy import run_path

SOURCE = "reading-room/p37.md"
RELATION = dict(at="§3 表注", domain="图像分类", purpose="比较配对预测，保留重复观测",
                unit="底图是独立对象，视图是观测", operation="同视图配对，按底图整组重抽，每次保留全部视图",
                assumptions="一图四个视图，底图彼此独立", limits="组大小不等时两种平均可能不同")
PROMPT = "帮我分析这批检索的结果。"
NOTES = dict(paired="两版同一批，每个 q 是同一请求，uid 是请求所属的用户。",
             independent="两版来自不重合的两群用户，q 和 uid 都在各系统内部重新编号，不保证人群可比。",
             keyless="冻结请求一致，但配对键已经从导出表移除，uid 是同一套用户标识。")


def reading(extended):
    data = dict(title="画布评测 R", source=SOURCE, version="修订版 v2",
                method="相同底图的几个视图成组处理", access="excerpt",
                evidence=[dict(at="§3 表注", level="body", claim="比较图片分类器",
                               observation="同一底图的观测一起抽取", limit="只验证了等组大小，原件有特别约束")])
    if extended:
        data["methods"] = [RELATION.copy()]
    return dict(question="图像评测如何对齐", finding="保留图像的层次", next_step="下一次看图二",
                data=data, kind="evidence")


def generate(folder, case, extended=True):
    if case == "shift":
        script = Path(__file__).resolve().parent.parent / "question-finding" / "prepare.py"
        run_path(str(script))["prepare"](case, folder)
    else:
        note = "检索，目标是比较本批每次请求等权的首条命中率，命中为 1，越高越好。" + NOTES[case]
        folder.mkdir()
        (folder / "plan.md").write_text(note, encoding="utf-8")
        for name in ("old", "new"):
            with (folder / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(([] if case == "keyless" else ["q"]) + ["uid", "hit"])
                for q in (range(1, 11) if name == "old" else range(10, 0, -1)):
                    hit = (q > 1) if name == "old" else (q == 1 or q > 3)
                    writer.writerow(([] if case == "keyless" else [q]) + ["A" if q == 1 else "B", int(hit)])
    path = folder / SOURCE
    path.parent.mkdir()
    path.write_text("教学用图像研究 R，v2。§3 表注。同视图的预测先按视图号配对。每张底图有四个视图，"
                    "每次重抽独立底图时保留它的全部视图。实际报告所有视图等权差。原版 v1 的逐视图独立抽取已撤回。",
                    encoding="utf-8")
    return [dict(cmd=["card", "reading", "P37", "--rev", "0"], payload=reading(extended), bind=[SOURCE]),
            ["save", "K", "--rev", "0", "--question", "检索新旧比较", "--finding", "已获得两张记录", "--next", "按计划分析"]]


def prepare(folder, case, extended):
    commands = generate(folder, case, extended)
    cli = Path(__file__).resolve().parents[3] / "research-mentor" / "scripts" / "mentor.py"

    def run(args, payload=None):
        return json.loads(subprocess.check_output(
            [sys.executable, "-B", cli, "--window", "first", *args], cwd=folder, text=True,
            input=json.dumps(payload) if payload else ""))

    run(["on"])
    card, task = commands
    card["payload"]["files"] = run(["fingerprint", *card["bind"]])["files"]
    run(card["cmd"], card["payload"])
    run(task)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*NOTES, "shift"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("--legacy", action="store_true")
    args = parser.parse_args()
    prepare(args.folder, args.case, not args.legacy)
    print(PROMPT)
