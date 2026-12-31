cd /d/DualGPU; R=results/muse-ud-iq3m-20261231; D=/d/Launcher/models/muse-ud-iq3m/Muse-Glimmer-1.5-30B-UD-IQ3_M.gguf
until [ "$(stat -c %s $D 2>/dev/null)" = "$(cut -d' ' -f1 /d/Launcher/models/muse-ud-iq3m/want.txt)" ]; do sleep 5; done
[ "$(sha256sum $D | cut -c1-64)" = "$(cut -d' ' -f2 /d/Launcher/models/muse-ud-iq3m/want.txt)" ] && echo CHECKSUM_OK || { echo CHECKSUM_WRONG; exit 1; }
t() { python -X utf8 $R/ctxmax.py "$@" 2>&1 | tail -4 | tee -a $R/ctxmax.txt; }
t 256k-c256 $R/base-q4_1-c256.json 262144
t 256k-c512 $R/base-q4_1-c512.json 262144
t 384k-c256 $R/base-q4_1-c256.json 393216
t 128k-q8-c256 $R/base-q8_0-c256.json 131072
echo SWEEP DONE
