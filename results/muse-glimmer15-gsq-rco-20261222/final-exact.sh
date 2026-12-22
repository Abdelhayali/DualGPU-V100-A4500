# final-exact.sh: final V100 hard suite, exact decoding, 512K-context setup (pictures on the A4500), then the missed questions again
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222
L=muse15-iq3xxs-strata0238tc2-exact-v100-512k; C=$R/strata-hard-v100-512k-exact.json
rm -f hard-$L.live.txt
bash strata-hard.sh $L $C 8910; sleep 12
bash retry-v100.sh $L $C
echo "FINAL DONE"
