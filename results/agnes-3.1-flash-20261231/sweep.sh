# sweep.sh: first look at speed on both cards, without a drafter and with the model's own MTP drafter
cd /d/DualGPU/results/agnes-3.1-flash-20261231; O="-b 512 -ub 512 -ts 14,18"
bash llama.sh 128k-q8-nodraft 131072 q8_0 $O; sleep 4
bash llama.sh 128k-q8-mtp2 131072 q8_0 $O --spec-type draft-mtp --spec-draft-n-max 2; sleep 4
echo "SWEEP DONE"
