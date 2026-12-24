# cmpq.py [exact|margin3]: per-question speed of the new engine against the engine of 12-23 (same suite, 512K)
import re,sys
def rd(p):
    d={}; sec={}
    for l in open(p,errors='ignore'):
        m=re.match(r'\s+\[(\d+)\]\s+(\w+)\s+(.+?)\s+(RIGHT|WRONG)[^,]*,(?:\s*(\d+) tokens,)?\s*([0-9.]+) tok/s',l)
        if m: d[int(m.group(1))]=(m.group(2),m.group(3).strip()[:28],m.group(4),int(m.group(5) or 0),float(m.group(6)))
        m=re.match(r'\s+overall\s+([0-9.]+)\s+gen\s+([0-9.]+) tok/s',l)
        if m: sec['overall']=(float(m.group(1)),float(m.group(2)))
    return d,sec
M=sys.argv[1] if len(sys.argv)>1 else 'exact'
old,so=rd(f'D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/hard-muse15-iq3xxs-strata0238tc4-{M}-v100-512k.log')
new,sn=rd(f'D:/DualGPU/results/v100-attention-tc-20261224/hard-muse15-iq3xxs-strata0238tc5-attn-{M}-v100-512k.log')
print('| # | Section | Question | Result | Tokens | Before tok/s | After tok/s |'); print('|---|---|---|---|---|---|---|')
secs={}
for i in sorted(new):
    s,q,r,t,v=new[i]; o=old.get(i)
    print(f'| {i} | {s} | {q} | {r} | {t or ""} | {o[4] if o else ""} | {v} |')
    secs.setdefault(s,[]).append((o[4] if o else None,v))
print(); print('| Section | Questions | Before, mean tok/s | After, mean tok/s |'); print('|---|---|---|---|')
for s,v in secs.items():
    b=[a for a,_ in v if a]; print(f'| {s} | {len(v)} | {sum(b)/max(len(b),1):.0f} | {sum(x for _,x in v)/len(v):.0f} |')
b=[old[i][4] for i in new if i in old]; a=[v[4] for v in new.values()]
print('right',sum(1 for v in new.values() if v[2]=='RIGHT'),'of',len(new),'| overall old',so.get('overall'),'new',sn.get('overall'),'| mean per question old %.1f new %.1f'%(sum(b)/max(len(b),1),sum(a)/max(len(a),1)))
