# run.sh NAME MODEL MODE [args]: one engine process on both cards with the Launcher's NemoChonk settings (32K context), no server
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1,0 NCX_PEER_HEAT=D:/DualGPU/models/nemochonk-gsq-rco/gsq-use.bin NCX_ELASTIC_KV=0 NCX_SPEC_LENIENT=0 NCX_MTP_DEPTH=2
n=$1; m=$2; mode=$3; shift 3
curl -s -m 5 http://127.0.0.1:7860/api/status | grep -q '"model": null' || { echo "a model is loaded: not started"; exit 1; }
D:/DualGPU/kernel/strata-nemochonk-0241-hybrid/strata-nemochonk.exe $mode --model $m --ctx 32768 --peer-device 1 --tmax 2048 "$@" > $n.out 2> $n.log
echo "$n exit $?"; grep -E 'READY|golden|rror' $n.log | cut -c1-230 | tail -10
