#!/bin/bash
# volta-revival 0.24.0-v100-qwen4.5 on the V100 16 GB alone, Unsloth UD-IQ3_XXS, one session.
CTX=${CTX:-262144}
R=/d/DualGPU/kernel/src-volta-revival
M=/d/DualGPU/models/qwen4-35b-a3b/volta-ud-iq3xxs
export CUDA_VISIBLE_DEVICES=0
export NINFER_PARTIAL_ELASTIC_KV=1 NINFER_PARTIAL_WIDE_LEND=1 NINFER_WIDE_CHUNK=16384 NINFER_SM70_QSA_INDEX_HMMA=1 NINFER_QSA_SKIP_DENSE_HIST=1 NINFER_SM70_MOE_EXPERT_HMMA=1 NINFER_SM70_MOE_EXPERT_Q8_WIDE=1 NINFER_SM70_MOE_EXPERT_HMMA_CPU_PREFILL=1 NINFER_SM70_PROJECTION_HMMA=1 NINFER_SM70_GDN_CHUNKED=1 NINFER_SM70_TENSOR_CORES=1
exec $R/build-v100/apps/ninfer-serve.exe $M/qwen4_ud_iq3xxs.ninfer --host 127.0.0.1 --port 8080 --model-id qwen4-35b-a3b \
  --config $R/scripts/profiles/qwen4-35b-a3b-tuned.json --max-concurrency 1 --max-context $CTX --kv-capacity $CTX \
  --spec mtp --draft-tokens 7 --mtp-joint-acceptance --gdn-async-commit --mtp-staged-drafts --cpu-verify-misses \
  --ngram-ram-mib auto --ngram-volume $M/qwen4_ud_iq3xxs.ngram --partial-ram-residency --no-expert-state \
  --host-context-mib 4096 --allow-unlocked-host-memory --ram-headroom-mib 1024 --hot-embedding-rows 8192 \
  --cpu-verify-workers 16 --hc-int8 --moe-fused-route --prefill-chunk 1024 --ngram-draft-tokens 15 "$@"
