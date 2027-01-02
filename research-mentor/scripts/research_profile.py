"""Project-local, evidence-backed participation guidance. No second grade store."""
from collections import defaultdict
from datetime import date, datetime, timezone
import json
import re
import time

FIELDS = {
    "facet": "本人承担的动作类型", "scope": "适用条件，保持为同一类判断",
    "case_kind": "材料实际检验了什么", "check_basis": "本人依据与可回查的核实结果",
    "mechanism": "旧方法失效的原因类别，仅限 adapt",
    "retest_of": "延后独立复验的原观察 ID@版本", "resolves": "本次复核解决的偏差 ID@版本",
}
CODES = {
    "facet": ("execute", "judge", "verify_ai"),
    "case_kind": ("explain", "routine", "change", "keep", "adapt"),
}
LABELS = {
    "execute": "本人实施", "judge": "本人科研判断", "verify_ai": "本人核验 AI",
    "explain": "解释依据", "routine": "常规操作", "change": "应换做法",
    "keep": "应保留原做法", "adapt": "修正失效方法并验证",
}
GOALS = ("delegate", "verify", "takeover", "decide")
REQUESTS = ("joint", "deliver", "hint_only", "try", "demo")
SCOPE = ("area", "topic", "facet", "scope")
PERSONAL_ACTIONS = {
    "execute": {"modify", "build", "diagnose", "recall"},
    "judge": {"define", "design", "explain", "diagnose"},
    "verify_ai": {"verify", "steer", "diagnose"},
}


def norm(text):
    return text.strip().casefold()


def identity(data):
    return tuple(norm(data.get(k, "")) for k in SCOPE)


def independent(data):
    return data["performance"] == "independent" and data.get("help_given") in ("unaided", "prior_attempt")


def validate(note, old, notes, read):
    """Keep optional structured observations separate from legacy teaching hints."""
    data = note["card"]["data"]
    previous = old.get("card", {}).get("data", {})
    if not FIELDS.keys() & data.keys():
        if "facet" in previous:
            raise ValueError("Correct or park this scoped observation instead of dropping its scope")
        return
    required = {*SCOPE, "material_key", "help_given", "case_kind", "check_basis"}
    if not required <= data.keys() or data["performance"] not in ("independent", "guided", "miss"):
        raise ValueError("Scoped observations need area, topic, facet, scope, material_key, "
                         "help_given, case_kind, check_basis and an actual attempt")
    if data["observed"].strip() in ("?", "-") or data["help_given"] == "unknown":
        raise ValueError("Uncertain attribution belongs in an ordinary observation")
    if (data["case_kind"] == "adapt") != ("mechanism" in data):
        raise ValueError("Only an adaptation needs a mechanism")
    if "facet" in previous and (identity(data) != identity(previous)
                                or norm(data["material_key"]) != norm(previous["material_key"])):
        raise ValueError("Keep the original decision and scope, or park a misattributed record")
    if data == previous:
        return
    if previous and independent(data) and not independent(previous):
        if note["reason"].strip() in ("", "?", "-", old["reason"].strip()):
            raise ValueError("Document the corrected attribution, or use a genuinely new attempt")
    for other_note in notes():
        if other_note["id"] == old.get("id") or other_note.get("card", {}).get("type") != "learning":
            continue
        peer = other_note["card"]["data"]
        if (identity(data) == identity(peer)
                and norm(data["material_key"]) == norm(peer["material_key"])):
            raise ValueError("Update the existing observation for this decision instead of counting it twice")
    for field in ("retest_of", "resolves"):
        if field not in data:
            continue
        key, _, revision = data[field].rpartition("@")
        if not key or not revision.isascii() or not revision.isdigit() or not 0 < int(revision) < 2**63:
            raise ValueError("Use ID@revision for a previous scoped observation")
        source = read(key, None)
        other = source.get("card", {}).get("data", {})
        if (not independent(data) or source["state"] != "open" or str(source["rev"]) != revision
                or source.get("card", {}).get("type") != "learning" or identity(other) != identity(data)
                or norm(data["material_key"]) == norm(other["material_key"])):
            raise ValueError("Use a new independent decision in the same scope with a current source")
        if field == "resolves":
            if other["performance"] != "miss" or data["case_kind"] != other["case_kind"]:
                raise ValueError("Recheck the same kind of difficulty on new evidence")
            if data.get("mechanism") != other.get("mechanism"):
                raise ValueError("Recheck the actual failure mechanism")
        elif not independent(other) or data["case_kind"] != other["case_kind"]:
            raise ValueError("A retest must independently revisit the same kind of decision")
        original = read(key, 1)
        if old:
            first = read(old["id"], 1)
            if first["saved"] < original["saved"]:
                raise ValueError("A correction cannot move an earlier attempt forward in time")
        if field == "retest_of":
            later = local_day(first["saved"]) if old else date.today()
            if later <= local_day(original["saved"]):
                raise ValueError("A delayed retest requires a later local day")


