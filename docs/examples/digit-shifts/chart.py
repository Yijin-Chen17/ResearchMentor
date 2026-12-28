"""Build the research note's figure from both runs, including the post-review arm."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

base, extra, output = map(Path, sys.argv[1:])
main = json.loads(base.read_text())
post = json.loads(extra.read_text())
assert main["diagonal"] == post["diagonal"]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 3.45), layout="constrained", width_ratios=(1.35, 1))
navy, blue, red = "#223953", "#00786b", "#ab422c"
plt.rcParams.update({"text.color": navy, "axes.labelcolor": navy})
for axis in (ax, bx):
    axis.spines[:].set_visible(False)
    axis.tick_params(length=0, colors=navy)
    axis.set_axisbelow(True)
    axis.grid(axis="x", color="#e4e8ec")
rows = [main[k] for k in ("original", "axis", "diagonal")]
for i, (k, title, color) in enumerate([("base_hits", "Original library", navy), ("aug_hits", "Axial library", blue)]):
    vals = [100*d[k]/d["total"] for d in rows]
    heights = np.arange(3) + .14*(2*i-1)
    ax.barh(heights, vals, height=.23, color=color, label=title)
    for y, v in zip(heights, vals):
        ax.text(v+1.5, y, f"{v:.1f}", va="center", fontsize=9)
d = post["diaglib_minus_aug"]
v = 100*d["aug_hits"]/d["total"]
ax.barh(2.42, v, height=.23, color="#8a5a12", label="Diagonal*")
ax.text(v+1.5, 2.42, f"{v:.1f}", va="center", fontsize=9)
ax.set(yticks=[0,1,2.14], yticklabels=["Original","Axial shift","Diagonal shift"], xlim=(0,112),
       xlabel="Accuracy (%)")
ax.invert_yaxis()
ax.legend(fontsize=8, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.48,-.22))
row = rows[2]
for i, (k,c) in enumerate([("improved",blue),("tied","#8393a6"),("worse",red)]):
    bx.barh(i, row[k], color=c, height=.45)
    bx.text(row[k]+6, i, str(row[k]), va="center")
bx.set(yticks=range(3), yticklabels=["Improved","Tied","Worse"], xlabel="Source images (n = 450)", xlim=(0,405))
bx.invert_yaxis()
ax.set_title("A    Accuracy by input condition", loc="left", fontweight="bold", pad=12)
bx.set_title("B    Diagonal shifts, axial vs original", loc="left", fontweight="bold", pad=12)
fig.savefig(output, dpi=130)
