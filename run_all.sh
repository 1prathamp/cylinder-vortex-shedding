#!/bin/bash
# Runs all nine simulations. Took me about an hour.

# go to the folder this script is in
cd "$(dirname "$0")"

# xargs gives each line below to run.sh, and keeps 4 going at once
# the numbers are: Reynolds number, end time, mesh size
xargs -P 4 -L 1 ./run.sh <<LIST
444 200 1.5
51.3 600
444 200
402 200
309 200
202 200
100 200
26.8 200
444 200 0.67
LIST
