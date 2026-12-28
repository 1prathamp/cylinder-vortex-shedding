"""Draws the vorticity at the end of four runs, saved as images/wake.png."""
import re
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt
import numpy as np

from compare import HERE, runs

SHOW = (26.8, 51.3, 202, 444)
INK, SOFT = "#15171f", "#555b6e"

plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": SOFT,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False,
})


def read_vectors(path):
    """The value in every cell from an OpenFOAM vector file."""
    block = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\d+\s*\((.*?)\n\)", path.read_text(), re.S)
    return np.array(re.sub(r"[()]", " ", block.group(1)).split(), dtype=float).reshape(-1, 3)


folders = {number: folder for number, mesh, folder in runs() if mesh == 1}
figure, rows = plt.subplots(len(SHOW), 1, figsize=(9, 9), sharex=True, layout="constrained")
for axes, number in zip(rows, SHOW):
    folder = folders[number]
    last = max((f for f in folder.iterdir() if f.name.isdigit() and f.name != "0"), key=lambda f: int(f.name))
    x, y, _ = read_vectors(last / "C").T
    spin = read_vectors(last / "vorticity")[:, 2]
    near = (x > -3) & (x < 21) & (abs(y) < 4)
    picture = axes.tripcolor(x[near], y[near], spin[near], cmap="RdBu_r", vmin=-2, vmax=2, shading="gouraud")
    axes.add_patch(plt.Circle((0, 0), 0.5, color=INK))
    axes.set(aspect="equal", xlim=(-2, 20), ylim=(-3, 3), ylabel="y / D", title=f"Reynolds number {number:g}")
rows[-1].set_xlabel("x / D")
figure.colorbar(picture, ax=rows, label="Vorticity × D / U (red turns anticlockwise)", shrink=0.5, extend="both")
(HERE / "images").mkdir(exist_ok=True)
figure.savefig(HERE / "images" / "wake.png", dpi=160)
