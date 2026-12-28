"""Draws the spinning flow behind the cylinder for four runs, saved as images/wake.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

DARK = "#15171f"
GREY = "#555b6e"

# make the plot look a bit nicer
plt.rcParams.update({
    "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK, "axes.edgecolor": GREY,
    "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False, "axes.spines.right": False,
})

# the runs to draw: (Reynolds number, time the run ended)
WAKES = [(26.8, 200), (51.3, 600), (202, 200), (444, 200)]


def read_cells(path):
    """Reads an OpenFOAM file with one (x y z) line per cell."""
    cells = []
    reading = False
    with open(path) as file:
        for line in file:
            line = line.strip()
            if line == "(":    # the list starts here
                reading = True
            elif line == ")":  # and ends here, the rest is walls and edges
                break
            elif reading:
                x, y, z = line.strip("()").split()
                cells.append([float(x), float(y), float(z)])
    return cells


figure, rows = plt.subplots(4, 1, figsize=(9, 9), sharex=True, layout="constrained")
for i in range(4):
    re, end_time = WAKES[i]
    axes = rows[i]
    folder = f"runs/re{re}-mesh1/{end_time}"
    centres = read_cells(folder + "/C")            # where each cell is
    vorticity = read_cells(folder + "/vorticity")  # how fast the flow spins there

    # only keep the cells near the cylinder and its wake
    x = []
    y = []
    spin = []
    for cell in range(len(centres)):
        cell_x = centres[cell][0]
        cell_y = centres[cell][1]
        if cell_x > -3 and cell_x < 21 and cell_y > -4 and cell_y < 4:
            x.append(cell_x)
            y.append(cell_y)
            spin.append(vorticity[cell][2])  # 2D flow only spins about z

    # colour = spin. Red is anticlockwise, blue is clockwise
    picture = axes.tripcolor(x, y, spin, cmap="RdBu_r", vmin=-2, vmax=2, shading="gouraud")
    axes.add_patch(plt.Circle((0, 0), 0.5, color=DARK))  # the cylinder
    axes.set_aspect("equal")
    axes.set_xlim(-2, 20)
    axes.set_ylim(-3, 3)
    axes.set_ylabel("y / D")
    axes.set_title(f"Reynolds number {re}")

rows[3].set_xlabel("x / D")
figure.colorbar(picture, ax=rows, label="Vorticity × D / U (red turns anticlockwise)", shrink=0.5, extend="both")
figure.savefig("images/wake.png", dpi=160)
