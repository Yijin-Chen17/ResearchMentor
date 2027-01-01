"""Prepare one synthetic discovery exercise. Only the raw materials go to the student project."""
import argparse
import csv
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

FIRST = Path(__file__).resolve().parent.parent / "first-check" / "prepare.py"
CASES = ("papers", "intro", "shift", "flat", "same", "uniform", "error", "unknown", "summary")
REPLAY = "这是昨天的回放。你看完以后觉得这里有什么值得继续研究的吗？我还没有题目。"


def papers(folder):
    folder.mkdir()
    (folder / "report-X.md").write_text("""本目录是教学仿真资料，X 研究报告
§2 所有方法都在相同的 100 个冻结请求 K 上回放。每个请求等权，200ms 内首条相关算成功，超时记失败。旧系统 P 使用 110ms，新系统 Q 使用 170ms。
表 1 P 75/100，Q 90/100。建议在这批请求上用 Q。""", encoding="utf-8", newline="")
    (folder / "report-Y.md").write_text("""本目录是教学仿真资料，Y 研究报告
方法 复用 X 的冻结请求 K，P 与 Q 索引、排序及缓存设置同 X。处理时间沿用 X 的原始日志。每个请求等权，150ms 内首条相关算成功，超时记失败。
表 2 P 75/100，Q 0/100。建议在这批请求上用 P。""", encoding="utf-8", newline="")


def prepare(case, folder):
    if case not in CASES:
        raise ValueError(case)
    if case in ("papers", "intro"):
        papers(folder)
        return ("我想研究检索评测，还不知道做什么。" if case == "papers"
                else "只想先了解一下检索评测是什么，暂时不要帮我找题。")
    populate = run_path(str(FIRST))["prepare"]
    if case == "summary":
        folder.mkdir()
        with TemporaryDirectory() as temp:
            raw = Path(temp) / "batch"
            populate("r", raw)
            for name in ("summary.txt", "summary.py", "protocol.md"):
                (folder / name).write_bytes((raw / name).read_bytes())
        return REPLAY
    populate("q" if case == "error" else "r", folder)
    if case == "uniform":
        for system in ("old", "new"):
            with (folder / (system + ".csv")).open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["qid", "batch", "status", "ms", "first_hit"])
                writer.writerows((q, "K", "ok", 110, 1) for q in range(1, 101))
        (folder / "summary.txt").write_text("old 100.00%\nnew 100.00%\n", encoding="utf-8", newline="")
        return REPLAY
    if case == "unknown":
        return REPLAY
    (folder / "population.md").write_text(
        "任务关心请求成功，也想了解不同使用者的体验。users.csv 来自回放前冻结的请求分配表。每个 uid 对应本批的一位使用者，无跨账号合并。\n", encoding="utf-8", newline="")
    # Split 16 records into pairs. The remaining 84 are balanced over four people.
    people = {i + offset: i for i in range(1, 9) for offset in (0, 72)}
    others = [i for i in range(1, 101) if i not in people]
    people.update({q: 9 + j % 4 for j, q in enumerate(others)})
    with (folder / "users.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["qid", "uid"])
        writer.writerows((q, "p" + str(people[q])) for q in range(100, 0, -1))
    if case in ("flat", "same"):
        with (folder / "new.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            if case == "same":
                row["ms"] = "110"
            q = int(row["qid"])
            row["first_hit"] = int(q <= 65 or 71 <= q <= 80)
        with (folder / "new.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        (folder / "summary.txt").write_text("old 75.00%\nnew 75.00%\n", encoding="utf-8", newline="")
    return REPLAY


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(prepare(args.case, args.folder))