def local_day(timestamp):
    return datetime.fromisoformat(timestamp).replace(tzinfo=timezone.utc).astimezone().date()


def first_observations(db):
    return {k: (row, local_day(t)) for k, row, t in db.execute(
        "SELECT id,rowid,saved FROM notes WHERE rev=1")}


def assess(items, created, today):
    # All active, checked decisions, in first-observed order. Edits never refresh the clock.
    facts = {}
    errors = set()
    invalid_links = []
    independent_cases = defaultdict(list)
    repeat = []
    successes = []
    for note in items:
        data = note["card"]["data"]
        ref = f"{note['id']}@{note['rev']}"
        stamp = created[note["id"]][1]
        case = data["case_kind"]
        facts[ref] = (stamp, data)
        if data["performance"] == "miss":
            errors.add(ref)
            continue
        if not independent(data):
            # Seeing a complete solution alone does not demonstrate understanding.
            if case == "explain":
                successes.append((ref, 1))
            elif data["help_given"] in ("prompted", "worked_step"):
                successes.append((ref, 2))
            continue
        successes.append((ref, 1 if case == "explain" else 2))
        independent_cases[case].append(ref)
        if "resolves" in data:
            if data["resolves"] in errors:
                errors.remove(data["resolves"])
            else:
                invalid_links.append(ref)
        if "retest_of" in data:
            source = data["retest_of"]
            if source in facts and facts[source][0] < stamp:
                repeat.append((ref, source))
            else:
                invalid_links.append(ref)

    # The most recent retest must follow both distinct decisions, not merely its anchor.
    def latest_test(group):
        return max((facts[r][0] for r, _ in repeat if facts[r][1]["case_kind"] in group), default=None)

    contrast_day = latest_test(("keep", "change"))
    adapt_day = latest_test(("adapt",))
    contrast = contrast_day and all(any(facts[r][0] < contrast_day for r in independent_cases[kind])
                                    for kind in ("keep", "change"))
    mechanisms = {norm(facts[r][1]["mechanism"]) for r in independent_cases["adapt"]
                  if adapt_day and facts[r][0] < adapt_day}
    adaptation = len(mechanisms) >= 2
    missing = []
    for kind in ("change", "keep"):
        if not independent_cases[kind]:
            missing.append(kind)
    if not contrast:
        missing.append("delayed_contrast")
    if len({norm(facts[r][1]["mechanism"]) for r in independent_cases["adapt"]}) < 2:
        missing.append("different_mechanisms")
    if not adaptation:
        missing.append("delayed_adaptation")

    # These are review candidates, not validated credentials. Show single successes separately.
    level = None
    for n in (1, 2):
        if len({facts[ref][0] for ref, value in successes if value >= n}) >= 2:
            level = f"L{n}"
    if contrast:
        level = "L4" if adaptation else "L3"
    last = max((stamp for stamp, _ in facts.values()), default=None)
    verified = adapt_day if level == "L4" else contrast_day if level == "L3" else last
    review = sorted(errors)
    stale = bool(verified and (today - verified).days >= 90)
    latest = items[-1]["card"]["data"] if items else {}
    return dict(candidate=level if not review and not stale else None, supported=level,
                status=("recheck" if review else "historical" if stale else "candidate" if level
                        else "observed" if facts else "unknown"),
                last_day=last.isoformat() if last else None,
                verified_day=verified.isoformat() if verified else None,
                recent=latest.get("performance"), last_case=latest.get("case_kind"),
                observations=list(facts), independent=dict(independent_cases), unresolved=review,
                delayed=[r for r, _ in repeat], invalid_links=invalid_links, missing=missing)


def profiles(graph, created, filters):
    groups = defaultdict(list)
    excluded = []
    match = {k: norm(v) for k, v in filters.items() if v is not None}
    if any(not value for value in match.values()):
        raise ValueError("Specify a non-empty profile filter")
    for note in graph.notes.values():
        card = note.get("card", {})
        if card.get("type") != "learning" or note["state"] != "open":
            continue
        data = card["data"]
        if "facet" not in data or any(norm(data[k]) != v for k, v in match.items()):
            continue
        if graph.check(note):
            excluded.append(note["id"])
            continue
        groups[identity(data)].append(note)
    results = []
    for notes in groups.values():
        notes.sort(key=lambda n: created[n["id"]][0])
        latest = notes[-1]["card"]["data"]
        results.append({**{k: latest[k] for k in SCOPE},
                        **assess(notes, created, date.today())})
    return results, excluded


