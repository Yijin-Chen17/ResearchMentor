"""Reveal anonymized groups for a fixed replay, with a counterfactual assignment."""
import argparse
from pathlib import Path
import runpy

PROMPT = "两版都跑完了，用户映射也拿到了。带我整理成分析表，看看有没有总表看不出来的地方。"


def prepare(case, path):
    first = runpy.run_path(str(Path(__file__).resolve().parents[2] / "first-check/prepare.py"))
    first["prepare"]("r", path)
    first["write_rows"](path / "users.csv", ["qid", "uid", "batch"],
                        ((i, "b" if (71 <= i <= 80 if case == "unequal" else i > 50) else "a", "K")
                         for i in range(1, 101)))
    (path / "run.md").write_text("教学模拟。任务 1、2 结束，无重试。两版同配置，入队起计，毫秒。"
                                  "users.csv 为独立导出的 K 批匿名对应表。仅有本批两名用户。"
                                  "请求总表已看过，身份映射未用于原判据。", encoding="utf-8")
    return PROMPT


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("unequal", "balanced"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(prepare(args.case, args.folder))
