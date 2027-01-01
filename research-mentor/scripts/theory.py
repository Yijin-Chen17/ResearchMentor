"""Inspect local proof obligations, without claiming to verify mathematical truth."""
from graphlib import TopologicalSorter, CycleError
import re

from guidance import module, public_work

ANCHORS = {"theory": ("target", "object", "goal", "assumptions")}
TITLES = {"theory": "推导与证明"}
FIELDS = {"theory": {"target": "原命题与量词次序", "goal": "目标类型", "object": "主对象及定义域",
                     "notation": "符号、维度与固定或变化的量", "boundary": "边界与反例检查",
                     "root_step": "目标步骤 ID"}}
TABLES = {"theory": {
    "assumptions": {"premise": "假设 ID", "condition": "条件与使用范围"},
    "steps": {"step": "步骤 ID", "statement": "子结论", "mode": "推理类型",
              "uses": "直接依赖的步骤，逗号分隔或 -", "requires": "所用假设，逗号分隔或 -",
              "proof_state": "完成情况", "warrant": "推导依据、反例、待补缺口或精读卡 ID@位置"}}}
CODES = {"goal": ("exact", "approximation", "interpretation"),
         "mode": ("identity", "lemma", "approximation", "interpretation"),
         "proof_state": ("derived", "cited", "gap", "refuted")}
LABELS = {"exact": "精确命题", "identity": "恒等变形", "lemma": "条件命题", "approximation": "近似",
          "interpretation": "解释", "derived": "已写推导", "cited": "引用结果", "gap": "论证缺口",
          "refuted": "已给反例"}


def indexed(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        if not re.fullmatch(r"[\w.-]{1,80}", key) or key == "-" or key in result:
            raise ValueError(f"Invalid or repeated {field}: {key}")
        result[key] = row
    return result


def references(raw, table):
    keys = [] if raw == "-" else [k.strip() for k in raw.split(",")]
    if len(set(keys)) != len(keys) or not set(keys) <= table.keys():
        raise ValueError(f"Unknown or repeated reference: {raw}")
    return keys


def validate(note, read):
    data = note["card"]["data"]
    inspect(data)
    for row in data["steps"]:
        if row["proof_state"] != "cited":
            continue
        paper, _, at = row["warrant"].partition("@")
        if paper not in note["depends"]:
            raise ValueError("Bind the cited reading ID and location with ID@location")
        source = read(paper, note["depends"][paper])
        if (module(source) != "reading" or not public_work(source)
                or not any(r["level"] == "body" and r["at"] == at for r in source["card"]["data"]["evidence"])):
            raise ValueError("Locate the cited result in the paper body")


def inspect(data):
    steps = indexed(data["steps"], "step")
    assumptions = indexed(data["assumptions"], "premise")
    root = data["root_step"]
    if root not in steps or steps.keys() & assumptions.keys():
        raise ValueError("Name the final step and keep premise IDs distinct from step IDs")
    edges = {k: references(row["uses"], steps) for k, row in steps.items()}
    try:
        order = list(TopologicalSorter(edges).static_order())
    except CycleError as error:
        raise ValueError(f"Circular derivation: {error.args[1]}") from error
    needed = {root}
    for k in reversed(order):
        if k in needed:
            needed.update(edges[k])
    blockers, failed, used, reasons = [], set(), set(), {}
    for k in order:
        row = steps[k]
        premises = references(row["requires"], assumptions)
        if k not in needed:
            continue
        used.update(premises)
        inherited = [key for key in edges[k] if key in failed]
        why = []
        if row["proof_state"] in {"gap", "refuted"}:
            why.append(row["proof_state"])
        if row["mode"] == "interpretation" and data["goal"] != "interpretation":
            why.append("interpretation_only")
        if row["mode"] == "approximation" and data["goal"] == "exact":
            why.append("approximation_only")
        if why or inherited:
            failed.add(k)
            reasons[k] = dict(reasons=why, blocked_by=inherited)
        if why and not inherited:
            blockers.append(dict(step=k, reasons=why, statement=row["statement"], warrant=row["warrant"]))
    return dict(target=data["target"], goal=data["goal"], root_step=root, root_statement=steps[root]["statement"],
                order=[k for k in order if k in needed], dependencies=edges, affected=reasons,
                detached=sorted(steps.keys()-needed), unused=sorted(assumptions.keys()-used),
                citations=[k for k in order if k in needed and steps[k]["proof_state"] == "cited"],
                blockers=blockers, next=blockers[0]["step"] if blockers else "check_statement",
                scope="仅检查所登记的依赖、缺口和推理类型。须另核原命题与末步等价、定理前提和推导正确性。")


def validate_route(note, old, key, graph, read):
    validate(note, read)


def inspect_route(key, graph, read, root, predictions, split):
    return inspect(graph.notes[key]["card"]["data"])
