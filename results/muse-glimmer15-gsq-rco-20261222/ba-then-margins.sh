cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222; bash before-after.sh > before-after/before-after.log 2>&1
X=D:/DualGPU/kernel/build-strata-0238-v100/strata-glimmer.exe
for a in "3 1" "3 0" "4 2" "5 2" "4 1"; do set -- $a; python -X utf8 vq.py mg-$1-$2 --exe $X --host-selector 0 GLIMMER_MARGIN=$1 GLIMMER_MARGIN_COOLDOWN=$2 2>&1 | tail -1; sleep 30; done > vq-margins2.log
