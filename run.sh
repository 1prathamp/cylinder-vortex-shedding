#!/bin/bash
# One simulation in runs/. Usage: ./run.sh Re [endTime] [refine]
# Needs OpenFOAM 14 loaded: . /opt/openfoam14/etc/bashrc
set -e
cd "$(dirname "$0")"
re=${1:?Usage: ./run.sh Re [endTime] [refine]} end=${2:-200} refine=${3:-1}
run=runs/re$re-mesh$refine
if [ -e "$run" ]; then echo "$run already exists, delete it to run again"; exit 1; fi

mkdir -p "$run"
cp -r 0 constant system "$run"
cd "$run"
sed -i "s/^Re .*/Re $re;/" constant/physicalProperties
sed -i "s/^refine .*/refine $refine;/" system/blockMeshDict
# a finer mesh gets a smaller time step, so the Courant number stays the same
sed -i "s/^endTime .*/endTime $end;/; s/^deltaT .*/deltaT $(python3 -c "print(0.01/$refine)");/" system/controlDict

blockMesh > log.blockMesh
checkMesh > log.checkMesh
decomposePar > log.decomposePar
mpirun -np 3 foamRun -parallel > log.foamRun
reconstructPar -latestTime > log.reconstructPar
rm -r processor*
foamPostProcess -solver incompressibleFluid -latestTime -funcs "(vorticity writeCellCentres)" > log.foamPostProcess
echo "$run done"
