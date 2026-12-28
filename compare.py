"""Works out the Strouhal number of every run, compares it and saves results/comparison.csv."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LAST = 0.4  # use the last 40% of each run, after the shedding has settled


def published(re):
    """Strouhal number from the Williamson and Brown (1998) fits. They leave a gap at 180 to 260."""
    if 40 < re < 180:
        return 0.2665 - 1.018 / np.sqrt(re)
    if 260 < re < 1200:
        return 0.2234 - 0.3490 / np.sqrt(re)
    return None


def shedding(time, lift):
    """Strouhal number, lift amplitude and how much the shedding period varies (%)."""
    keep = time > time[-1] * (1 - LAST)
    time, lift = time[keep], lift[keep] - lift[keep].mean()
    amplitude = np.ptp(lift) / 2
    if amplitude < 1e-3:
        return None, amplitude, None  # the wake is steady
    up = np.flatnonzero((lift[:-1] < 0) & (lift[1:] >= 0))
    # straight line between the two samples on either side of each zero
    crossings = time[up] - lift[up] * (time[up + 1] - time[up]) / (lift[up + 1] - lift[up])
    periods = np.diff(crossings)
    # speed and diameter are both 1, so the frequency is the Strouhal number
    return 1 / periods.mean(), amplitude, 100 * np.ptp(periods) / periods.mean()


def runs():
    """(Reynolds number, mesh refinement, folder) of each finished run."""
    found = []
    for folder in (HERE / "runs").glob("re*-mesh*"):
        if (folder / "log.foamPostProcess").exists():
            re, mesh = folder.name[2:].split("-mesh")
            found.append((float(re), float(mesh), folder))
    return sorted(found)


def read_lab():
    """Water tunnel rows: Reynolds number, Strouhal number and the effect of one vortex more or less."""
    return np.loadtxt(HERE / "reference" / "lab-measurements.csv", delimiter=",", skiprows=1)


def simulated():
    """One result per run, as a dictionary."""
    results = []
    for re, mesh, folder in runs():
        # columns: time, moment, drag, lift, front lift, rear lift
        data = np.loadtxt(folder / "postProcessing" / "forceCoeffs" / "0" / "forceCoeffs.dat")
        strouhal, amplitude, spread = shedding(data[:, 0], data[:, 3])
        results.append(dict(re=re, mesh=mesh, strouhal=strouhal, amplitude=amplitude, spread=spread))
    return results


def main():
    # check the frequency reading on a wave we know the answer to
    time = np.arange(0, 200, 0.05)
    assert abs(shedding(time, 0.3 + np.sin(2 * np.pi * 0.2 * time))[0] - 0.2) < 1e-4
    assert shedding(time, np.exp(-time))[0] is None

    lab = {round(re): strouhal for re, strouhal, _ in read_lab()}
    show = lambda value, digits=4: "" if value is None else f"{value:.{digits}f}"
    percent = lambda ours, other: None if ours is None or other is None else 100 * (ours / other - 1)
    rows = ["reynolds,mesh,strouhal,lift_amplitude,period_spread_percent,published,vs_published_percent,lab,vs_lab_percent"]
    for run in simulated():
        fit, tunnel = published(run["re"]), lab.get(run["re"])
        rows.append(",".join([
            f"{run['re']:g}", f"{run['mesh']:g}", show(run["strouhal"]), show(run["amplitude"]), show(run["spread"], 2),
            show(fit), show(percent(run["strouhal"], fit), 1), show(tunnel), show(percent(run["strouhal"], tunnel), 1)]))
    print("\n".join(rows))
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "comparison.csv").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
