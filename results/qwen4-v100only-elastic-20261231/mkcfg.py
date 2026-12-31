# the V100-only option, written as: base (as in the Launcher), elastic (same engine, on-demand pictures), v0247 (Strata 0.2.47)
import json,copy
S='D:/DualGPU/configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m.json'
O='D:/DualGPU/configs/strata/test-qwen4-v100only-%s-1m.json'
b=json.load(open(S,encoding='utf-8'))
def save(n,c):
    c['log']=f'D:/DualGPU/results/logs/test-qwen4-v100only-{n}.log'; json.dump(c,open(O%n,'w',encoding='utf-8'),indent=1)
save('base',copy.deepcopy(b))
e=copy.deepcopy(b); e['vram_elastic']=True; e['vision'].update(elastic=True,elastic_idle_s=20); save('elastic',e)
v=copy.deepcopy(b); X='D:/DualGPU/kernel/dl-strata-0247/'
v['exe']=X+'ex/strata.exe'; v['cwd']=X+'control'; v['vision']['exe']=X+'ex/strata-vision.exe'
save('v0247',v)
