# queue-v100.sh: after the baseline's retries, unload llama.cpp and run the hard suite on the V100 (Strata 0.2.38 + our tensor-core code), exact drafting
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222
until grep -q "RETRY DONE" retry-muse15-iq3xxs-llamacpp-exact-a4500/retry.log; do sleep 5; done
curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 10
bash strata-hard.sh muse15-iq3xxs-strata0238tc-exact-v100 $R/strata-hard-v100-margin0.json 8910
tail -20 hard-muse15-iq3xxs-strata0238tc-exact-v100.log
