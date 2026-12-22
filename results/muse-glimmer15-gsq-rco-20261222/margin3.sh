# margin3.sh: hard suite on the V100 with margin 3 (pictures on the A4500), then the missed questions again at every effort level
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222; L=muse15-iq3xxs-strata0238tc-margin3-v100; C=$R/strata-hard-v100-margin3.json
bash strata-hard.sh $L $C 8910; sleep 10; bash retry-v100.sh $L $C
