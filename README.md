# Vortex shedding behind cylinders

Water flowing past a cylinder, simulated in 2D in OpenFOAM and compared with my team's own water tunnel measurements. At Reynolds number 100 the Strouhal number is within 0.1% of the published value. At the four Reynolds numbers we measured, the simulation is 10% to 13% above the tunnel at three of them and 51% above at the fourth, a gap I have not been able to explain.

![Strouhal number from OpenFOAM, the water tunnel and published data](images/strouhal.png)

## Question

A cylinder in a flow sheds vortices from one side and then the other. The Strouhal number, St = f D / U, is how often that happens, scaled by the diameter D and the flow speed U. In a fluid mechanics lab at Purdue, my team counted dye vortices in a water tunnel to measure it. Does a simulation at the same Reynolds numbers give the same answer, and if not, which one is off?

## Setup

| Setting | Value | Why |
| --- | --- | --- |
| Diameter and flow speed | Both 1 | The Strouhal number depends only on the Reynolds number, so one mesh covers every cylinder |
| Kinematic viscosity, ν | 1 / Re | Sets the Reynolds number, Re = U D / ν |
| Reynolds numbers | 26.8, 51.3, 202, 309, 402, 444 | The conditions from our lab |
| Extra Reynolds number | 100 | The flow there is laminar and 2D, so it is a fair test against published data |
| Flow model | Laminar, 2D | No turbulence model. See the limits below |
| Box | 20 D upstream, 30 D downstream, 20 D to each side | Keeps the edges far from the cylinder, which blocks 2.5% of the width |
| Mesh | 26,800 cells, 160 around the cylinder | Checked against a coarser and a finer mesh |
| Time | 200 time units of D / U, in steps of 0.01 | The Courant number stays below 1. Re = 51.3 runs to 600 because its shedding grows slowly |
| Start | The cylinder spins for the first 2 time units | A perfectly symmetric start can take very long to begin shedding |

## Results

![Vorticity behind the cylinder at four Reynolds numbers](images/wake.png)

At Re = 26.8 the wake is steady. At 51.3 it sheds slowly, and by 202 it is a clear street of alternating vortices.

The Strouhal number comes from the lift force, which goes up and down once for each pair of vortices. [compare.py](compare.py) averages the time between cycles over the last 40% of each run.

## Check

| Re | OpenFOAM | Published fit | Difference | Water tunnel | Difference |
| --- | --- | --- | --- | --- | --- |
| 26.8 | Steady | Steady below about 40 | | | |
| 51.3 | 0.1264 | 0.1244 | +1.6% | | |
| 100 | 0.1646 | 0.1647 | -0.1% | | |
| 202 | 0.1947 | No fit from 180 to 260 | | 0.1739 | +11.9% |
| 309 | 0.2093 | 0.2035 | +2.8% | 0.1846 | +13.4% |
| 402 | 0.2169 | 0.2060 | +5.3% | 0.1963 | +10.5% |
| 444 | 0.2196 | 0.2068 | +6.2% | 0.1457 | +50.7% |

**The mesh.** At Re = 444, the hardest case, 12,103, 26,800 and 60,300 cells give 0.2142, 0.2196 and 0.2216. The finest mesh is 0.9% above the one used here, so the mesh does not explain the gap to the published fit.

**The gap above Re = 260.** The simulation drifts further above the published fit as the Reynolds number rises. Real wakes become three-dimensional somewhere between 180 and 260, and a 2D simulation cannot do that. That is the likely reason, but I have not tested it with a 3D run.

**The water tunnel.** All four measurements are below the simulation. We counted whole vortices over 15 seconds, so each count is only good to about one vortex. The bars in the plot show that limit alone, and it covers the gap at only one of the four points.

**The odd point at Re = 444.** Both the simulation and the published fit say about 0.21 to 0.22, and we measured 0.146. The repeat counts agreed closely and we rechecked them, so I take the count as right. The cause is open. Some possibilities, none of them tested:

- The water was slower than we thought. We measured the flow speed separately from the counting. The count would match the published fit if the water was about 28% slower than that, which is close to our next slower tunnel setting.
- The dye tube, which sat close to the cylinder, disturbed the flow.

The point stays in the plot exactly as we measured it.

All the numbers are in [results/comparison.csv](results/comparison.csv).

## What I learned

Having two references is much better than one. With only the tunnel data, the 51% gap could have been the simulation's fault. The published fit is within 6.2% of the simulation there, so the simulation is unlikely to be the main cause.

Not tested: a 3D run, a wider box, and the effect of the tunnel's walls or the dye tube.

## Run it yourself

You need OpenFOAM 14 and Python with NumPy and Matplotlib. All nine runs took 56 minutes on 12 processor cores.

```bash
. /opt/openfoam14/etc/bashrc
./run_all.sh              # or one case: ./run.sh 100
python3 compare.py
python3 plot_strouhal.py
python3 plot_wake.py
```

## Credits

The water tunnel measurements were made by our lab team: Benton Struchtemeyer, Karna Gajjar, Ian Ristad, Shabkaad Ahmed and me. The simulations and this comparison are my own follow-up. The lab report and manual are not included.

## Reference

C. H. K. Williamson and G. L. Brown, "A series in 1/√Re to represent the Strouhal-Reynolds number relationship of the cylinder wake", *Journal of Fluids and Structures* 12, 1073–1085 (1998). The two fits in `compare.py`, for Re from 40 to 180 and from 260 to 1200, are as quoted in our course material.

## License

The code is under the [MIT License](LICENSE).
