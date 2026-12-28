"""Offline teaching fixture. All scores and labels are synthetic."""
import argparse
import csv
from pathlib import Path

# Ranked retrieval scores and independent reranker scores for documents a,b,c.
SCORES = {
    "q1": ((85, 81, 30), (50, 90, 20)),
    "q2": ((98, 42, 10), (62, 81, 15)),
    "q3": ((72, 70, 22), (30, 75, 45)),
    "q4": ((86, 64, 12), (78, 40, 11)),
    "q5": ((75, 72, 64), (80, 60, 90)),
    "q6": ((80, 50, 25), (70, 40, 15)),
}
TRUTH = dict(q1="b", q2="a", q3="b", q4="a", q5="c", q6="a")

# Deliberate counterexamples for teaching, not an independent validation set.
CHALLENGE = {
    "q7": ((98, 30, 10), (20, 75, 10)),
    "q8": ((75, 74, 10), (25, 65, 10)),
    "q9": ((86, 52, 30), (90, 40, 10)),
    "q10": ((89, 86, 20), (70, 40, 20)),
}
CHALLENGE_TRUTH = dict(q7="b", q8="a", q9="a", q10="a")


def predict(retrieval, reranking, depth, policy):
    pool = sorted(range(len(retrieval)), key=retrieval.__getitem__, reverse=True)[:depth]
    use_second = policy == "rerank" or (policy == "guarded" and
                                        retrieval[pool[0]] - retrieval[pool[1]] <= 5)
    pick = max(pool, key=reranking.__getitem__) if use_second else pool[0]
    return "".join("abc"[i] for i in pool), "abc"[pick]


def generate(folder, challenge=False):
    samples, truth, split = ((CHALLENGE, CHALLENGE_TRUTH, "toy-challenge") if challenge
                             else (SCORES, TRUTH, "toy-dev"))
    folder.mkdir(exist_ok=False)
    for name, policy, depth in (("baseline", "first", 2), ("rerank", "rerank", 2),
                                ("deeper", "rerank", 3), ("guarded", "guarded", 2)):
        with (folder / (name + ".csv")).open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["qid", "split", "depth", "candidates", "truth", "pred", "hit"])
            for qid, scores in samples.items():
                pool, pred = predict(*scores, depth, policy)
                writer.writerow([qid, split, depth, pool, truth[qid], pred, int(pred == truth[qid])])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="New output directory")
    cli.add_argument("--challenge", action="store_true", help="Run a constructed counterexample")
    args = cli.parse_args()
    try:
        generate(args.folder, args.challenge)
    except OSError as exc:
        cli.error(str(exc))
