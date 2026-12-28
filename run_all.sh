#!/bin/bash
# Every simulation behind the results, four at a time (12 processor cores).
cd "$(dirname "$0")"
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
