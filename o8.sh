#!/bin/bash

python o8.py > o8.txt
grep finally o8.txt
./salvo2mc.exe salvos/timedelta/oggca8.txt salvos/mc/oggca8 > null8

