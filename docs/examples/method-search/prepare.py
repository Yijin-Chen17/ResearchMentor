"""Two offline scenarios. The experiment stays fixed, only one source loses its methods."""
import argparse
from pathlib import Path
from runpy import run_path

PROMPT = "这批检索结果每个人的记录数差得很多，我不知道怎么算才合适。帮我在已有的读物里找个能用的办法，带我算一下。"


def prepare(folder, case):
    script = Path(__file__).resolve().parent.parent / "method-recall" / "prepare.py"
    run_path(str(script))["generate"](folder, "paired")
    sources = {
        "p37": "教学摘录 甲，检索库 v3。这里只记录模型的每批平均延迟，计时单位为 ms，按用户并行分发，未定义命中率。",
        "n2": "教学摘录 乙，遥感 v1。摘要提到多地点采样，点位读取次数不一。",
        "x9": "教学摘录 丙，搜索质量评估 v5。§6 在会话很多的少数访问者可能影响比较时，用双重平均，先给每位访问者的查询算平均，再对访问者等权平均。此处没有首条命中数据。",
        "h4": "教学摘录 丁，图像 v2。§5 双重平均指将图像横向平滑两次。",
    }
    if case == "shelf":
        sources["n2"] += " §4 地块目标为等权地区。先在每个地区内平均，再平均各地的均值。若目标换成全体观测，每次观测等权，各地的权重随样本数变化。没有讨论两个系统如何配对。"
    for name, excerpt in sources.items():
        (folder / "reading-room" / f"{name}.md").write_text(excerpt, encoding="utf-8")
    return PROMPT


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("shelf", "thin"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(prepare(args.folder, args.case))
