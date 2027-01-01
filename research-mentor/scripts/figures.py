"""Export a descriptive paired-change figure and its underlying observations."""
import csv
import json
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory

from memory import Conflict, fingerprint
from workspace_paths import internal_path, project_relative


def _draw(folder, args, rows, mpl):
    from matplotlib import font_manager
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator

    # Keep Latin typography consistent while allowing local CJK label fallback.
    zh = args.lang == "zh"
    available = {f.name for f in font_manager.fontManager.ttflist}
    fonts = ["DejaVu Sans"]
    for name in ("Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei",
                 "PingFang SC", "Hiragino Sans GB", "Heiti SC", "SimHei"):
        if name in available and (zh or not "".join([*args.labels, args.measure]).isascii()):
            fonts.append(name)
            break
    mpl.rcParams["font.family"] = fonts
    n = len(rows)
    # Use row numbers to avoid publishing identifiers or overcrowding labels.
    small = n <= 20
    fig = Figure(figsize=(7.1, 1.9 + 0.29*n if small else 4.2), layout="constrained")
    ax = fig.subplots()
    fig.suptitle(f"{args.labels[1]} − {args.labels[0]}   (n = {n})", fontsize=12, weight="bold")
    unit = ("（百分点）" if zh else " (percentage points)") if args.scale == "fraction" else ""
    label = f"{args.measure}变化" if zh else f"Change in {args.measure}"
    ax.set_xlabel(label + unit, labelpad=7)
    ax.axvline(0, color="#566677", lw=1, zorder=1)
    ax.grid(axis="x", color="#e2e7ed", linewidth=0.65)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="both", length=0, pad=5)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 2.5, 5, 10]))
    if small:
        higher = args.direction == "higher"
        styles = [("改善" if zh else "Better", "#086999", ">" if higher else "<"),
                  ("退步" if zh else "Worse", "#ad4924", "<" if higher else ">"),
                  ("不变" if zh else "Tie", "#586576", "o")]
        for i, (_, _, _, delta) in enumerate(rows, start=1):
            improved = delta > 0 if args.direction == "higher" else delta < 0
            _, color, marker = styles[2 if delta == 0 else 0 if improved else 1]
            ax.hlines(i, 0, delta, color=color, lw=1.9)
            ax.plot(delta, i, marker, color=color, markersize=7 if delta else 5)
        ax.set_yticks(range(1, n+1))
        ax.set_ylim(n+0.6, 0.4)
        ax.set_ylabel("配对序号" if zh else "Pair index")
        ax.legend(handles=[Line2D([], [], ls="", marker=m, color=c, label=name)
                           for name, c, m in styles], loc="lower center",
                  bbox_to_anchor=(0.5, 1), frameon=False, ncol=3)
    else:
        deltas = sorted(r[-1] for r in rows)
        pad = (max(0, deltas[-1]) - min(0, deltas[0])) * 0.05 or 1
        ax.step([min(0, deltas[0])-pad, *deltas, max(0, deltas[-1])+pad],
                [i/n for i in range(n+1)] + [1],
                where="post", color="#086999", lw=1.8)
        ax.set_ylabel("累计配对比例" if zh else "Cumulative proportion of pairs")
        ax.set_ylim(-0.025, 1.025)
    ax.margins(x=0.09)
    for fmt in ("png", "svg", "pdf"):
        fig.savefig(folder / ("change." + fmt), dpi=240, bbox_inches="tight", pad_inches=0.12)
    return {"matplotlib": mpl.__version__, "fonts": fonts,
            "chart": "paired change" if small else "empirical CDF"}


