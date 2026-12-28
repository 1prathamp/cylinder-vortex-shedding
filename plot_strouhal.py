"""Plots Strouhal number against Reynolds number, saved as images/strouhal.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

from compare import RUNS, find_strouhal, published_strouhal, read_lab, read_lift

BLUE = "#2a55d6"
ORANGE = "#e0620d"
DARK = "#15171f"
GREY = "#555b6e"
LIGHT_GREY = "#dfe2ea"

# make the plot look a bit nicer
plt.rcParams.update({
    "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK, "axes.edgecolor": GREY,
    "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": LIGHT_GREY, "axes.axisbelow": True,
})

figure, axes = plt.subplots(figsize=(8, 4.8), layout="constrained")


# grey lines: the published formulas. Two pieces, because of the gap from 180 to 260
def draw_published(first_re, last_re, label):
    x = []
    y = []
    for re in range(first_re, last_re + 1):
        x.append(re)
        y.append(published_strouhal(re))
    axes.plot(x, y, color=GREY, linewidth=2, label=label)


draw_published(47, 179, "Published fit, Williamson and Brown (1998)")
draw_published(261, 500, None)

# blue dots: my simulations
x = []
y = []
for re, mesh in RUNS:
    if mesh != 1:  # the other meshes were only a check
        continue
    times, lifts = read_lift(re, mesh)
    strouhal, lift_size, spread = find_strouhal(times, lifts)
    if strouhal is not None:  # None means no vortices, so nothing to plot
        x.append(re)
        y.append(strouhal)
axes.plot(x, y, "o", color=BLUE, markersize=8, markeredgecolor="white", markeredgewidth=1.5,
          label="OpenFOAM, 2D", zorder=3)

# orange squares: our water tunnel
x = []
y = []
bars = []
for re, strouhal, one_vortex in read_lab():
    x.append(re)
    y.append(strouhal)
    bars.append(one_vortex)
axes.errorbar(x, y, bars, fmt="s", color=ORANGE, markersize=8, markeredgecolor="white",
              markeredgewidth=1.5, capsize=3, zorder=4,
              label="Water tunnel, bars show one vortex more or less")

axes.set_xlabel("Reynolds number")
axes.set_ylabel("Strouhal number")
axes.set_xlim(0, 500)
axes.set_ylim(0.1, 0.25)
axes.legend(frameon=False, loc="lower right")
figure.savefig("images/strouhal.png", dpi=160)
