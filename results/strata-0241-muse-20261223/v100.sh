# V100, 3-bit GSQ IQ3_XXS, exact, 128K, same flags: ours - 0.2.41 - 0.2.41 - ours
O="--exe D:/DualGPU/kernel/strata-glimmer-0238-v100/strata-glimmer.exe"; N="--exe D:/DualGPU/kernel/dl-strata-0241/ex/strata-glimmer.exe --ctl D:/DualGPU/kernel/dl-strata-0241/control"
F="--card 0 --port 8910 --host-selector 0 --prefill-chunk 2048"
export VQ_READ=1
python -X utf8 vq.py v-ours1 $O $F; python -X utf8 vq.py v-new1 $N $F; python -X utf8 vq.py v-new2 $N $F; python -X utf8 vq.py v-ours2 $O $F; echo V100 DONE
