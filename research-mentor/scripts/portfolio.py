"""Project decisions are versioned separately from conversation focus."""
from guidance import module, public_work

KINDS = {"contract": "decision", "signal": "evidence"}
TITLES = {"contract": "研究契约与候选池", "signal": "证据影响复核"}
FIELDS = {
    "contract": {"problem": "当前主问题", "primary": "所选或拟选 idea ID", "authority": "选择来源",
                 "comparator": "最强的简单替代", "criterion": "主要成功判据和停止条件",
                 "seen": "截至决策时已看过的数据及结果", "resource": "预算单位",
                 "cap": "总预算（整数）", "spent": "累计已用（整数）", "change": "选择或变更理由与依据"},
    "signal": {"source_id": "精读或分析 ID", "at": "精读原文位置或分析中的运行 ID",
               "target_id": "需要复核的记录 ID", "relation": "证据关系", "why": "具体条件和影响范围"},
}
TABLES = {
    "contract": {"candidates": {"idea": "想法 ID", "cost": "下一次验证成本（整数）",
                                "rationale": "取舍及已有尝试", "restart": "切换或重启条件"}},
    "signal": {},
}
CODES = {"relation": ("investigate", "supports", "contradicts", "supersedes", "unrelated")}
LABELS = {"investigate": "待调查", "contradicts": "反驳", "supersedes": "取代", "unrelated": "核后无关"}


def validate(note, old, read):
    name = module(note)
    data = note["card"]["data"]
    if note["kind"] != KINDS[name]:
        raise ValueError(f"Use kind={KINDS[name]} for {name}")

    def linked(key, types):
        if key in note["depends"]:
            parent = read(key, note["depends"][key])
            if module(parent) in types and parent["kind"] != "profile":
                return parent
        raise ValueError(f"Bind a matching version of {key}")

    if name == "signal":
        source = linked(data["source_id"], {"reading", "analysis"})
        linked(data["target_id"], {"idea", "overlap", "value", "claim", "plan", "contract", "reading", "transfer",
                                   "theory", "benchmark", "systematic", "synthesis"})
        if data["source_id"] == data["target_id"]:
            raise ValueError("Choose two distinct records")
        if module(old) == "signal" and any(data[k] != old["card"]["data"][k] for k in ("source_id", "target_id")):
            raise ValueError("Use a new ID for a different evidence relationship")
        origin = source["card"]["data"]
        if module(source) == "reading":
            if not any(row["at"] == data["at"] and (row["level"] == "body" or data["relation"] == "investigate")
                       for row in origin["evidence"]):
                raise ValueError("Locate the evidence in the paper body or mark investigate")
        elif (data["at"] not in {r["run"] for r in origin["runs"]} or
              (data["relation"] in {"supports", "contradicts"} and origin["quality"] != "comparable")):
            raise ValueError("Locate a run and check comparability")
        return

    choices = {r["idea"] for r in data["candidates"]}
    if len(choices) != len(data["candidates"]) or data["primary"] not in choices:
        raise ValueError("Include the primary idea and list each candidate once")
    for key in choices:
        linked(key, {"idea"})
    for amount in [data["cap"], data["spent"], *(r["cost"] for r in data["candidates"])]:
        if not amount.isascii() or not amount.isdigit() or len(amount) > 16:
            raise ValueError("Express costs in nonnegative whole units")
    if module(old) == "contract":
        prior = old["card"]["data"]
        if prior["resource"] != data["resource"] or int(data["spent"]) < int(prior["spent"]):
            raise ValueError("Keep the resource unit and carry forward cumulative spending")
        if prior["authority"] != "advice" and data["authority"] == "advice":
            raise ValueError("Keep the confirmed choice. Record proposed changes as a separate decision.")
        primary = data["primary"]
        changed_idea = (primary in old["depends"] and
                        read(primary, old["depends"][primary])["basis"] != linked(primary, {"idea"})["basis"])
        if changed_idea or any(data[f] != prior[f] for f in ("primary", "problem", "comparator", "criterion", "cap", "seen")):
            if prior["change"].strip() == data["change"].strip():
                raise ValueError("Record why the target, exposure or budget changed")


