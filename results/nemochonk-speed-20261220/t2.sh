#!/bin/bash
# t2.sh <tag> : answer checks, then prefill + speed (temp 0 and 0.7) on the server run.sh started
cd /d/DualGPU; R=results/nemochonk-speed-20261220; tag=$1
if ! curl -s localhost:8910/health 2>/dev/null | grep -q '"loaded": true'; then echo "NOT LOADED"; grep -v "still starting" $R/serve-$tag.log | tail -4 | cut -c1-250; exit 1; fi
python -I $R/sanity.py 8910 2>&1 | tail -14
python -I $R/nc_prefill.py 8910 1500 8000 32000 2>&1 | tail -3
echo "-- temperature 0"; python -I $R/nc_speed.py 8910 400 0 1 2>&1 | cut -c1-80
echo "-- temperature 0.7"; python -I $R/nc_speed.py 8910 400 0.7 2 2>&1 | cut -c1-80
grep "peer-time\|spec cost\|spec mtp\|CPU pairs\|promotion cache\|prefill:" results/logs/ncs-$tag.log | tail -9 | cut -c1-330
