"""Rebuild a read-only design prompt. Keep the answer and all user IDs out of the study."""
import argparse
from pathlib import Path
import runpy
import shutil

PROMPTS = {
    "design": "活跃用户会不会把其他人的损失盖过去，导致我们选错系统？想做成诊断论文，先给我第一项实验的一页方案。",
    "repeat": "只想复现协议下的总表。先给我第一项实验的一页方案，有能直接核的顺手核一下。",
}


def prepare(case, path):
    origin = Path(__file__).resolve()
    runpy.run_path(str(origin.parents[2] / "first-check/prepare.py"))["prepare"]("r", path)
    shutil.copyfile(origin.with_name("context.md"), path / "context.md")
    return PROMPTS[case]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=PROMPTS)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(prepare(args.case, args.folder))
