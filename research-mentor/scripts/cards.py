"""Structured study artifacts. Check provenance constraints, not scientific truth."""
from datetime import date
import re

import discovery
import guidance
import portfolio
import routes
import verification

TITLES = {"survey": "文献调研", "reading": "精读", "idea": "候选想法", "overlap": "贡献对照",
          "plan": "实验设计", "run": "实验实施", "analysis": "结果分析",
          "diagnosis": "失败诊断", "improvement": "改进决策",
          "claim": "贡献表述", "paper": "论文结构与段落", "figure": "科研图表",
          "review": "审稿意见", "revision": "返修与回复"}
# One field map drives validation, the input guide, and Markdown rendering.
FIELDS = {
    "survey": {"scope": "检索范围和筛选条件", "gaps": "漏查风险"},
    "reading": {"title": "篇名", "source": "来源", "version": "版本",
                "access": "阅读范围", "method": "方法重建或缺失信息"},
    "idea": {"origin": "观察及出处", "value": "能改变的判断", "hypothesis": "待检验假设",
             "rival": "竞争解释", "prediction": "可区分的预测", "test": "最小验证与对照",
             "falsifier": "推翻或收缩条件", "budget": "资源与停止条件"},
    "overlap": {"scope": "查新范围与日期", "position": "可辩护的表述"},
    "plan": {"hypothesis": "可检验主张", "rival": "替代解释", "unit": "分析单位与配对",
             "split": "数据与划分", "controls": "固定条件", "metric": "主指标、方向与单位",
             "uncertainty": "重复与不确定性", "criterion": "判读与停止条件", "budget": "预算上限"},
    "run": {"plan": "方案 ID", "arm": "组别", "execution": "执行状态", "command": "实际操作与工作目录",
            "environment": "代码与环境", "inputs": "输入、划分与随机性", "artifact": "原始产物或日志",
            "checks": "核验与偏差"},
    "analysis": {"metric": "指标与单位", "contrast": "比较与差值", "uncertainty": "变异来源与范围",
                 "quality": "可比性", "conclusion": "主张判断", "limit": "不能推出什么"},
    "diagnosis": {"symptom": "现象与首次偏离位置", "impact": "影响范围", "resolution": "定位结果与待验证项"},
    "improvement": {"bottleneck": "当前瓶颈", "choice": "本轮取舍及理由", "guardrail": "不能牺牲的指标",
                    "stop": "停止或回退条件"},
    "claim": {"statement": "主张原句", "prior": "已有工作和差异", "support": "主张层级",
              "basis": "直接证据及定位", "limit": "反例和边界", "rewrite": "建议用句"},
    "paper": {"reader": "目标读者与格式", "problem": "问题和缺口", "story": "论证主线",
              "boundary": "最强反例与适用范围"},
    "figure": {"purpose": "读者要回答的问题", "source": "数据与复现方法",
               "encoding": "图形、单位与不确定性", "artifact": "成图路径",
               "caption": "图注", "inspection": "渲染与数值核对"},
    "review": {"review_type": "意见来源", "scope": "稿件版本和已读范围", "summary": "核心贡献与强项"},
    "revision": {"review_id": "意见卡 ID", "round": "轮次和约束", "remaining": "未决问题与影响"},
}
TABLES = {
    "survey": {
        "queries": {"date": "日期", "source": "检索渠道", "query": "检索式", "outcome": "实际结果或阻碍"},
        "papers": {"title": "篇名", "source": "文献标识或原文", "decision": "筛选", "reason": "理由及相关性"},
    },
    "reading": {"evidence": {"at": "原文位置", "level": "来源层级", "claim": "作者主张",
                             "observation": "实际观察", "limit": "尚不支持的推断"}},
    "idea": {},
    "overlap": {"comparisons": {"claim": "我方具体贡献", "paper": "精读卡 ID", "at": "原文位置",
                                "shared": "共有内容", "delta": "差异或缺口", "verdict": "对照判断",
                                "action": "改写或验证"}},
    "plan": {"arms": {"arm": "组别", "change": "实际变化", "purpose": "所检验的问题"}},
    "run": {},
    "analysis": {"runs": {"run": "运行 ID", "role": "用途", "observed": "观察值及位置"}},
    "diagnosis": {"checks": {"cause": "可能原因", "prediction": "预期征象",
                             "probe": "最小检查", "result": "检查结果或待查"}},
    "improvement": {"options": {"change": "候选改动", "prediction": "可观察预测",
                               "test": "区分性验证", "cost": "增量成本"}},
    "claim": {},
    "paper": {"sections": {"at": "章节或段落", "question": "读者问题", "evidence": "依据和缺口",
                           "draft": "段落示范或中心句"}},
    "figure": {},
    "review": {"issues": {"issue": "编号", "severity": "优先级", "at": "定位", "concern": "具体疑问",
                          "impact": "影响", "criterion": "怎样算解决"}},
    "revision": {"responses": {"issue": "编号", "response_state": "处理进度", "evidence": "依据",
                               "target": "改稿文件", "at": "定位", "excerpt": "修订原句", "reply": "回复"}},
}
CODES = {
    "access": ("metadata", "abstract", "excerpt", "full"),
    "level": ("metadata", "abstract", "body"),
    "decision": ("keep", "exclude", "pending"),
    "verdict": ("same", "partial", "different", "unknown"),
    "execution": ("queued", "running", "completed", "failed", "interrupted", "finished_unverified"),
    "quality": ("comparable", "confounded", "incomplete"),
    "conclusion": ("supports", "mixed", "against", "undetermined"),
    "support": ("effect", "observation", "pending"),
    "review_type": ("simulated", "received"),
    "severity": ("blocking", "major", "minor"),
    "response_state": ("open", "in_progress", "verified", "defended"),
}
LABELS = {
    "metadata": "题录", "abstract": "摘要", "excerpt": "节选", "full": "全文", "body": "正文",
    "keep": "纳入", "exclude": "排除", "pending": "待核",
    "same": "已覆盖", "partial": "部分重合", "different": "存在差异", "unknown": "证据不足",
    "queued": "已排队", "running": "运行中", "completed": "已完成", "failed": "失败", "interrupted": "中断",
    "finished_unverified": "报告结束但未核到结果",
    "comparable": "条件可比", "confounded": "存在混杂", "incomplete": "证据不全",
    "supports": "范围内支持", "mixed": "结果不一致", "against": "与预测相反", "undetermined": "暂不能判断",
    "effect": "范围内效应", "observation": "观察描述", "simulated": "模拟审稿", "received": "收到的意见",
    "blocking": "阻断主张", "major": "主要问题", "minor": "次要问题",
    "open": "待处理", "in_progress": "部分完成", "verified": "原句已核", "defended": "有据保留",
}


