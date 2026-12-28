"""Gets the Strouhal number from each run and saves the comparison to results/comparison.csv."""
import math

# every run I did: (Reynolds number, mesh size). Mesh 1 is the normal one.
RUNS = [
    (26.8, 1),
    (51.3, 1),
    (100, 1),
    (202, 1),
    (309, 1),
    (402, 1),
    (444, 0.67),  # coarser mesh
    (444, 1),
    (444, 1.5),   # finer mesh
]


def published_strouhal(re):
    """The published formulas (Williamson and Brown, 1998). There isn't one for 180 to 260."""
    if re > 40 and re < 180:
        return 0.2665 - 1.018 / math.sqrt(re)
    if re > 260 and re < 1200:
        return 0.2234 - 0.3490 / math.sqrt(re)
    return None


def read_lift(re, mesh):
    """Reads the time and lift columns that OpenFOAM saved for one run."""
    times = []
    lifts = []
    with open(f"runs/re{re}-mesh{mesh}/postProcessing/forceCoeffs/0/forceCoeffs.dat") as file:
        for line in file:
            if line.startswith("#"):  # just a heading, skip it
                continue
            columns = line.split()
            times.append(float(columns[0]))
            lifts.append(float(columns[3]))
    return times, lifts


def find_strouhal(times, lifts):
    """Finds how often the lift goes up and down. Returns Strouhal number, lift size, period spread in %."""
    # the start of the run is messy, so only keep the last 40%
    start = 0.6 * times[-1]
    late_times = []
    late_lifts = []
    for i in range(len(times)):
        if times[i] > start:
            late_times.append(times[i])
            late_lifts.append(lifts[i])

    # how big is the wiggle?
    lift_size = (max(late_lifts) - min(late_lifts)) / 2
    if lift_size < 0.001:
        return None, lift_size, None  # basically flat, so no vortices

    # find every time the lift crosses its average on the way up
    average = sum(late_lifts) / len(late_lifts)
    crossings = []
    for i in range(len(late_lifts) - 1):
        before = late_lifts[i] - average
        after = late_lifts[i + 1] - average
        if before < 0 and after >= 0:
            # it crossed somewhere between these two points, so draw a straight line to find where
            fraction = -before / (after - before)
            step = late_times[i + 1] - late_times[i]
            crossings.append(late_times[i] + fraction * step)

    # the gap between two crossings is one full cycle
    periods = []
    for i in range(len(crossings) - 1):
        periods.append(crossings[i + 1] - crossings[i])
    average_period = sum(periods) / len(periods)
    spread = 100 * (max(periods) - min(periods)) / average_period

    # St = f * D / U, but D and U are both 1 here, so St is just the frequency
    strouhal = 1 / average_period
    return strouhal, lift_size, spread


def read_lab():
    """Reads our water tunnel numbers: Reynolds number, Strouhal number, effect of one vortex."""
    rows = []
    with open("reference/lab-measurements.csv") as file:
        next(file)  # skip the headings
        for line in file:
            re, strouhal, one_vortex = line.split(",")
            rows.append([float(re), float(strouhal), float(one_vortex)])
    return rows


def find_lab_strouhal(re):
    """Our lab value at this Reynolds number, or None if we didn't measure it."""
    for lab_re, lab_strouhal, one_vortex in read_lab():
        if round(lab_re) == re:
            return lab_strouhal
    return None


def percent_off(mine, other):
    """How far my number is from the other one, in %."""
    if mine is None or other is None:
        return None
    return 100 * (mine - other) / other


def to_text(number, decimals):
    """Rounds a number for the table. No number means an empty box."""
    if number is None:
        return ""
    return f"{number:.{decimals}f}"


def test_find_strouhal():
    """Tries find_strouhal on a made-up wave with a frequency of 0.2, so I know it works."""
    times = []
    wave = []
    for i in range(4000):
        time = i * 0.05
        times.append(time)
        wave.append(math.sin(2 * math.pi * 0.2 * time))
    strouhal, lift_size, spread = find_strouhal(times, wave)
    assert abs(strouhal - 0.2) < 0.0001


def main():
    test_find_strouhal()

    lines = ["reynolds,mesh,strouhal,lift_amplitude,period_spread_percent,"
             "published,vs_published_percent,lab,vs_lab_percent"]
    for re, mesh in RUNS:
        times, lifts = read_lift(re, mesh)
        strouhal, lift_size, spread = find_strouhal(times, lifts)
        published = published_strouhal(re)
        lab = find_lab_strouhal(re)

        row = [
            str(re),
            str(mesh),
            to_text(strouhal, 4),
            to_text(lift_size, 4),
            to_text(spread, 2),
            to_text(published, 4),
            to_text(percent_off(strouhal, published), 1),
            to_text(lab, 4),
            to_text(percent_off(strouhal, lab), 1),
        ]
        lines.append(",".join(row))

    with open("results/comparison.csv", "w") as file:
        for line in lines:
            print(line)
            file.write(line + "\n")


# only run main() when I run this file, not when the plot scripts borrow its functions
if __name__ == "__main__":
    main()
