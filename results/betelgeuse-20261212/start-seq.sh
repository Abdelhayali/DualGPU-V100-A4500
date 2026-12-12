#!/bin/bash
# usage: start.sh LABEL CTX NCPUMOE CACHE [extra...]
L=$1; C=$2; N=$3; M=$4; shift 4
B=/d/DualGPU/kernel/betelgeuse-0.10.0-src/bin/bel-server.exe
MD=/d/DualGPU/models/qwen4-35b-a3b
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=${GPU:-1}
"$B" -m ${MODEL:-$MD/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf} --host 127.0.0.1 --port 8901 \
  -c $C -b 512 -ub 512 -np 1 -ngl 99 -fa on -t 12 --jinja \
  --load-mode none --lazy-mode on --cache-ram 0 --no-warmup --fit off \
  --n-cpu-moe $N -ot 'per_layer_token_embd\.weight=CPU' --moe-cache-mib $M --moe-cache-cpu-share 0 \
  --spec-type draft-dflash2 -md $MD/sagittarius-a/Qwen4-35B-A3B-DFlash2-MXFP4.gguf -ngld 99 -ctkd bf16 -ctvd bf16 \
  --spec-draft-n-ubatch 64 --spec-draft-n-max 7 --spec-draft-n-min 1 --spec-draft-p-min 0 --spec-draft-adaptive \
  --spec-verify sequential "$@" > logs-$L.txt 2>&1