RESEARCH_TYPES = frozenset(TITLES)
DEFAULT_KINDS = {**guidance.KINDS, **discovery.KINDS, **portfolio.KINDS, **routes.KINDS}
for extension in (guidance, discovery, portfolio, verification):
    TITLES.update(extension.TITLES)
    FIELDS.update(extension.FIELDS)
    TABLES.update(extension.TABLES)
    CODES.update(extension.CODES)
    LABELS.update(extension.LABELS)

# Keep route-specific field meanings local. An enum added by one specialist
# must not restrict free text or change report labels in unrelated cards.
for extension in routes.EXTENSIONS:
    conflicts = TITLES.keys() & extension.TITLES.keys()
    if conflicts:
        raise ValueError(f"Duplicate card types: {sorted(conflicts)}")
    TITLES.update(extension.TITLES)
    FIELDS.update(extension.FIELDS)
    TABLES.update(extension.TABLES)


TABLES["survey"]["queries"]["search_state"] = "检索执行状态"
OPTIONAL_TABLES = {**verification.ROWS, "reading": {"methods": discovery.METHOD}}


def vocabulary(module):
    if module == "learning":
        import research_profile
        return {**CODES, **research_profile.CODES}, {**LABELS, **research_profile.LABELS}
    owner = routes.OWNERS.get(module)
    return (owner.CODES, owner.LABELS) if owner else (CODES, LABELS)


