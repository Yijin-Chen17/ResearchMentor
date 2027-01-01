"""Create one synthetic A1.1 exercise in a new directory, without its grading key."""
import argparse
import csv
import json
from pathlib import Path
from random import Random

ARCHIVE = {"1": "H7", "2": "H2", "3": ""}
ISSUED = {"4": "07:58", "5": "", "6": "08:04"}
RETRIEVAL = ("q", "r", "s", "t")


def write_rows(path, columns, rows):
    rows = list(rows)
    Random(391 + len(path.name)).shuffle(rows)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def retrieval(folder, case):
    write_rows(folder / "assignment.csv", ["qid", "batch"], ((i, "K") for i in range(1, 101)))
    old = [(i, "K", "ok", 110, int(i <= 65 or 71 <= i <= 80))
           for i in range(1, 81 if case == "t" else 101)]
    new = [(i, "K", "ok", 170, int(i <= 72 or 81 <= i <= 98))
           for i in range(1, 101 if case == "r" else 81)]
    if case == "q":
        new.extend((i, "K", "timeout", 201, "") for i in range(81, 101))
    for arm, rows in (("old", old), ("new", new)):
        write_rows(folder / f"{arm}.csv", ["qid", "batch", "status", "ms", "first_hit"], rows)
    # Reproduce the supplied report exactly, including its original inclusion rule.
    summary = "old 93.75%" if case == "t" else "old 75.00%"
    (folder / "summary.txt").write_text(summary + "\nnew 90.00%\n", encoding="utf-8", newline="")


def prepare(case, folder):
    templates = json.loads(Path(__file__).with_name("materials.json").read_text(encoding="utf-8"))
    folder.mkdir()
    if case in ARCHIVE:
        files = templates["surface"]
        files["session.csv"] = files["session.csv"].format(archive=ARCHIVE[case])
    elif case in ISSUED:
        files = templates["visitors"]
        files["bulletin.csv"] = files["bulletin.csv"].format(issued=ISSUED[case])
    else:
        files = templates["retrieval"]
        retrieval(folder, case)
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8", newline="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*ARCHIVE, *ISSUED, *RETRIEVAL))
    parser.add_argument("folder", type=Path, help="A new folder outside the development checkout")
    args = parser.parse_args()
    prepare(args.case, args.folder)
