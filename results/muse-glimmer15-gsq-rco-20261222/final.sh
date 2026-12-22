# final.sh: final V100 hard suites with the 512K-context setup (pictures on the A4500): margin 3 first, then exact; after each one the
# missed questions are retried (once as in the suite, then 3 times at every effort level)
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222
for M in margin3 exact; do
  L=muse15-iq3xxs-strata0238tc2-$M-v100-512k; C=$R/strata-hard-v100-512k-$M.json
  bash strata-hard.sh $L $C 8910; sleep 12
  bash retry-v100.sh $L $C; sleep 12
done
echo "FINAL DONE"