def template(module, extended=False):
    codes, _ = vocabulary(module)

    def example(fields):
        return {k: " | ".join(codes[k]) if k in codes else label for k, label in fields.items()}
    data = example(FIELDS[module])
    data.update({k: [example(v)] for k, v in TABLES[module].items()})
    if extended:
        data.update(example(guidance.OPTIONAL.get(module, {})))
        data.update(example(discovery.OPTIONAL.get(module, {})))
        if module == "survey":
            data["queries"][0].update(example(discovery.QUERY_FIELDS))
        data.update(example(verification.OPTIONAL.get(module, {})))
        data.update(example(verification.EXTRA.get(module, {})))
        data.update({k: [example(v)] for k, v in OPTIONAL_TABLES.get(module, {}).items()})
    return dict(question="要解决的问题", finding="当前判断及边界", next_step="下一步", data=data)


def _fields(obj, expected, codes):
    if not isinstance(obj, dict) or obj.keys() != expected.keys():
        raise ValueError("Expected fields: " + ", ".join(expected))
    for key, value in obj.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing text for {key}")
        if key in codes and value not in codes[key]:
            raise ValueError(f"{key}: choose one of {codes[key]}")


def source_identity(source, *, keep_version=False):
    """Flag duplicate identifiers without merging different versions automatically."""
    source = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", source.strip(), flags=re.I)
    if source.lower().startswith("10."):
        return source.casefold()
    arxiv = re.fullmatch(r"(?:https?://arxiv\.org/(?:abs|pdf)/|arxiv:\s*)"
                         r"(\d{4}\.\d{4,5})(v\d+)?(?:\.pdf)?", source, re.I)
    if not arxiv:
        return source
    suffix = (arxiv[2] or "").lower() if keep_version else ""
    return "arxiv:" + arxiv[1] + suffix


def revision_anchor(path, text, excerpt):
    """Conservative source hints only. Never infer that a reader can see a change."""
    lower = path.lower()
    if lower.endswith((".md", ".markdown", ".html", ".htm")):
        text = re.sub(r"<!--.*?(?:-->|\Z)|<del\b[^>]*>.*?</del\s*>", "\x00", text, flags=re.S | re.I)
    if lower.endswith((".md", ".markdown")):
        text = re.sub(r"~~[^\n]*?~~", "\x00", text)
    if lower.endswith(".tex"):
        text = re.sub(r"(?<!\\)%[^\n]*", "\x00", text)
    count = text.count(excerpt.strip())
    return "missing_or_hidden" if not count else "source_only" if count == 1 else "ambiguous"


def validate(card, depends, read, files, root):
    module, data = card["type"], card["data"]
    if not isinstance(data, dict):
        raise ValueError("data must be an object")
    fields, tables = layout(module, data)
    codes, _ = vocabulary(module)
    _fields({k: v for k, v in data.items() if k not in tables}, fields, codes)
    for table, fields in tables.items():
        rows = data.get(table)
        if not isinstance(rows, list) or (not rows and table not in {"papers", "issues", "assumptions", "entries"}):
            raise ValueError(f"Invalid or missing {table}")
        for row in rows:
            if module == "survey" and table == "queries" and isinstance(row, dict):
                row = dict({"search_state": "unknown"}, **row)
                if not row.keys() & discovery.QUERY_FIELDS.keys():
                    _fields(row, TABLES["survey"]["queries"], codes)
                    continue
                _fields(row, {**TABLES["survey"]["queries"], **discovery.QUERY_FIELDS}, codes)
                if discovery.normalize(row["search_domain"]) in {"", "?"}:
                    raise ValueError("Search routes need the actual search domain")
                continue
            _fields(row, fields, codes)
    verification.validate(module, data, depends, read, files, root)
    if module in {"plan", "run", "analysis", "diagnosis", "improvement"}:
        _validate_experiment(module, data, depends, read, files)
    if module in {"claim", "paper", "figure", "review", "revision"}:
        _validate_writing(module, data, depends, read, files, root)
    if module == "survey":
        for query in data["queries"]:
            date.fromisoformat(query["date"])
        seen = set()
        for paper in data["papers"]:
            canonical = source_identity(paper["source"])
            if canonical in seen:
                raise ValueError(f"Repeated source {canonical}. Reconcile versions in one entry.")
            seen.add(canonical)
    if module == "reading":
        allowed = {"metadata": {"metadata"}, "abstract": {"metadata", "abstract"}}
        for row in data["evidence"]:
            if row["level"] not in allowed.get(data["access"], CODES["level"]):
                raise ValueError("Evidence exceeds the recorded reading access")
        discovery.validate_methods(data)
    if module == "overlap":
        for row in data["comparisons"]:
            key = row["paper"]
            if key == "?" and row["verdict"] == "unknown":
                continue
            if key not in depends:
                raise ValueError(f"Bind a version of reading card {key} in depends")
            source = read(key, depends[key]).get("card", {})
            if source.get("type") != "reading":
                raise ValueError(f"{key} must be a reading card")
            matches = [e for e in source["data"]["evidence"] if e["at"] == row["at"]]
            if not matches:
                raise ValueError(f"Unrecorded evidence location in {key}: {row['at']}")
            if row["verdict"] != "unknown" and not any(e["level"] == "body" for e in matches):
                raise ValueError("Only unknown is allowed without located body evidence")