def _summary(filters, row):
    # A deliberate live handoff. Do not include root, IDs, free-form observations or grades.
    if not all(re.fullmatch(r"[\w-]{1,64}", value) for value in filters.values()):
        raise ValueError("Use only shareable, short, generic labels for a live handoff")
    cue = "unknown"
    if (row and row["candidate"] in ("L3", "L4") and not row["invalid_links"]
            and row["recent"] == "independent"):
        cue = "familiar"
    return dict(format="research-guidance-1", issued=int(time.time()), match=filters, cue=cue)


def _personal(payload, expected):
    # PersonalMentor progress aggregates 'actions' across contexts. Only goal is scoped.
    skill, context, action = expected
    goal = payload.get("goal")
    revision = payload.get("revision")
    if (not isinstance(goal, dict) or type(revision) is not int or revision < 1
            or payload.get("skill") != skill or goal.get("context") != context
            or goal.get("required") != [action] or goal.get("target", False) is not None
            or goal.get("covered") is not True or goal.get("pending") != []
            or goal.get("recheck") != {}):
        return None
    ids = goal["evidence"][action]
    entry = payload["actions"][action]
    if (not isinstance(ids, list) or not ids or not all(isinstance(i, str) and i for i in ids)
            or not isinstance(entry["independent"], list)
            or not set(ids) <= set(entry["independent"]) or entry["recheck"] != []
            or entry["retention"] not in ("untested", "verified")):
        return None
    return "familiar"


def _background(stream, filters, expected):
    # No lookup of a global directory. Discard the input even on malformed/oversized messages.
    try:
        raw = stream.read(65537)
        if len(raw) > 65536:
            return None
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            return None
        if expected:
            if expected[2] not in PERSONAL_ACTIONS[filters["facet"]]:
                return None
            return _personal(payload, expected)
        if (payload.get("format") == "research-guidance-1" and payload.get("match") == filters
                and type(payload.get("issued")) is int and 0 <= time.time()-payload["issued"] <= 60
                and payload.get("cue") == "familiar"):
            return "familiar"
    except (KeyError, ValueError, RecursionError, TypeError, OSError):
        pass
    return None


def participation(goal, request):
    """Only the current request can reserve work or ask for a demonstration."""
    if request != "joint":
        return {"deliver": "deliver", "hint_only": "hint_only", "try": "reserve", "demo": "demonstrate"}[request]
    return {"delegate": "deliver", "verify": "verify_result",
            "takeover": "trace_operation", "decide": "recommend"}[goal]


def explanation_detail(row, *, changed=False, cue=None):
    """Adjust the explanation accompanying the work, never the work itself."""
    if changed or row.get("status") in ("recheck", "historical") or row.get("invalid_links"):
        return "recheck_step"
    if row.get("recent") == "guided":
        return "focus_gap"
    if (row.get("candidate") in ("L3", "L4") or (cue and not row)
            or (row.get("recent") == "independent" and row.get("last_case") != "explain")):
        return "brief_check"
    return "key_step"


def query(graph, created, args, stream):
    filters = {name: getattr(args, name) for name in SCOPE}
    if args.goal or args.summary or args.shared or args.personal or args.changed or args.request:
        if not all(filters.values()):
            raise ValueError("Select one topic, --area, --scope and --facet for participation or sharing")
        if args.summary and (args.goal or args.changed or args.request):
            raise ValueError("Request the summary separately")
        if not args.summary and not args.goal:
            raise ValueError("Specify the goal for this step")
    enabled = graph is not None
    rows, excluded = profiles(graph, created, filters) if enabled else ([], [])
    row = rows[0] if rows else {}
    if args.summary:
        if not enabled:
            raise ValueError("Learning is off")
        return _summary(filters, row)
    result = dict(learning="on" if enabled else "off", profiles=rows, excluded=excluded)
    if args.goal:
        cue = None
        if args.personal or args.shared:
            if (enabled and not row and not excluded and not args.changed and args.goal != "delegate"
                    and args.request in (None, "joint") and not stream.isatty()):
                cue = _background(stream, filters, args.personal)
            result["background"] = cue or "unused"
        request = args.request or "joint"
        result["participation"] = participation(args.goal, request)
        if request == "joint" and args.goal != "delegate":
            result["detail"] = explanation_detail(row, changed=args.changed, cue=cue)
    return result
