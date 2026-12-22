#!/bin/sh
# colour + pack one tile
cd tiles/$1 && python3 -I ../../code/color.py > fin.txt 2>&1 && python3 -I ../../code/pack.py >> fin.txt 2>&1 && rm -f site/city.bin && echo "$1 ok" || { echo "$1 FAILED"; tail -3 fin.txt; }
