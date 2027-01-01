"""Read-only hints for an explicitly scoped project handoff. Never parse files here."""
from collections import Counter
from pathlib import Path
import stat
from workspace_paths import is_junction, project_relative

# File types and infer_role adapted from PaperSpine material_inventory.py (MIT).
# See THIRD_PARTY_NOTICES.md. A match is a lead, not evidence of a file's use.
TYPES = {
    "image": {".png", ".jpg", ".jpeg", ".svg", ".webp", ".tif", ".tiff"},
    "pdf": {".pdf"},
    "word_text": {".docx", ".doc", ".txt", ".md", ".rtf"},
    "latex": {".tex", ".bib", ".bst", ".cls", ".sty"},
    "data": {".csv", ".tsv", ".xlsx", ".xls", ".json", ".jsonl", ".parquet"},
    "code": {".py", ".r", ".m", ".ipynb", ".sh", ".ps1", ".jl"},
    "config": {".ini", ".toml", ".yaml", ".yml", ".cfg"},
    "log": {".log", ".out"},
}
ROLES = (
    ("draft", ("draft", "manuscript", "paper", "initial", "稿", "论文")),
    ("result", ("result", "figure", "table", "experiment", "metric", "plot", "结果", "图", "表")),
    ("research", ("survey", "literature", "reference", "review", "background", "文献", "综述")),
    ("method", ("method", "protocol", "setting", "setup", "pipeline", "workflow", "方案", "方法")),
    ("requirement", ("rubric", "guideline", "requirement", "rules", "template", "要求", "模板")),
    ("config", ("config", "param", "配置", "参数")),
    ("log", ("log", "export", "日志", "导出")),
    ("data", ("dataset", "raw", "seed", "数据")),
)
SKIP = {"agents.md", "agents.override.md", "node_modules", "__pycache__", "venv", "cache",
        "private", "personal", "id_rsa", "id_ed25519", "私人", "隐私"}
PAGE_SIZE = 60


def infer_role(path):
    for part in reversed(path.parts):
        for role, tokens in ROLES:
            if any(token in part.casefold() for token in tokens):
                return role
    return "material"


def _inspect(path):
    name = path.name.casefold()
    if (name.startswith(".") or name in SKIP or path.suffix.lower() in {".key", ".pem", ".p12", ".env"}
            or any(token in name for token in ("password", "credential", "secret", "密钥", "密码"))):
        return "excluded", None
    info = path.lstat()
    if is_junction(info):
        return "link_or_special", None
    if stat.S_ISDIR(info.st_mode):
        for marker in (".git", ".research-mentor"):
            try:
                (path / marker).lstat()
            except FileNotFoundError:
                continue
            return "nested_project", None
        return "directory", info
    if stat.S_ISREG(info.st_mode):
        return "file", info
    return "link_or_special", None


def inventory(root, paths, offset):
    """Page a stable traversal, skipping blocked ancestors even for explicit files."""
    scopes = set()
    for value in paths:
        rel = Path(value)
        if not value.strip() or not project_relative(rel) or ".." in rel.parts:
            raise ValueError("Use a project-relative file or directory without '..'")
        scopes.add(rel)
    skipped = Counter()

    def walk(rel):
        try:
            kind, info = _inspect(root / rel) if rel.parts else ("directory", None)
            if kind == "directory":
                for child in sorted((root / rel).iterdir()):
                    yield from walk(rel / child.name)
            elif kind == "file":
                ext = rel.suffix.lower()
                file_type = next((k for k, exts in TYPES.items() if ext in exts), "other")
                yield dict(path=rel.as_posix(), file_type=file_type, role_hint=infer_role(rel),
                           size_bytes=info.st_size, mtime_ns=info.st_mtime_ns)
            else:
                skipped[kind] += 1
        except OSError:
            skipped["unavailable"] += 1

    def scoped(rel):
        try:
            for parent in reversed(rel.parents):
                if not parent.parts:
                    continue
                kind, _ = _inspect(root / parent)
                if kind != "directory":
                    skipped["unavailable" if kind == "file" else kind] += 1
                    return
            yield from walk(rel)
        except OSError:
            skipped["unavailable"] += 1

    items = []
    roots = (rel for rel in sorted(scopes) if not scopes.intersection(rel.parents))
    for index, item in enumerate(item for rel in roots for item in scoped(rel)):
        if index < offset:
            continue
        if len(items) == PAGE_SIZE:
            return dict(items=items, next_offset=index, skipped=skipped)
        items.append(item)
    return dict(items=items, next_offset=None, skipped=skipped)
