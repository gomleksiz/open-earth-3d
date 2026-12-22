#!/bin/sh
# geometry for one tile: one.sh i_j
cd tiles/$1 && export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 && for s in build1 build2 build3; do python3 -I ../../code/$s.py || exit 1; done > log.txt 2>&1; tail -1 log.txt
