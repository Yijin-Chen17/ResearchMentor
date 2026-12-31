"""Render both synthetic sensitivity examples, only inside a newly created study."""
import argparse
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys


def render(folder):
    folder.mkdir()
    example = Path(__file__).resolve()
    prepare = runpy.run_path(str(example.parents[1] / "tables/prepare.py"))["prepare"]
    cli = example.parents[4] / "research-mentor/scripts/mentor.py"
    for case in ("unequal", "balanced"):
        study = folder / case
        prepare(case, study)

        def call(*args):
            return json.loads(subprocess.check_output(
                [sys.executable, "-B", cli, "--window", "draft", *args], text=True, cwd=study,
                env=dict(os.environ, MPLCONFIGDIR=str(folder.resolve() / "cache"))))

        call("on")
        call("resume")
        call("score-deadline", "old.csv", "--candidate", "new.csv", "--manifest", "assignment.csv",
             "--id", "qid", "--status", "status", "--ms", "ms", "--hit", "first_hit", "--limit-ms", "200",
             "--match", "batch", "--mapping", "users.csv", "--group", "uid", "--out", "derived")
        call("plot", "derived/baseline.csv", "derived/candidate.csv", "--id", "qid", "--metric", "hit",
             "--scale", "fraction", "--direction", "higher", "--manifest", "assignment.csv", "--match", "batch",
             "--group", "uid", "--labels", "Old", "New", "--measure", "On-time first hit", "--out", "charts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    render(parser.parse_args().folder)
