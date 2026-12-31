"""Write a single synthetic robot study to a new temporary directory."""
import argparse
import json
from pathlib import Path


def prepare(folder, boundary=False):
    data = json.loads(Path(__file__).with_name("robot.json").read_text(encoding="utf-8"))
    if boundary:
        data["complete.csv"] = data["complete.csv"].replace("A,d,4,7", "A,d,4,6")
    folder.mkdir()
    for path, text in data.items():
        (folder / path).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--boundary", action="store_true")
    args = cli.parse_args()
    prepare(args.folder, args.boundary)