def _validate_experiment(module, data, depends, read, files):
    def linked(key, expected):
        if key not in depends:
            raise ValueError(f"Bind {expected} {key} in depends")
        record = read(key, depends[key])
        if record.get("card", {}).get("type") != expected:
            raise ValueError(f"{key} must be a {expected} card")
        return record

    if module == "plan":
        arms = [r["arm"].strip() for r in data["arms"]]
        if len(set(arms)) != len(arms):
            raise ValueError("Duplicate plan arm")
    if module == "run":
        if data["plan"] != "?":
            plan = linked(data["plan"], "plan")["card"]["data"]
            if data["arm"] not in {r["arm"] for r in plan["arms"]}:
                raise ValueError("Arm missing from bound plan")
        if data["execution"] == "completed" and data["artifact"] not in files:
            raise ValueError("Bind the completed run's result file in files")
    if module == "analysis":
        ids = [row["run"] for row in data["runs"]]
        if len(set(ids)) != len(ids):
            raise ValueError("Do not count the same run twice")
        runs = [linked(key, "run")["card"]["data"] for key in ids]
        if data["quality"] != "comparable" and data["conclusion"] != "undetermined":
            raise ValueError("A confounded or incomplete comparison must be undetermined")
        if data["quality"] == "comparable" and any(r["execution"] != "completed" for r in runs):
            raise ValueError("Only completed runs can support a comparable analysis")
    if module == "improvement":
        sources = {read(key, rev).get("card", {}).get("type") for key, rev in depends.items()}
        if not sources.intersection({"analysis", "diagnosis"}):
            raise ValueError("Bind the analysis or diagnosis motivating the change")


