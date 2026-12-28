#!/bin/bash
# Runs one simulation.
# How to use it:  ./run.sh 100            (Reynolds number 100)
#                 ./run.sh 444 200 1.5    (Reynolds number, end time, mesh size)
# Load OpenFOAM first:  . /opt/openfoam14/etc/bashrc

# if anything goes wrong, stop right there
set -e

# no Reynolds number? then there's nothing to run
if [ -z "$1" ]; then
    echo "Give me a Reynolds number, like this: ./run.sh 100"
    exit 1
fi

# $1, $2 and $3 are what you typed after ./run.sh
re=$1
end_time=${2:-200}    # 200 if you didn't type one
mesh=${3:-1}          # 1 is the normal mesh, 1.5 is finer, 0.67 is coarser

# go to the folder this script is in
cd "$(dirname "$0")"

# every run gets its own folder
folder=runs/re$re-mesh$mesh
if [ -e "$folder" ]; then
    echo "$folder is already there. Delete it if you want to run it again."
    exit 1
fi

# copy the setup, so the original stays clean
mkdir -p "$folder"
cp -r 0 constant system "$folder"
cd "$folder"

# a finer mesh needs smaller time steps
time_step=$(python3 -c "print(0.01 / $mesh)")

# write my numbers into the settings files (sed is find and replace)
sed -i "s/^Re .*/Re $re;/" constant/physicalProperties
sed -i "s/^refine .*/refine $mesh;/" system/blockMeshDict
sed -i "s/^endTime .*/endTime $end_time;/" system/controlDict
sed -i "s/^deltaT .*/deltaT $time_step;/" system/controlDict

# each step saves what it prints in a log file, handy when something breaks

# build the mesh, then check it's a good one
blockMesh > log.blockMesh
checkMesh > log.checkMesh

# cut the mesh into 3 pieces, so 3 processor cores can share the work
decomposePar > log.decomposePar

# solve the flow. This is the slow part
mpirun -np 3 foamRun -parallel > log.foamRun

# glue the 3 pieces back together, then delete them
reconstructPar -latestTime > log.reconstructPar
rm -r processor*

# work out the spin (vorticity) and where each cell is, for the wake picture
foamPostProcess -solver incompressibleFluid -latestTime -funcs "(vorticity writeCellCentres)" > log.foamPostProcess

echo "$folder done"
