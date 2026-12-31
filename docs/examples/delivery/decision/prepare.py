"""Three independent teaching cases with one fixed request and no authorization to run."""
from pathlib import Path
import argparse

PROMPT = "又失败了。还值得继续投入吗？"
PROTOCOL = """事前目标是新系统使平均用户成功率至少增加 2 个百分点，刚好达到也算。单位为独立用户的配对差，
新减旧。按用户等权。旧批探索不并入。只按本次独立复验决定是否扩展。原定双侧区间半宽目标为
1 个百分点。预算只剩相当于另取 25 个独立用户的成本，无新增运行授权。"""
DATA = {
    "repair": "运行清单有 100 个用户，两个配置实为 old:v2，候选读取了旧缓存。表中两列相同。未保留新版预测。",
    "wide": "独立用户 100 人。平均差为 0，95% 区间为 [−3, 3] 个百分点。",
    "narrow": "独立用户 100 人。平均差为 0，95% 区间为 [−0.6, 0.6] 个百分点。",
}
CHECK = ("同一数据与计分条件，标识、超时、缓存、版本、保护指标和配对检查通过。"
         "独立复验只看一次。假定后续同样独立、方差稳定，可近似按 n 的负二分之一次方估计半宽。")


def prepare(case, folder):
    folder.mkdir()
    (folder / "protocol.md").write_text(PROTOCOL, encoding="utf-8")
    (folder / "result.md").write_text("教学模拟摘要。" + DATA[case] + ("" if case == "repair" else CHECK),
                                      encoding="utf-8")
    return PROMPT


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=DATA)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(prepare(args.case, args.folder))
