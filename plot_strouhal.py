"""Draws Strouhal number against Reynolds number, saved as images/strouhal.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt
import numpy as np

from compare import HERE, published, read_lab, simulated

BLUE, ORANGE = "#2a55d6", "#e0620d"
INK, SOFT, RULE = "#15171f", "#555b6e", "#dfe2ea"

plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": SOFT,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": RULE, "axes.axisbelow": True,
})

figure, axes = plt.subplots(figsize=(8, 4.8), layout="constrained")
for low, high, label in ((47, 179, "Published fit, Williamson and Brown (1998)"), (261, 500, None)):
    re = np.linspace(low, high, 100)
    axes.plot(re, [published(r) for r in re], color=SOFT, lw=2, label=label)

runs = [run for run in simulated() if run["mesh"] == 1 and run["strouhal"]]
axes.plot([r["re"] for r in runs], [r["strouhal"] for r in runs], "o", color=BLUE, ms=8,
          mec="white", mew=1.5, label="OpenFOAM, 2D", zorder=3)

re, strouhal, one_vortex = read_lab().T
axes.errorbar(re, strouhal, one_vortex,
              fmt="s", color=ORANGE, ms=8, mec="white", mew=1.5, capsize=3, zorder=4,
              label="Water tunnel, bars show one vortex more or less")

axes.set(xlabel="Reynolds number", ylabel="Strouhal number", xlim=(0, 500), ylim=(0.1, 0.25))
axes.legend(frameon=False, loc="lower right")
(HERE / "images").mkdir(exist_ok=True)
figure.savefig(HERE / "images" / "strouhal.png", dpi=160)
