#!/bin/bash
# t1.sh <tag> : prefill + speed (temp 0 and 0.7) on the server run.sh started
cd /d/DualGPU; R=results/nemochonk-speed-20261220; tag=$1
python -I $R/nc_prefill.py 8910 1500 8000 32000 2>&1
echo "-- temperature 0"; python -I $R/nc_speed.py 8910 400 0 1 2>&1 | cut -c1-80
echo "-- temperature 0.7"; python -I $R/nc_speed.py 8910 400 0.7 2 2>&1 | cut -c1-80
grep "peer-time\|spec cost\|spec mtp\|grouped\|FP16" results/logs/ncs-$tag.log | tail -7 | cut -c1-330
