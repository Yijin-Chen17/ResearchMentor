"""Sourced research questions. Pointers locate material, never certify a claim."""
import criteria
from guidance import module, public_work


# Each pair names a concrete comparison and a tempting but insufficient substitute.
# These prompts are not saved intent, a scoring system or an experiment protocol.
CHECKS = {
    "replication": ("对回原主张、版本、划分、实现与环境，按随机性比较原结果和复跑产物。",
                    "只跑通程序或换数据集得到相近数值。"),
    "method": ("在同一输入、划分、计分和可比预算下核最强可比基线，归因到组件还需隔离该改动。",
               "两套系统同时改动多项设置后的总分差。"),
    "mechanism": ("找出两种解释预测不同的条件，核干预、过程观测和替代路径。",
                  "只有性能提升、相关性或一张可视化。"),
    "theory": ("核定义域、量词、实际使用的前提、逐步论证及边界反例。",
               "有限算例、未找到反例或只证了辅助引理。"),
    "benchmark": ("从要测的能力追到抽样、参考答案、实体隔离、计分和排名敏感性。",
                  "只在已有榜单上跑分或扩大题量。"),
    "resource": ("核来源与许可、纳入规则、覆盖、去重、质量复查和预期复用场景。",
                 "只有数据规模或一个下游模型的成绩。"),
    "empirical": ("核目标总体、实际抽样、观测单位与分母、测量一致性、选择偏差和不确定性。",
                  "以样本比例替代总体趋势、个体变化或因果效应。"),
    "causal": ("明确处理、对照、时序和目标效应，核识别假设、混杂、选择及可反驳的检验。",
               "仅有前后差异、显著相关或加入了控制变量。"),
    "interpretive": ("回到原文语境、材料选择与解释步骤，用反例和竞争解读核对概念是否稳定。",
                     "孤立引句、词频或分类器标签。"),
    "systematic": ("核问题与协议、检索覆盖、筛选去重、独立研究、偏倚和可合并条件。",
                   "几篇典型论文、命中数或按显著性投票。"),
}


def _text(value):
    return isinstance(value, str) and value.strip() not in {"", "?", "-"}


def _validate_materials(items, refs):
    if not isinstance(items, list) or not items:
        raise ValueError("List located materials or omit materials")
    usage = {"use", "use_at", "claim"}
    for item in items:
        if (not isinstance(item, dict) or item.keys() - {"origin", "at", "detail", "limit", "source"} - usage
                or item.get("origin") not in ("reported", "document", "observed", "inference", "pending")
                or not all(_text(item.get(k)) for k in ("at", "detail", "limit"))):
            raise ValueError("Give the material's origin, location, detail and limit")
        if "source" in item and (not _text(item["source"]) or item["source"] not in refs):
            raise ValueError("Use a source pinned to this inquiry")
        # A located use can be recorded without judging whether it is persuasive.
        if item.keys() & usage and (
                item["origin"] not in ("document", "observed") or "source" not in item
                or item.get("use") not in ("inspired_by", "tested_by", "uses")
                or not _text(item.get("use_at")) or not _text(item.get("claim"))):
            raise ValueError("Locate the claim and its use in a document or observation with a pinned source")


def validate(key, rows, read):
    if not isinstance(rows, dict) or not rows:
        raise ValueError("Name each inquiry or omit inquiries")
    structured = {"sources", "criteria", "materials"}
    allowed = {"question", "route", "role", "contribution", "boundary", "rival", "required"} | structured
    for name, row in rows.items():
        if (not _text(name) or name.strip() != name or not isinstance(row, dict)
                or row.keys() - allowed or not _text(row.get("question"))
                or any(not _text(row[k]) for k in row.keys() - structured)):
            raise ValueError("Use a named question and only sourced, nonempty inquiry fields")
        if "route" in row and row["route"] not in CHECKS:
            raise ValueError("Omit an unclear route or use one of " + ", ".join(CHECKS))
        if "role" in row and row["role"] not in ("primary", "supporting", "parallel"):
            raise ValueError("Use primary, supporting or parallel only when stated")
        if "criteria" in row:
            criteria.validate(key, row["criteria"], read)
        refs = row.get("sources", {})
        if "sources" in row and (not isinstance(refs, dict) or not refs):
            raise ValueError("Omit sources if no material has been located")
        if "materials" in row:
            _validate_materials(row["materials"], refs)
        for source, ref in refs.items():
            if (source == key or not isinstance(ref, dict) or ref.keys() != {"rev", "at"}
                    or type(ref["rev"]) is not int or not 0 < ref["rev"] < 2**63 or not _text(ref["at"])):
                raise ValueError("Locate a separate research record by ID, revision and position")
            if not public_work(read(source, ref["rev"])):
                raise ValueError("Private records cannot supply research material")


def _pointer(key, ref, read, check):
    original = read(key, ref["rev"])
    current = read(key)
    # Only inspect the current dependency chain when it still represents the
    # cited material. A progress edit alone need not reopen a question.
    if original["basis"] != current["basis"]:
        review = [f"{key}: v{original['rev']} -> v{current['rev']}"]
    else:
        review = check(current)
    return dict(ref, module=module(original), current_rev=current["rev"], review=review)


def inspect(note, intent, read, check):
    if note["kind"] != "task" or not public_work(note):
        raise ValueError("Use a research task ID")
    current = read(note["id"])
    review = check(current) if current["basis"] == note["basis"] else ["task_basis_changed"]
    context = {k: v for k, v in intent.items() if k != "inquiries"}
    if "lineage" in context:
        context["lineage"] = [dict(p) for p in context["lineage"]]
    changed_parents = []
    for parent in context.get("lineage", []):
        key = parent["id"]
        bound = read(key, parent["rev"])
        if bound["intent"]["origin"] == "material":
            # A file supplying an inherited scope can drift without a note edit.
            parent["review"] = _pointer(key, parent, read, check)["review"]
        if "review_rev" in parent or parent.get("review"):
            changed_parents.append(key)
    rows = {}
    for name, row in intent.get("inquiries", {}).items():
        sources = {key: _pointer(key, ref, read, check) for key, ref in row.get("sources", {}).items()}
        item = dict(stated={k: v for k, v in row.items() if k not in {"sources", "criteria", "materials"}},
                    sources=sources)
        if "materials" in row:
            item["materials"] = [
                dict(m, review=sources[m["source"]]["review"] if "source" in m else [])
                for m in row["materials"]]
        if "route" in row:
            required, insufficient = CHECKS[row["route"]]
            item["guidance"] = dict(check=required, insufficient=insufficient)
        recheck = review or changed_parents or any(s["review"] for s in sources.values())
        has_pointer = bool(sources) or any(m["origin"] in ("observed", "document")
                                           for m in row.get("materials", []))
        if "criteria" in row:
            def pointer(ref, at):
                return _pointer(ref["id"], dict(rev=ref["rev"], at=at), read, check)

            targets = criteria.inspect(row, note, read, pointer, recheck)
            item["criteria"] = targets
            for target in targets.values():
                has_pointer = has_pointer or any("ref" in r for r in target["records"])
                recheck = recheck or target["conflicts"] or any(r["review"] for r in target["records"])
        if recheck:
            item["material_state"] = "recheck"
        else:
            item["material_state"] = "inspect_originals" if has_pointer else "no_pointers"
        rows[name] = item
    return dict(id=note["id"], rev=note["rev"], current_rev=current["rev"], question=note["question"],
                review=review, changed_parents=changed_parents, context=context, inquiries=rows)
