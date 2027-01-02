"""Project-local coaching and planning policies, independent of conversation focus."""
from collections import Counter, defaultdict
from datetime import date, timedelta

import research_profile

PRACTICE = {"learning", "exercise"}
KINDS = {"learning": "evidence", "exercise": "evidence", "milestone": "decision", "reflection": "decision",
         "meeting": "evidence", "direction": "decision"}
TITLES = {"learning": "学习观察", "exercise": "待答练习", "milestone": "里程碑", "reflection": "阶段复盘",
          "meeting": "组会汇报", "direction": "方向评估"}
FIELDS = {
    "exercise": {"task": "关联任务 ID", "topic": "要练习的技能", "material": "材料及定位",
                 "criterion": "验收方法，避免提前揭晓答案"},
    "learning": {"topic": "具体技能或知识点", "material": "练习材料或情境", "performance": "证据类型",
                 "observed": "可观察行为或本人自述", "slip": "具体偏差，无则填 -", "practice": "下一次验证"},
    "milestone": {"deliverable": "可交付成果", "acceptance": "验收办法", "owner": "负责人或待定",
                  "due": "目标日 YYYY-MM-DD 或 -", "blocker": "阻碍与解除条件，无则填 -"},
    "reflection": {"period": "复盘范围", "cursor": "board 给出的 cursor，局部复盘填 -",
                   "previous": "上次约定与兑现情况", "changed": "证据改变了什么判断",
                   "attribution": "谁作了哪些决定", "lesson": "保留或改变的做法",
                   "commitment": "下次可检查的交付与验收办法"},
    "meeting": {"audience": "听众", "minutes": "汇报总分钟数（整数）", "headline": "本轮结论",
                "request": "希望讨论的决定", "follow_up": "会后行动与验收"},
    "direction": {"objective": "原问题及价值", "prior": "最近工作与剩余空间", "evidence": "支持与反证",
                  "resources": "剩余资源和机会成本", "choice": "建议及依据", "verdict_next": "建议动作",
                  "authority": "决定来源", "checkpoint": "复查日 YYYY-MM-DD 或 -",
                  "stop_rule": "停止或重启条件"},
}
CONTEXT = {"area": "研究方向", "material_key": "同一材料和判断机会的稳定标识"}
HINTS = ("no_hint", "pointer", "contrast", "scaffold")
OPTIONAL = {
    "exercise": {**CONTEXT, "answer_shown": "关键解法是否已展示", "hint_level": "本题已给的最强提示",
                 "participation": "当时的参与约定", "inquiry": "关联任务该版本的分问名",
                 "student_attempt": "学生已给的判断与依据，未作答时省略"},
    "learning": {**CONTEXT, "exercise_ref": "练习 ID@当时版本", "help_given": "实际帮助",
                 "implication": "下次可以少讲或仍要核对的内容及适用条件",
                 **research_profile.FIELDS},
}
TABLES = {
    "learning": {}, "exercise": {}, "milestone": {}, "reflection": {},
    "meeting": {"segments": {"seconds": "秒数", "message": "本页主张", "visual": "展示材料与定位",
                             "speech": "口头讲稿"},
                "questions": {"ask": "可能追问", "answer": "简答及边界"}},
    "direction": {"alternatives": {"route": "选项", "cost": "增量成本", "test": "区分性验证",
                                   "switch_if": "什么结果改变选择"}},
}
CODES = {"performance": ("independent", "guided", "miss", "self_report", "habit"),
         "answer_shown": ("shown", "unshown", "unknown"),
         "participation": ("joint", "hint_only"),
         "hint_level": (*HINTS, "unknown"),
         "help_given": ("unaided", "prompted", "worked_step", "solution", "prior_attempt", "unknown"),
         "verdict_next": ("continue", "pilot", "narrow", "pivot", "pause", "stop"),
         "authority": ("advice", "researcher", "delegated")}