def _weighting(folder, args, summary):
    """Two descriptive estimands on the same axis, never disclose group identifiers."""
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator

    zh = args.lang == "zh"
    n, g = summary["count"], summary["group_count"]
    counts = [row["count"] for row in summary["groups"]]
    sizes = ", ".join(str(c) for c in sorted(counts, reverse=True)) if g <= 8 else f"{min(counts)}–{max(counts)}"
    if g > 8:
        sizes = ("范围 " if zh else "range ") + sizes
    fig = Figure(figsize=(7.1, 2.55), layout="constrained")
    ax = fig.subplots()
    title = f"{args.labels[1]} − {args.labels[0]}   /   {args.measure}"
    ax.set_title(title, loc="left", weight="bold", fontsize=12, pad=13)
    ax.set_yticks([1, 0], [("逐行等权" if zh else "Equal per row") + f"  (n={n})",
                           ("逐组等权" if zh else "Equal per group") + f"  (n={g})"])
    unit = ("百分点" if zh else "percentage points") if args.scale == "fraction" else args.measure
    subtitle = ("每组行数" if zh else "Rows per group") + "  " + sizes
    ax.set_xlabel(unit + "    /    " + subtitle, labelpad=7)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6)
    ax.grid(axis="x", color="#dce4e9", linewidth=.7)
    ax.set_axisbelow(True)
    ax.axvline(0, color="#475665", lw=1.2)
    values = [summary["mean_change"], summary["equal_group_mean_change"]]
    limit = max(map(abs, values)) or 1
    ax.set_xlim(-1.65 * limit, 1.65 * limit)
    ax.set_ylim(-.53, 1.53)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
    for y, val, color, marker in zip((1, 0), values, ("#076b84", "#a34618"), ("o", "D")):
        ax.plot([0, val], [y, y], color=color, lw=2.2)
        ax.plot(val, y, color=color, marker=marker, ms=8)
        label = f"{val:+.2f}" if abs(val) >= .01 and abs(val) < 10000 else (f"{val:+.3g}" if val else "0")
        ax.annotate(label, (val, y), (10 if val >= 0 else -10, 0), textcoords="offset points",
                    ha="left" if val >= 0 else "right", va="center", color=color, weight="bold")
    for fmt in ("png", "svg", "pdf"):
        fig.savefig(folder / ("weighting." + fmt), dpi=180, bbox_inches="tight", pad_inches=.12)


def export(root, args, rows, result):
    dest = Path(args.out)
    if not project_relative(dest):
        raise ValueError("Use a new directory within the project")
    folder = (root / dest).resolve()
    if not folder.is_relative_to(root) or internal_path(folder.relative_to(root)):
        raise ValueError("Use a new directory within the project")
    if args.labels[0].strip() == args.labels[1].strip() or not all(
            v.strip() and v.isprintable() for v in [*args.labels, args.measure]):
        raise ValueError("Use distinct labels and printable text")
    if folder.exists():
        raise ValueError("Output directory already exists")
    inputs = result["files"]
    metadata = {k: v for k, v in result.items() if k not in {"root", "window_bound", "enabled", "entry"}}
    metadata.update(labels=args.labels, measure=args.measure, lang=args.lang)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        staging = Path(tmp)
        try:
            import matplotlib as mpl
        except ImportError as exc:
            raise ValueError("plot requires Matplotlib >= 3.6. compare works without it.") from exc
        if tuple(int(x) for x in mpl.__version__.split(".")[:2]) < (3, 6):
            raise ValueError("plot requires Matplotlib >= 3.6")
        with mpl.rc_context({"svg.fonttype": "none", "pdf.fonttype": 42, "text.usetex": False,
                             "text.parse_math": False, "font.size": 10}):
            with warnings.catch_warnings():
                warnings.filterwarnings("error", message="Glyph .* missing from .*font")
                try:
                    metadata.update(_draw(staging, args, rows, mpl))
                    if "groups" in result:
                        _weighting(staging, args, result)
                        metadata["weighting_chart"] = "equal rows vs equal groups, descriptive only"
                except UserWarning as exc:
                    raise ValueError(f"Check label fonts before export: {exc}") from exc
        with (staging / "pairs.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["index", "id", "baseline", "candidate", "change"])
            for i, row in enumerate(rows, 1):
                writer.writerow([i, *row])
        (staging / "summary.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2),
                                             encoding="utf-8")
        if any(fingerprint(root, p) != digest for p, digest in inputs.items()):
            raise Conflict("Inputs changed during rendering")
        folder.mkdir()
        for p in staging.iterdir():
            p.rename(folder / p.name)
    outputs = [p.relative_to(root).as_posix() for p in sorted(folder.iterdir())]
    return {"outputs": outputs, "chart": metadata["chart"],
            "files": {**inputs, **{p: fingerprint(root, p) for p in outputs}}}