def _validate_writing(module, data, depends, read, files, root):
    def issue_ids(rows):
        ids = {r["issue"].strip() for r in rows}
        if len(ids) != len(rows) or any(r["issue"] != r["issue"].strip() for r in rows):
            raise ValueError("Use unique issue IDs without surrounding spaces")
        return ids

    if module == "claim":
        sources = [read(k, v).get("card", {}) for k, v in depends.items()]
        if data["support"] == "effect":
            analyses = [c["data"] for c in sources if c.get("type") == "analysis"]
            if not analyses or any(a["quality"] != "comparable" or a["conclusion"] != "supports"
                                   for a in analyses):
                raise ValueError("Effect needs supporting comparable analysis. Otherwise describe observations.")
        if data["support"] == "observation" and not (files or sources):
            raise ValueError("Bind a source for this observation or mark pending")
    if module == "figure":
        if data["artifact"] not in files:
            raise ValueError("Bind the rendered figure in files")
        if len(files) < 2 and not depends:
            raise ValueError("Also bind source materials for the figure")
    if module == "review":
        issue_ids(data["issues"])
    if module == "revision":
        key = data["review_id"]
        if key not in depends:
            raise ValueError("Bind the review in depends")
        review = read(key, depends[key]).get("card", {})
        if review.get("type") != "review":
            raise ValueError("Expected a review card")
        expected = issue_ids(review["data"]["issues"])
        actual = issue_ids(data["responses"])
        if expected != actual:
            raise ValueError(f"Check review coverage. Missing {sorted(expected-actual)}, "
                             f"unexpected {sorted(actual-expected)}")
        drafts = {}
        for row in data["responses"]:
            if row["response_state"] != "verified":
                continue
            path = row["target"]
            if path not in files:
                raise ValueError("Bind the revised text file for verified changes")
            if path not in drafts:
                drafts[path] = (root / path).read_text(encoding="utf-8")
            if revision_anchor(path, drafts[path], row["excerpt"]) == "missing_or_hidden":
                raise ValueError(f"Revised excerpt for {row['issue']} missing in {path}")


def layout(module, data):
    fields = verification.EXTRA.get(module, {})
    extra = fields if data.keys() & fields.keys() else {}
    optional = {k: v for ext in (guidance, verification, discovery)
                for k, v in ext.OPTIONAL.get(module, {}).items() if k in data}
    rows = {k: v for k, v in OPTIONAL_TABLES.get(module, {}).items() if k in data}
    return {**FIELDS[module], **extra, **optional}, {**TABLES[module], **rows}


def report(note, read_version):
    card = note.get("card")
    if not card:
        raise ValueError("This note is not a study card")
    module, data = card["type"], card["data"]
    lines = [f"# {TITLES[module]} · {note['id']} v{note['rev']}", ""]
    if note["review"]:
        lines += ["> **待复核，以下是先前判断。** " + "、".join(note["review"]), ""]
    lines += [f"**{note['question']}**", "", note["finding"], ""]
    fields, tables = layout(module, data)
    codes, labels = vocabulary(module)
    for field, label in fields.items():
        value = labels[data[field]] if field in codes else data[field]
        lines.append(f"- **{label}** {value}")
    for name, columns in tables.items():
        if module == "survey" and name == "queries" and any("search_route" in q for q in data[name]):
            columns = {**columns, **discovery.QUERY_FIELDS}
        if not data[name]:
            empty = {"papers": "本轮未登记候选文献。", "issues": "本轮未发现可定位问题。",
                     "assumptions": "没有单列假设，复查定义域与隐含条件。",
                     "entries": "登记范围内无可纳入研究，不能推断效应不存在。"}
            lines.extend(["", empty[name]])
            continue
        lines += ["", "| " + " | ".join(columns.values()) + " |", "|" + "---|" * len(columns)]
        for row in data[name]:
            if module == "survey" and name == "queries":
                row = {"search_state": "unknown", "search_route": "unknown", "search_domain": "未标注", **row}
            cells = [labels[row[k]] if k in codes else row[k].replace("|", r"\|").replace("\n", " ")
                     for k in columns]
            lines.append("| " + " | ".join(cells) + " |")
    if module == "overlap":
        sources = dict.fromkeys(row["paper"] for row in data["comparisons"] if row["paper"] != "?")
        if sources:
            lines += ["", "### 对照所用原文", ""]
        for key in sources:
            rev = note["depends"][key]
            paper = read_version(key, rev)["card"]["data"]
            lines.append(f"- {key} v{rev} · {paper['title']} · {paper['version']} · "
                         f"{LABELS[paper['access']]} · {paper['source']}")
    for label, field in (("判断依据", "reason"), ("返回位置", "location"), ("下一步", "next_step")):
        if note[field]:
            lines += ["", f"**{label}** {note[field]}"]
    if note["depends"]:
        lines += ["", "关联版本 " + "、".join(f"{k} v{v}" for k, v in note["depends"].items())]
    if note.get("related"):
        lines += ["", "相关记录（导航用） " + "、".join(note["related"])]
    return "\n".join(lines)