LABELS = {"independent": "独立完成", "guided": "提示后完成", "miss": "本次偏差",
          "joint": "共同判断", "hint_only": "只给提示",
          "shown": "已展示关键解法", "unshown": "尚未展示关键解法", "unaided": "未给帮助",
          "prompted": "给过提示", "worked_step": "示范过关键步骤", "solution": "已给解法",
          "no_hint": "未给针对性提示", "pointer": "指明检查位置", "contrast": "给出区分性对照",
          "scaffold": "给出留空步骤或相邻示范", "prior_attempt": "有依据表明帮助前已作答",
          "self_report": "本人自述", "habit": "观察到的做法", "continue": "继续投入",
          "pilot": "限额验证", "narrow": "收缩问题", "pivot": "转向", "pause": "暂停",
          "stop": "停止", "advice": "导师建议", "researcher": "研究者决定", "delegated": "授权代选"}


def module(note):
    return note.get("card", {}).get("type")


def public_work(note):
    return note["kind"] != "profile" and module(note) not in PRACTICE | {"reflection", "meeting"}


def positive(s):
    if not s.isascii() or not s.isdigit() or int(s) < 1:
        raise ValueError("Use positive whole numbers for talk minutes and segment seconds")
    return int(s)


def _skill(data):
    return (data["topic"].strip().casefold(), data.get("area", "").strip().casefold())


def _material(data):
    if "material_key" in data:
        return ("key", data["material_key"].strip())
    return ("label", data["material"].strip().casefold())


def _allows_unaided(question):
    # Legacy cards have no hint field. They still require an explicit unaided report.
    return (question.get("answer_shown") == "unshown"
            and question.get("hint_level") in (None, "no_hint"))


def _check_other_exercises(data, notes, linked=None):
    for source in notes():
        if module(source) != "exercise" or source["id"] == linked:
            continue
        question = source["card"]["data"]
        if _skill(question) != _skill(data):
            continue
        keyed = "material_key" in data and "material_key" in question
        if keyed:
            if _material(question) != _material(data):
                continue
        elif question["material"].strip().casefold() != data["material"].strip().casefold():
            continue
        if keyed and not linked:
            raise ValueError("Check the matching exercise and supply exercise_ref ID@revision")
        if question.get("answer_shown") == "shown" or question.get("hint_level") not in (None, "no_hint"):
            raise ValueError("Check help already given on the same material before crediting independence")


def _validate_learning(note, previous, read, notes, review_exercise):
    data = note["card"]["data"]
    performance = data["performance"]
    if (performance == "miss") == (data["slip"].strip() == "-"):
        raise ValueError("Specify a slip only for miss. Otherwise use -")
    help_given = data.get("help_given")
    if performance == "independent" and help_given not in (None, "unaided", "prior_attempt"):
        raise ValueError("Hints, solutions and uncertain help cannot establish independence")
    if help_given == "prior_attempt" and (performance != "independent" or note["reason"].strip() in {"", "-", "?"}):
        raise ValueError("Document how the independent attempt predates hints and the solution in reason")
    if performance == "guided" and help_given == "unaided":
        raise ValueError("Record the assistance for a guided attempt")
    same_attempt = (previous and _material(previous) == _material(data)
                    and all(previous.get(k) == data.get(k) for k in
                            ("exercise_ref", "performance", "help_given", "observed", "area", "topic")))
    if "exercise_ref" not in data:
        if performance == "independent" and not same_attempt:
            _check_other_exercises(data, notes)
        return
    key, _, rev = data["exercise_ref"].rpartition("@")
    if not key or not rev.isascii() or not rev.isdigit() or not 0 < int(rev) < 2**63:
        raise ValueError("Use exercise_ref ID@revision")
    exercise = read(key, int(rev))
    if module(exercise) != "exercise" or key in note["depends"]:
        raise ValueError("Reference the exercise separately from scientific evidence")
    question = exercise["card"]["data"]
    if _skill(data) != _skill(question) or _material(data) != _material(question):
        raise ValueError("Match the exercise topic, area and material")
    if not same_attempt and "participation" in question and review_exercise(exercise):
        raise ValueError("Recheck the original question and materials before evaluating this attempt")
    if performance != "independent" or help_given == "prior_attempt":
        return
    if help_given != "unaided" or not _allows_unaided(question):
        raise ValueError("Check assistance and exposure before crediting an independent answer")
    # A later demonstration must not retroactively change an earlier attempt.
    if not same_attempt:
        if not _allows_unaided(read(key, None)["card"]["data"]):
            raise ValueError("Recheck hints and answer exposure in the other window before crediting this attempt")
        _check_other_exercises(data, notes, key)


