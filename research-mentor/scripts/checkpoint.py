"""Reconcile a prediction against the versioned plan and actual attempts."""
from collections import defaultdict
import json

from guidance import module, public_work
from verification import cells, replay, uncovered


def study(primary, support, read, inspect):
    """Juxtapose checks, never pool outcomes or infer proof from completed runs."""
    keys = [*primary, *support]
    if not primary or len(set(keys)) != len(keys):
        raise ValueError("Choose at least one primary ID and assign each ID only once")
    kinds = {}
    for key in keys:
        note = read(key)
        if not public_work(note) or module(note) not in {"plan", "analysis"}:
            raise ValueError("Use only research plan or analysis IDs")
        kinds[key] = module(note)

    plans, datasets = defaultdict(list), defaultdict(list)

    def row(key):
        check = inspect(key)
        if "private_record" in check["blockers"]:
            raise ValueError("Cannot inspect private evidence")
        # A stale checkpoint intentionally omits the underlying result. Do not
        # fill it back in from the card or a newer version of its source plan.
        result = {field: check[field] for field in (
            "id", "rev", "plan", "plan_basis", "hypothesis", "rival", "prediction",
            "criterion", "success", "stop", "dataset", "exposure", "route", "review",
            "blockers", "quality", "alerts", "panels",
        ) if field in check}
        result["kind"] = kinds[key]
        if "conclusion" in check:
            result["recorded_conclusion"] = check["conclusion"]
        if "plan" in check:
            plans[check["plan"]].append(key)
        if check.get("dataset"):
            datasets[check["dataset"]].append(key)
        if "cells" in check:
            grid_rows = check["cells"]
            result["planned_cells"] = len(grid_rows)
            result["missing_cells"] = [
                dict(arm=c["arm"], slot=c["slot"], attempts=[a["id"] for a in c["attempts"]])
                for c in grid_rows if not c["completed"]
            ]
            if kinds[key] == "analysis":
                result["omitted_cells"] = [
                    dict(arm=c["arm"], slot=c["slot"], completed=c["completed"])
                    for c in grid_rows if c["completed"] and not c["included"]
                ]
        return result

    main = [row(k) for k in primary]
    extra = [row(k) for k in support]
    return dict(primary=main, support=extra,
                shared_plans={k: v for k, v in plans.items() if len(v) > 1},
                shared_datasets={k: v for k, v in datasets.items() if len(v) > 1},
                scope="仅核指定方案和分析的当前版本。主辅角色仅用于本次对照。"
                      "标识不同不能证明独立，运行齐全不能证明主张，辅助结果不能补缺失的主证据。")


def previous_uses(db, plan, read):
    """Use append order, including superseded attempts. A renamed plan cannot hide past use."""
    dataset = plan["card"]["data"].get("dataset")
    if not dataset:
        return []
    rows = db.execute("""SELECT id, rev, body FROM notes WHERE rowid <
        (SELECT rowid FROM notes WHERE id=? AND rev=?) ORDER BY rowid""", (plan["id"], plan["basis"]))
    prior = {}
    for key, rev, body in rows:
        old = json.loads(body)
        if module(old) != "run" or not public_work(old):
            continue
        run = old["card"]["data"]
        p = run["plan"]
        if p != "?" and run["execution"] == "completed":
            source = read(p, old["depends"][p])
            if public_work(source) and source["card"]["data"].get("dataset") == dataset:
                prior[key] = dict(id=key, rev=rev, plan=p)
    return list(prior.values())


def grid(plan, graph, read, selected):
    expected = cells(plan["card"]["data"])
    attempts = defaultdict(list)
    for key in sorted(graph.children.get(plan["id"], {})):
        record = graph.notes[key]
        if module(record) != "run" or not public_work(record):
            continue
        run = record["card"]["data"]
        if run["plan"] != plan["id"]:
            continue
        version = read(plan["id"], record["depends"][plan["id"]])
        if version["basis"] != plan["basis"]:
            continue
        attempts[run["arm"], run.get("slot", "-")].append(
            dict(id=key, rev=record["rev"], status=run["execution"], review=graph.check(record),
                 selected=key in selected, artifact=run["artifact"]))
    result = []
    for arm, slot in expected:
        records = attempts[arm, slot]
        ready = [r["id"] for r in records if r["status"] == "completed" and not r["review"]]
        result.append(dict(arm=arm, slot=slot, attempts=records, completed=ready,
                           included=[k for k in ready if k in selected]))
    return result


def thresholds(root, rules, table, selected):
    from paired import compare
    from memory import Conflict

    chosen = {(c["arm"], c["slot"]): selected[c["included"][0]] for c in table}
    results = []
    for rule in rules:
        pair = [chosen[rule[k], rule["slot"]] for k in ("control_arm", "test_arm")]
        a, b = [row["card"]["data"]["artifact"] for row in pair]
        controls = [] if rule["match"] == "-" else [s.strip() for s in rule["match"].split(",")]
        info = dict(rule, met=None)
        try:
            result = compare(root, a, b, rule["unit"], rule["metric"], rule["direction"],
                             rule["scale"], controls, minimum=rule["minimum"])
            if any(result["files"][p] != run["files"][p] for p, run in zip((a, b), pair)):
                raise ValueError("Input versions changed")
            if int(rule["count"]) != result["count"]:
                raise ValueError(f"Unexpected paired count: {result['count']}")
            info.update(met=result["criterion_met"], change=result["mean_change"], unit_label=result["change_unit"])
        except (Conflict, OSError, ValueError, ArithmeticError, RuntimeError) as error:
            info["error"] = str(error)
        results.append(info)
    return results


