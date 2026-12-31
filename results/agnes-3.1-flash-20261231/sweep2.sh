# sweep2.sh: largest context that fits (8-bit KV), one drafted token, and more layers on the V100
cd /d/DualGPU/results/agnes-3.1-flash-20261231; B="-b 512 -ub 512"
SIZES="32768 200000" bash llama.sh 1m-q8-nodraft 1048576 q8_0 $B -ts 14,18; sleep 4
SIZES="32768 200000" bash llama.sh 512k-q8-nodraft 524288 q8_0 $B -ts 14,18; sleep 4
bash llama.sh 128k-q8-mtp1 131072 q8_0 $B -ts 14,18 --spec-type draft-mtp --spec-draft-n-max 1; sleep 4
bash llama.sh 128k-q8-nodraft-v100more 131072 q8_0 $B -ts 17,15; sleep 4
bash llama.sh 128k-q8-nodraft-a45more 131072 q8_0 $B -ts 11,21
echo "SWEEP2 DONE"