def bound_ideas(task, read):
    """Return references only. Even an exclusive reference can be a rival."""
    found, visited, stack = set(), set(), [task]
    while stack:
        node = stack.pop()
        key = (node["id"], node["rev"])
        if key in visited or not public_work(node):
            continue
        visited.add(key)
        if module(node) == "idea":
            found.add(node["id"])
        elif module(node) != "contract":
            stack.extend(read(parent, rev) for parent, rev in node["depends"].items())
    return found


def validate_targets(targets, read):
    """Pin the work's intended subjects without creating evidence dependencies."""
    if not isinstance(targets, dict) or not targets:
        raise ValueError("Specify targets by contract ID or omit targets")
    for key, binding in targets.items():
        if not isinstance(binding, dict) or binding.keys() != {"rev", "ideas"}:
            raise ValueError("Give each target a contract revision and ideas")
        rev, ideas = binding["rev"], binding["ideas"]
        if type(rev) is not int or rev < 1:
            raise ValueError("Specify a positive contract revision")
        contract = read(key, rev)
        if module(contract) != "contract":
            raise ValueError("Targets require a contract")
        candidates = {row["idea"] for row in contract["card"]["data"]["candidates"]}
        if (not isinstance(ideas, list) or not ideas
                or any(not isinstance(i, str) or i not in candidates for i in ideas)
                or len(ideas) != len(set(ideas))):
            raise ValueError("Choose distinct ideas from that contract revision")


def task_context(contract, read, review, active, bookmarks):
    """Compare only sourced targets with a live decision. Never choose a focus."""
    anchor = overview(contract, read)
    fields = active["focus_fields"] if active else {}
    candidates = {row["idea"] for row in contract["card"]["data"]["candidates"]}
    references = sorted(candidates.intersection(fields.get("idea_links", ())))

    def binding(focus):
        return focus.get("intent", {}).get("targets", {}).get(contract["id"])

    target = binding(fields)
    ideas = target["ideas"] if target else []
    if any(binding(p["focus_fields"]) != target for p in bookmarks):
        status = "review"
    elif not target:
        status = "unknown"
    elif (review or active["review"]
          or read(contract["id"], target["rev"])["basis"] != contract["basis"]):
        status = "review"
    elif anchor["authority"] == "advice":
        status = "advice"
    elif anchor["primary"] not in ideas:
        status = "other"
    else:
        status = "primary" if len(ideas) == 1 else "mixed"
    return dict(anchor, review=review, task_ideas=references, target_ideas=ideas,
                target_status=status, off_primary=status == "other")


def overview(note, read):
    data = note["card"]["data"]
    key = data["primary"]
    idea = read(key, note["depends"][key])["card"]["data"]
    left = int(data["cap"]) - int(data["spent"])
    cost = next(int(r["cost"]) for r in data["candidates"] if r["idea"] == key)
    return dict(id=note["id"], rev=note["rev"], state=note["state"], problem=data["problem"],
                primary=key, authority=data["authority"], prediction=idea["prediction"],
                criterion=data["criterion"], remaining=left, resource=data["resource"], fits=cost <= left)


def portfolio(note, read, check):
    if module(note) != "contract":
        raise ValueError("Use a contract ID")
    result = overview(note, read)
    data = note["card"]["data"]
    options = []
    for row in data["candidates"]:
        key = row["idea"]
        idea = read(key, note["depends"][key])
        options.append(dict(row, rev=idea["rev"], fits=int(row["cost"]) <= result["remaining"],
                            review=check(read(key)) if read(key)["basis"] == idea["basis"] else ["idea changed"],
                            proposal=idea["card"]["data"]))
    timeline = []
    for rev in range(1, note["rev"] + 1):
        past = read(note["id"], rev)
        if module(past) != "contract" or past["basis"] != rev:
            continue
        fields = past["card"]["data"]
        timeline.append(dict(overview(past, read), saved=past["saved"], seen=fields["seen"],
                             reason=fields["change"], comparator=fields["comparator"],
                             candidates=[r["idea"] for r in fields["candidates"]]))
    return dict(result, review=check(note), timeline=timeline, candidates=options, next_step=note["next_step"],
                seen=data["seen"], comparator=data["comparator"], change=data["change"],
                scope="按决策时的版本展示。预算为同一笔余额，每个选项单独估算。建议不改变任务或实际投入。")