def evaluate(key, graph, read, db, root):
    note = read(key)
    name, flags = module(note), graph.check(note)
    if name not in {"analysis", "plan"}:
        raise ValueError("Use a plan or analysis ID")
    result = dict(id=key, rev=note["rev"], review=flags, route="recheck", blockers=[], numbers=[],
                  scope="按绑定版本、已登记尝试和人工判读核查。核查不能证明独立性、效应或因果关系。")
    if not public_work(note):
        return dict(result, blockers=["private_record"])
    if flags:
        return result
    data = note["card"]["data"]
    selected = {}
    if name == "analysis":
        for row in data["runs"]:
            run_id = row["run"]
            selected[run_id] = read(run_id, note["depends"][run_id])
            if not public_work(selected[run_id]):
                return dict(result, blockers=["private_record"])
        plans = {run["card"]["data"]["plan"] for run in selected.values()}
        result.update(numbers=replay(root, note), unbound_numbers=uncovered(name, data),
                      conclusion=data["conclusion"], quality=data["quality"], judgment=data.get("judgment"))
        if len(plans) != 1 or "?" in plans:
            return dict(result, route="explore", blockers=["unplanned_or_multiple_plans"])
        plan = read(next(iter(plans)))
        if not public_work(plan):
            return dict(result, blockers=["private_record"])
    else:
        plan = note
    spec = plan["card"]["data"]
    prior = previous_uses(db, plan, read)
    table = grid(plan, graph, read, selected)
    result.update(plan=plan["id"], plan_basis=plan["basis"], hypothesis=spec["hypothesis"],
                  rival=spec["rival"], contrasts=spec.get("contrasts"), unit=spec["unit"],
                  controls=spec["controls"], uncertainty=spec["uncertainty"], budget=spec["budget"],
                  prediction=spec.get("prediction"), success=spec.get("success"), stop=spec.get("stop"),
                  criterion=spec["criterion"], metric=spec["metric"], exposure=spec.get("exposure", "unknown"),
                  dataset=spec.get("dataset"), prior_uses=prior, cells=table)
    reasons = result["blockers"]
    if any(not c["completed"] for c in table):
        reasons.append("missing_cells")
    if name == "plan":
        return dict(result, route="complete_runs" if reasons else "inspect_results")
    if any(not c["included"] and c["completed"] for c in table):
        reasons.append("omitted_cells")
    if any(len(c["completed"]) > 1 for c in table):
        reasons.append("multiple_successes_per_cell")
    digests = [run["files"][run["card"]["data"]["artifact"]] for run in selected.values()
               if run["card"]["data"]["artifact"] in run["files"]]
    if len(set(digests)) < len(digests):
        reasons.append("identical_artifacts")
    if any(not row["matches"] for row in result["numbers"]):
        reasons.append("number_mismatch")
    if data["quality"] == "confounded" or data.get("integrity") == "invalid":
        reasons.append("invalid_comparison")
    if data["quality"] == "incomplete":
        reasons.append("incomplete")
    if reasons:
        repair = {"number_mismatch", "identical_artifacts", "invalid_comparison", "multiple_successes_per_cell"}
        return dict(result, route="repair" if repair.intersection(reasons) else "supplement")

    if "rules" in spec:
        rules = thresholds(root, spec["rules"], table, selected)
        result["thresholds"] = rules
        if any(r["met"] is None for r in rules):
            return dict(result, route="repair", blockers=["threshold_unverified"])
        passed = all(r["met"] for r in rules)
        if ((data["conclusion"] == "supports" and not passed)
                or (data["conclusion"] == "against" and passed)):
            return dict(result, route="recheck", blockers=["verdict_conflict"])
    if data.get("integrity") != "checked" or result["unbound_numbers"]:
        reasons.append("verify_evidence")
    if data.get("test_role") != "primary_test" or result["exposure"] != "fresh" or prior:
        reasons.append("exploratory_or_seen")
    if data.get("precision") != "adequate" or data["conclusion"] in {"mixed", "undetermined"}:
        reasons.append("uncertain")
    if data.get("protection") not in {"met", "not_applicable"}:
        reasons.append("check_protection")
    if "verify_evidence" in reasons:
        route = "recheck"
    elif "exploratory_or_seen" in reasons:
        route = "explore"
    elif "check_protection" in reasons:
        route = "narrow"
    elif reasons:
        route = "supplement"
    else:
        route = "review_alternatives" if data["conclusion"] == "against" else "review_support"
    return dict(result, route=route)
