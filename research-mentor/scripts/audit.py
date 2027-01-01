"""Read-only evidence views. Follow bound revisions, never navigation links."""
from collections import defaultdict

import cards
import discovery
import impact
import verification
from guidance import PRACTICE, module


def matrix(keys, read, check):
    """Keep version conflicts visible. Identity alone cannot establish independent studies."""
    if len(set(keys)) != len(keys):
        raise ValueError("Request each reading ID once")
    groups = defaultdict(list)
    papers = []
    for key in keys:
        note = read(key)
        if module(note) != "reading":
            raise ValueError(f"{key} is not a reading card")
        data = note["card"]["data"]
        identity = cards.source_identity(data["source"])
        groups[identity].append(key)
        flags = check(note)
        paper = {k: data[k] for k in ("title", "source", "version", "access")}
        rows = [] if flags else data["evidence"]
        papers.append(dict(**paper, id=key, rev=note["rev"], review=flags,
                           method=None if flags else data["method"], evidence=rows,
                           body_locations=[e["at"] for e in rows if e["level"] == "body"]))
    return dict(papers=papers, shared_sources=[ids for ids in groups.values() if len(ids) > 1],
                scope="同源标识只提示核对版本。正文位置仍须核实。不同标识可能共享研究或数据。")


def inspect(note, parents, warn):
    """Suggest concrete follow-ups. These signals do not grade or block exploratory research."""
    name = module(note)
    data = note.get("card", {}).get("data", {})
    sources = {module(n) for n in parents.values()}
    bound = bool(note["files"] or parents)
    if name == "survey":
        unfinished = impact.pending_queries(data)
        if unfinished:
            warn("unfinished_search", "核对实际执行情况及未覆盖渠道。", unfinished)
        pending = [r["title"] for r in data["papers"] if r["decision"] == "pending"]
        if pending:
            warn("screen", "回到待筛原文，区分缺信息与明确不满足。", pending)
    elif name == "reading" and not any(r["level"] == "body" for r in data["evidence"]):
        warn("no_body", "只有题录或摘要，回查正文与附录再判断机制。")
    elif name == "overlap":
        disputed, _ = discovery.comparison_sources(data, parents)
        if disputed:
            warn("comparison_conflict", "核对原版本，拆分不同条件或保留未知。", disputed)
        unknown = [r["claim"] for r in data["comparisons"] if r["verdict"] == "unknown"]
        if unknown:
            warn("unknown", "补对应位置或保留查新范围限制。", unknown)
    elif name == "transfer" and data["backsearch"] == "?":
        warn("missing_return", "把来源方法名、旧称和操作带回目标领域查找既有迁移。")
    elif name == "value":
        pending = [r["claim"] for r in data["residuals"] if r["treatment"] in {"reframe", "unresolved"}]
        if pending:
            warn("recheck_delta", "重新检索改写后的主张和缺失原件。", pending)
    elif name == "idea" and data["rival"].strip() == data["hypothesis"].strip():
        warn("rival", "竞争解释与假设相同，换一个有不同预测的解释。")
    elif name == "plan" and len(data["arms"]) == 1:
        warn("one_arm", "若要归因，指出实际对照来自哪里。单组可用于试跑。")
    elif name == "run":
        if data["plan"] == "?":
            warn("unplanned", "未绑定方案，核对当时判据，标清探索性分析。")
        if data["execution"] != "completed":
            warn("unfinished", "回查运行状态和原始产物。", [data["execution"]])
    elif name == "analysis":
        if data["quality"] != "comparable" or data["conclusion"] != "supports":
            warn("limit", "核对混杂、反例和结论边界，保留负结果。",
                 [data["quality"], data["conclusion"]])
        artifacts = defaultdict(list)
        for row in data["runs"]:
            key = row["run"]
            run = parents[key]
            path = run["card"]["data"]["artifact"]
            if path in run["files"]:
                artifacts[run["files"][path]].append(key)
        for ids in artifacts.values():
            if len(ids) > 1:
                warn("same_bytes", "产物字节相同。核对日志、组别和提取行，勿重复计算独立运行。", ids)
    elif name == "diagnosis" and len(data["checks"]) == 1:
        warn("single_cause", "只列了一种原因。用负对照排除更早的输入或测量偏差。")
    elif name == "improvement" and len(data["options"]) == 1:
        warn("single_option", "说明与不改动或更便宜的替代方案相比能学到什么。")
    elif name == "claim" and data["support"] == "pending":
        warn("pending_claim", "主张尚待验证，核对是否已写成结论。", [data["statement"]])
    elif name == "paper" and "claim" not in sources:
        warn("claim_link", "未直接绑定贡献卡，逐段找主张与依据。")
    elif name == "figure" and "analysis" not in sources:
        warn("figure_source", "若为结果图，从原始数据复算一个点和误差线。")
    elif name == "review" and not bound:
        warn("draft_version", "核对被审版本及读者实际能看到的证据。")
    elif name == "revision":
        review = parents[data["review_id"]]["card"]["data"]
        responses = {r["issue"]: r for r in data["responses"]}
        for issue in review["issues"]:
            row = responses[issue["issue"]]
            state = row["response_state"]
            if state != "verified":
                warn("defense" if state == "defended" else "unresolved",
                     "按原验收条件复查保留理由或待改项。", [issue["issue"], issue["criterion"]])
    elif name in {"direction", "meeting", "milestone"} and not bound:
        warn("unbound", "未绑定可追溯材料，先核证据再据此决策或汇报。")


