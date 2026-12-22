# before-after.sh: official Strata 0.2.38 (A) and our build (B, exact; M, margin 3) on the V100, 128K, temperature 0, order A B M M B A, 45 s cool-down between runs
cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222; A=D:/DualGPU/kernel/dl-strata-0238/ex/strata-glimmer.exe; B=D:/DualGPU/kernel/build-strata-0238-v100/strata-glimmer.exe; export VQ_READ=1
sleep 20
r() { n=$1; shift; python -X utf8 vq.py ba-$n "$@" 2>&1 | tail -1; sleep 45; }
r A1 --exe $A; r B1 --exe $B --host-selector 0; r M1 --exe $B --host-selector 0 GLIMMER_MARGIN=3; r M2 --exe $B --host-selector 0 GLIMMER_MARGIN=3; r B2 --exe $B --host-selector 0; r A2 --exe $A
echo "== pictures"; python -X utf8 vis.py v100-visA4500 v100-stock 2>&1
echo "BEFORE-AFTER DONE"
