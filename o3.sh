#!/bin/bash

python o3.py > o3.txt
grep finally o3.txt
./salvo2mc.exe salvos/timedelta/oggca3.txt salvos/mc/oggca3 > null3