def audit(key, read, check, evaluate, root):
    """Show exactly what was cited even if a newer version changed its own sources."""
    records, findings, receipts, visited = [], [], [], set()
    numbers, checkpoints = [], []

    def visit(note):
        name, rev = note["id"], note["rev"]
        if (name, rev) in visited:
            return
        visited.add((name, rev))
        if note["kind"] == "profile" or module(note) in PRACTICE | {"reflection"}:
            records.append(dict(id=name, rev=rev, private=True))
            return
        parents = {k: read(k, v) for k, v in note["depends"].items()}
        for source in parents.values():
            visit(source)
        current = read(name)

        def warn(code, action, items=None):
            findings.append(dict(id=name, rev=rev, code=code, action=action, items=items or []))

        valid = False
        if current["basis"] != note["basis"]:
            warn("superseded", "引用依据已改，先对照新旧版本。", [current["rev"]])
        else:
            flags = check(current)
            if flags:
                warn("stale", "先核原件，再更新使用它的记录。", flags)
            else:
                valid = True
        inspect(note, parents, warn)
        if valid and module(note):
            data = note["card"]["data"]
            if module(note) == "analysis":
                result = evaluate(name)
                checkpoints.append(result)
                if result["blockers"]:
                    warn("checkpoint", "按原方案核验，保留探索边界。", result["blockers"])
                checks = result["numbers"]
            else:
                checks = verification.replay(root, note)
            for row in checks:
                numbers.append(dict(id=name, rev=rev, **row))
                if not row["matches"]:
                    warn("number_mismatch", "核对原句、分母与复算值。", [row])
            unbound = verification.uncovered(module(note), data)
            if unbound:
                warn("unverified_numbers", "未登记复算方式。区分编号与实测数字，回查原件。", unbound)
        if module(note) == "revision":
            data = note["card"]["data"]
            original = parents[data["review_id"]]
            issues = {r["issue"]: r for r in original["card"]["data"]["issues"]}
            drafts = {}
            for row in data["responses"]:
                issue = issues[row["issue"]]
                anchor = "not_verified"
                if row["response_state"] == "verified":
                    anchor = "stale_basis"
                    if valid:
                        path = row["target"]
                        if path not in drafts:
                            drafts[path] = (root / path).read_text(encoding="utf-8")
                        anchor = cards.revision_anchor(path, drafts[path], row["excerpt"])
                    if anchor != "source_only":
                        warn("revision_anchor", "按原验收条件核定当前清稿的唯一位置和上游依据。",
                             [row["issue"], anchor])
                receipts.append(dict(id=name, rev=rev, review_id=original["id"], review_rev=original["rev"],
                                     issue=row["issue"], severity=issue["severity"], original=issue["at"],
                                     concern=issue["concern"], criterion=issue["criterion"],
                                     state=row["response_state"], anchor_check=anchor, evidence=row["evidence"], reply=row["reply"],
                                     target=row["target"], at=row["at"], excerpt=row["excerpt"]))
        record = dict(id=name, rev=rev, current_rev=current["rev"], module=module(note),
                      files=sorted(note["files"]), depends=note["depends"])
        if module(note) == "transfer":
            transfer = note["card"]["data"]
            survey = parents.get(transfer["backsearch"])
            if survey:
                result = impact.return_progress(transfer, survey["card"]["data"])
                record["return_search"] = result
                if result["status"] in {"missing_return", "wrong_return_domain"}:
                    warn(result["status"], "回到指定目标方向核对已有变体，不把外域检索算成本域回查。", [result])
        records.append(record)

    visit(read(key))
    return dict(records=records, findings=findings, receipts=receipts, numbers=numbers, checkpoints=checkpoints,
                scope="按引用时的版本由上游到下游列出。未绑定的材料、数值与语义需另核。无提示不代表通过。")