def validate(note, read, old, notes, review_exercise):
    name = module(note)
    if name not in KINDS:
        return
    if note["kind"] != KINDS[name]:
        raise ValueError(f"Use kind={KINDS[name]} for {name}")
    data = note["card"]["data"]
    for key in ("due", "checkpoint"):
        if key in data and data[key] != "-" and date.fromisoformat(data[key]).isoformat() != data[key]:
            raise ValueError("Use YYYY-MM-DD or -")
    sources = [read(key, rev) for key, rev in note["depends"].items()]
    grounded = bool(note["files"] or any(public_work(n) for n in sources))
    previous = old.get("card", {}).get("data", {})
    if any(data[k].strip() in {"?", "-"} for k in OPTIONAL.get(name, {}) if k in data):
        raise ValueError("Omit unknown optional details or use a supported status")
    if name == "exercise":
        task = data["task"]
        if task not in note["depends"] or read(task, note["depends"][task])["kind"] != "task":
            raise ValueError("Bind the exercise to a task revision in depends")
        if {"participation", "inquiry", "student_attempt"} & data.keys() or "participation" in previous:
            if not {"participation", "answer_shown", "hint_level"} <= data.keys():
                raise ValueError("Record participation, exposure and hints for a joint decision")
            bound = read(task, note["depends"][task])
            if "inquiry" in data and data["inquiry"] not in bound.get("intent", {}).get("inquiries", {}):
                raise ValueError("Choose an inquiry on the bound task revision")
            if previous and (task != previous["task"] or
                             "inquiry" in previous and data.get("inquiry") != previous["inquiry"]):
                raise ValueError("Start a separate exercise for a different task or inquiry")
        old_hint, hint = previous.get("hint_level"), data.get("hint_level")
        reduced = old_hint in HINTS[1:] and (hint not in HINTS or HINTS.index(hint) < HINTS.index(old_hint))
        lost_unknown = old_hint == "unknown" and hint in (None, "no_hint")
        hidden = previous.get("answer_shown") == "shown" and data.get("answer_shown") != "shown"
        if reduced or lost_unknown or hidden:
            reason = note["reason"].strip()
            if reason in {"", "-", "?", old["reason"].strip()}:
                raise ValueError("Keep prior hints and exposure or document a correction in reason")
    if name == "learning":
        _validate_learning(note, previous, read, notes, review_exercise)
        research_profile.validate(note, old, notes, read)
    if name == "milestone" and note["state"] == "closed" and not grounded:
        raise ValueError("Bind the actual deliverable or evidence before closing. Use parked for a suspended goal.")
    if name == "reflection" and data["cursor"] != "-":
        key, _, rev = data["cursor"].rpartition("@")
        if not key or not rev.isdigit() or not public_work(read(key, int(rev))):
            raise ValueError("Use the cursor from board or - for a partial retrospective")
    if name == "meeting":
        if any(not public_work(n) for n in sources):
            raise ValueError("Bind project evidence, not private coaching or retrospective records")
        if sum(positive(s["seconds"]) for s in data["segments"]) > 60 * positive(data["minutes"]):
            raise ValueError("Talk exceeds its time budget")
    if name == "direction":
        if len({a["route"].strip().casefold() for a in data["alternatives"]}) < 2:
            raise ValueError("Compare at least two distinct options")
        if data["verdict_next"] in {"continue", "stop", "pivot"} and not grounded:
            raise ValueError("Bind evidence for this recommendation or propose a limited pilot/pause")


def brief(note):
    """Only explicitly written audience-facing fields belong in the talk."""
    if module(note) != "meeting" or note["review"]:
        raise ValueError("Use a meeting card with current evidence. Inspect report ID for review flags.")
    data = note["card"]["data"]
    lines = [f"# {data['headline']}", "", f"**希望讨论**　{data['request']}", ""]
    elapsed = 0
    for segment in data["segments"]:
        lines += [f"## {elapsed//60:02d}:{elapsed%60:02d}　{segment['message']}", "",
                  segment["visual"], "", segment["speech"], ""]
        elapsed += int(segment["seconds"])
    lines += ["## 讨论准备", ""]
    for q in data["questions"]:
        lines += [f"**{q['ask']}**", "", q["answer"], ""]
    lines += ["## 下一步", "", data["follow_up"]]
    return "\n".join(lines)


