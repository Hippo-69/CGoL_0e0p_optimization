#!/bin/bash

python o4.py > o4.txt
grep finally o4.txt
./salvo2mc.exe salvos/timedelta/oggca4.txt salvos/mc/oggca4 > null4
