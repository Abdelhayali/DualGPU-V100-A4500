#!/bin/bash
# each answered question of the running hard suite, with the model's writing speed of that answer (last tok/s line of the model log)
tail -n 0 -f /d/DualGPU/results/nemochonk-speed-20261220/hard-512k-medium.log | while IFS= read -r line; do
  case "$line" in
    *RIGHT*|*WRONG*)
      if [[ "$line" == *"tok/s"* ]]; then echo "$line"; else
        sp=$(curl -s -m 5 http://127.0.0.1:7860/api/status | python -c "import sys,json,re;L=json.load(sys.stdin)['log'];m=[re.search(r'([0-9.]+) tok/s',l) for l in L];m=[x.group(1) for x in m if x];print(m[-1] if m else '?')" 2>/dev/null)
        echo "$line, writing ${sp} tok/s"; fi ;;
    *error*|*Traceback*|*overall*|*"cut off"*) echo "$line" ;;
    "  "[a-z]*) [[ "$line" =~ ^\ \ [a-z]+\ +[0-9] ]] && echo "$line" ;;
  esac
done