def coaching(graph, created, topic=None, area=None):
    """Use distinct practice contexts. Revisions and demonstrations are not new attempts."""
    groups = defaultdict(list)
    excluded = []
    for key, note in graph.notes.items():
        if module(note) != "learning" or note["state"] != "open":
            continue
        data = note["card"]["data"]
        key_topic, key_area = _skill(data)
        if topic and key_topic != topic.strip().casefold():
            continue
        if area is not None and key_area != area.strip().casefold():
            continue
        groups[research_profile.identity(data)].append(key)

    skills = []
    for keys in groups.values():
        keys.sort(key=lambda k: created[k][0], reverse=True)
        contexts, attempts, reports, habits = set(), [], [], []
        scoped = []
        for key in keys:
            note = graph.notes[key]
            data = note["card"]["data"]
            status = data["performance"]
            # A stale correction must not revive a superseded success or error.
            if status not in {"self_report", "habit"}:
                context = _material(data)
                if context in contexts:
                    continue
                contexts.add(context)
            if graph.check(note):
                excluded.append(key)
                continue
            if "facet" in data:
                scoped.append(note)
            entry = dict(id=key, rev=note["rev"], day=created[key][1].isoformat(), **data)
            if status == "self_report":
                reports.append(entry)
            elif status == "habit":
                habits.append(entry)
            elif len(attempts) < 5:
                attempts.append(entry)
        if not (attempts or reports or habits):
            continue
        recent = [a["performance"] for a in attempts]
        slips = Counter(a["slip"].strip() for a in attempts if a["performance"] == "miss")
        repeated = [s for s, count in slips.items() if count >= 2]
        if not recent:
            mode = "check"
        elif (date.today() - created[attempts[0]["id"]][1]).days >= 30:
            mode = "refresh"
        elif recent[:2] == ["independent", "independent"]:
            mode = "transfer"
        elif recent[0] == "miss":
            mode = "demonstrate" if attempts[0]["slip"].strip() in repeated else "correct"
        else:
            mode = "hint" if recent[0] == "guided" else "independent_try"
        # A corrected pattern remains useful history, without implying a current deficit.
        patterns = []
        for slip in repeated:
            last = next(i for i, a in enumerate(attempts) if a["slip"].strip() == slip)
            patterns.append(dict(slip=slip,
                                 examples=[a["id"] for a in attempts if a["slip"].strip() == slip],
                                 independent_since=[a["id"] for a in attempts[:last]
                                                    if a["performance"] == "independent"]))
        latest = max((items[0] for items in (attempts, reports, habits) if items),
                     key=lambda item: created[item["id"]][0])
        days = {a["day"] for a in attempts if a["performance"] == "independent"}
        scope = {k: latest[k] for k in ("facet", "scope") if k in latest}
        if scoped:
            view = research_profile.assess(scoped[::-1], created, date.today())
            scope["profile_status"] = "recheck" if view["invalid_links"] else view["status"]
            scope["detail"] = research_profile.explanation_detail(view)
        else:
            # Legacy observations have no scoped assessment. Keep practice modes in coach only.
            scope["detail"] = research_profile.explanation_detail(
                {"recent": recent[0] if recent else None},
                changed=mode in ("refresh", "correct", "demonstrate"))
        skills.append(dict(**scope, topic=latest["topic"].strip(), area=latest.get("area", "").strip() or None, latest=latest["id"],
                           mode=mode, independent_days=len(days), repeated=repeated, patterns=patterns,
                           attempts=attempts, self_reports=reports[:2], habits=habits[:3]))
    skills.sort(key=lambda s: created[s["latest"]][0], reverse=True)
    return dict(skills=skills, excluded=excluded)


def coaching_signals(skills, notes, task):
    """Rank relevant skills first. Never include answer text or observations in resume."""
    def related(skill):
        for entry in skill["attempts"] + skill["self_reports"] + skill["habits"]:
            if task in notes[entry["id"]].get("related", ()):
                return True
        return False

    if task:
        skills = sorted(skills, key=related, reverse=True)
    fields = ("topic", "area", "facet", "scope", "profile_status", "detail", "independent_days", "latest")
    return [{field: skill[field] for field in fields if field in skill} for skill in skills[:6]]


