#!/bin/bash

./mc2salvo.exe cut.mc > cut.txt

python pokus.py > pokus.txt
#./0degree_single_lane_arm.exe 64 4 /cygdrive/c/Golly/Patterns/Hroch/Metacell/0e0p_optimization_tmp/0_InterCell/salvos/lanephase/last6gliders.txt #/cygdrive/c/Golly/Patterns/Hroch/Metacell/0e0p_optimization_tmp/0_InterCell/salvos/timedelta/last6gliders.txt > log.txt 2> err.txt
#./0degree_single_lane_arm.exe 64 4 /cygdrive/c/Golly/Patterns/Hroch/Metacell/0e0p_optimization_tmp/0_InterCell/salvos/lanephase/CrabstretcherFly.txt tst.txt

#./salvo2mc.exe salvos/timedelta/crab2.txt salvos/mc/crab2
#./salvo2mc.exe salvos/timedelta/oggca3.txt salvos/mc/oggca3
./salvo2mc.exe salvos/timedelta/pokus.txt salvos/mc/pokus
#./salvo2mc.exe salvos/timedelta/cleanupmove.txt salvos/mc/cm
#./salvo2mc.exe salvos/timedelta/cleanupmove_0.txt salvos/mc/cm0
#./salvo2mc.exe salvos/timedelta/cleanupmove_7.txt salvos/mc/cm7

#./salvo2mc.exe /cygdrive/c/Golly/Patterns/Hroch/Metacell/0e0p_optimization/gen.txt #/cygdrive/c/Golly/Patterns/Hroch/Metacell/0e0p_optimization/gen
#./salvo2mc.exe salvos/timedelta/test.txt salvos/mc/test