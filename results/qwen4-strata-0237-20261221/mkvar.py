# mkvar.py <base-suffix> <variant>: writes test-qwen4-0237-ud-exact-<base>-<variant>.json in both config folders (speed variants only)
import json,sys
base,var=sys.argv[1:3]; D='D:/DualGPU/models/qwen4-35b-a3b/'
S='D:/DualGPU/configs/strata/'; L='D:/Launcher/service/configs/strata/'; P='test-qwen4-0237-ud-exact-'
c=json.load(open(L+P+base+'.json')); a=c['args']; u=c.setdefault('user_args',[]); e=c['env']
def setf(f,v):
    for x in (a,u):
        if f in x: x[x.index(f)+1]=v
    if f not in a: a.extend([f,v])
for v in var.split('+'):
    if v=='base': pass
    elif v=='save': setf('--expert-profile-save',D+f'strata/expert-profile-{base}-learned.bin'); setf('--expert-profile-save-every','2')
    elif v=='learned': a[a.index('--expert-profile')+1]=D+f'strata/expert-profile-{base}-learned.bin'
    elif v=='selbf16': c['dflash2']['pack']=D+'dflash2-radixark/qwen4-dflash2-q4_0-bf16sel.pack'
    elif v=='dfq8': c['dflash2']['pack']=D+'dflash2-radixark/qwen4-dflash2-q8_0-bf16sel.pack'
    elif v=='signal': e['STRATA_PEER_DIRECT_SIGNAL']='1'
    elif v.startswith('conf'): setf('--draft-conf',v[4:])
    elif v.startswith('spec'): setf('--spec',v[4:])
    elif v=='nores': a.remove('--resident-experts')
    elif v.startswith('on_'): e['STRATA_'+v[3:]]='1'
    else: sys.exit('unknown '+v)
n=f'{base}-{var}'; c['log']=f'D:/DualGPU/results/logs/qwen4-0237-ud-exact-{n}.log'; c['note']='SPEED TEST: '+n
for d in (S,L): json.dump(c,open(d+P+n+'.json','w'),indent=1)
print(n)