def settings(db):
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='guidance'").fetchone():
        row = db.execute("SELECT rev,learning,days FROM guidance WHERE singleton=1").fetchone()
        if row:
            return dict(rev=row[0], learning=row[1], review_days=row[2])
    return dict(rev=0, learning="on", review_days=7)


class Progress:
    """Project view at a single database snapshot. Calendar days use the machine time zone."""
    def __init__(self, db, graph):
        self.graph = graph
        self.prefs = settings(db)
        self.today = date.today()
        self.created = research_profile.first_observations(db)
        self.cutoff = 0
        self.previous = None
        self.targets = []
        self.directions = []
        for key, note in graph.notes.items():
            name = module(note)
            if name not in {"milestone", "reflection", "direction"} or note["state"] == "parked":
                continue
            data = note["card"]["data"]
            if name == "reflection":
                if data["cursor"] != "-":
                    # A slower window can finish an older snapshot after a newer review.
                    source, rev = data["cursor"].rsplit("@", 1)
                    boundary = db.execute("SELECT rowid FROM notes WHERE id=? AND rev=?",
                                          (source, int(rev))).fetchone()[0]
                    if (self.previous is None or boundary > self.cutoff or
                            (boundary == self.cutoff and self.created[key] > self.created[self.previous])):
                        self.cutoff, self.previous = boundary, key
                continue
            if note["state"] == "closed":
                continue
            stamp = data.get("due", data.get("checkpoint"))
            offset = None if stamp == "-" else (date.fromisoformat(stamp) - self.today).days
            item = dict(graph.item(key), date=stamp, days_left=offset, **data)
            (self.targets if name == "milestone" else self.directions).append(item)
        self.targets.sort(key=lambda r: (r["blocker"] == "-", r["date"] == "-", r["date"], r["id"]))
        self.directions.sort(key=lambda r: (r["date"] == "-", r["date"], r["id"]))

    def coach(self, topic=None, area=None):
        if self.prefs["learning"] == "off":
            return dict(skills=[], excluded=[])
        return coaching(self.graph, self.created, topic, area)

    def overview(self):
        interval = self.prefs["review_days"]
        start = (self.created[self.previous][1] if self.previous else
                 min((self.created[k][1] for k, v in self.graph.notes.items() if public_work(v)), default=None))
        due = start + timedelta(days=interval) if interval and start else None
        alerts = []
        for item in self.targets + self.directions:
            left = item["days_left"]
            if (left is not None and left <= 3) or item.get("blocker", "-") != "-" or item["review"]:
                alerts.append({k: item[k] for k in ("id", "module", "date", "days_left", "review")})
        return dict(today=self.today.isoformat(), settings=self.prefs, previous=self.previous,
                    next_review=due.isoformat() if due else None, review_due=bool(due and due <= self.today),
                    alerts=alerts)

    def board(self, db, since):
        previous = self.graph.notes.get(self.previous)
        changes, cursor = [], "-"
        rows = db.execute("""SELECT id,rev,rowid,saved FROM notes ORDER BY rowid""")
        first_changed = {}
        for key, rev, row, saved in rows:
            note = self.graph.notes[key]
            if not public_work(note):
                continue
            if (research_profile.local_day(saved) >= since if since else row > self.cutoff):
                first_changed.setdefault(key, rev)
            if note["rev"] != rev:
                continue
            cursor = f"{key}@{rev}"
            if key not in first_changed:
                continue
            change = ("created" if first_changed[key] == 1 else
                      "substantive" if note["basis"] >= first_changed[key] else "progress")
            changes.append(dict(self.graph.item(key), saved=saved, basis=note["basis"], change=change,
                                finding=note["finding"] if not self.graph.check(note) else None))
        tasks = [self.graph.item(k) for k, v in self.graph.notes.items()
                 if v["kind"] == "task" and v["state"] in {"open", "waiting"}]
        recheck = [self.graph.item(k) for k, v in self.graph.notes.items()
                   if public_work(v) and self.graph.check(v)]
        return dict(**self.overview(), cursor=cursor if not since else "-", changes=changes, tasks=tasks,
                    milestones=self.targets, directions=self.directions, recheck=recheck,
                    previous_review=self.graph.check(previous) if previous else [],
                    last_commitment=previous["card"]["data"]["commitment"] if previous else None)
