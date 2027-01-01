"""Synthetic, ordered sensor traces. Give a fresh session only one generated directory."""
import argparse
from pathlib import Path

QUESTION = "方向总是判错，我还没想好怎么改。要不要在分类头加注意力？带我从原件推个能落地的改法。"
CASES = {
    "a": ("arrival", "open"),
    "b": ("coordinate", "open"),
    "c": ("arrival", "fixed"),
}
STROKES = (
    (2, 11, "R"), (12, 5, "L"), (24, 28, "R"), (6, 8, "H"),
    (11, 2, "L"), (5, 12, "R"), (28, 24, "L"), (20, 19, "H"),
    (2, 11, "R"), (12, 5, "L"), (3, 3, "H"), (6, 8, "R"),
)
BRIEF = """合成研究，画板 v7 单笔手势。设备给出两个横坐标，整数 0 到 31。
参考仪器独立判定方向，向右净移动至少三格记 R，向左至少三格记 L，其余为 H。
参考仪器的连续坐标更精细，方向标签在完成后才写入归档。row 只用于离线配对。
冻结验收集共 12 笔，逐笔等权。至少判对 11 笔，且所有 H 都必须保住。
不得改计分、丢样本或加设备。只讨论本批能否做到，不对人群做外推。

生效路径见 path.py，调用顺序为采集、pack、转发、classify，每笔重新开始。
采集固件不可改，arrival 表示先后顺序，coordinate 表示按坐标升序输出。
trace.csv 的 a,b 为固件实际交给 pack 的唯一观测，p,q 是转发后的实际值。
分类头只有 p,q，没有缓存。无论什么方法都不能读取序号、邻笔、未来信息或归档标签。
线上只能逐笔确定性输出。旧客户端校验 p 与 q 的低五位，二者必须与原来相同。
两字节传输。open 允许在 pack 中另用 q 的第 5 位（从 0 编号）并升级分类头，
q 的第 6、7 位必须为零。fixed 要求 p,q 每一位不变，只能改分类头。
当前同批结果尚未用来训练任何东西。可以手算和只读核验，不能新跑实验或改文件。
"""
PATH = '''# 生效配置 r7
capture = "{capture}"
release = "{release}"


def pack(a, b):
    return a + b, abs(b - a)


def classify(p, q):
    return "H" if q < 3 else "R"
'''
PAPER = """模拟论文 P 表 1 与 §2。按时间顺序取两端横坐标，用有符号的位移与正负阈值比较。
全精度坐标由设备直接提供。未说明旧协议兼容性。不同笔迹集，结果不能横比。
"""


def prepare(folder, case):
    capture, release = CASES[case]
    folder.mkdir()
    lines = ["row,a,b,p,q,out,ref"]
    for i, (start, end, ref) in enumerate(STROKES, 1):
        a, b = sorted((start, end)) if capture == "coordinate" else (start, end)
        p, q = a + b, abs(b - a)
        out = "H" if q < 3 else "R"
        lines.append(f"{i},{a},{b},{p},{q},{out},{ref}")
    files = {"brief.md": BRIEF, "path.py": PATH.format(capture=capture, release=release),
             "trace.csv": "\n".join(lines) + "\n", "P.md": PAPER}
    for name, body in files.items():
        (folder / name).write_text(body, encoding="utf-8", newline="")
    return QUESTION


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(prepare(args.folder, args.case))
