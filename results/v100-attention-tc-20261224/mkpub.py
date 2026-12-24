# mkpub.py: writes the accuracy-test pages of the public strata-v100 repo (muse/results) from the suite logs of this folder
import re
R='D:/DualGPU/results/v100-attention-tc-20261224/'; O='D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/'; PUB='D:/v100_qwen4_35/muse/results/'
PART={'coding':'Coding','reasoning':'Reasoning','ifeval':'Instructions','search':'Search','agent':'Agent','vision':'Pictures','longctx':'Long text'}
def rd(p):
    d={}; ov=None
    for l in open(p,errors='ignore'):
        m=re.match(r'\s+\[(\d+)\]\s+(\w+)\s+(.+?)\s+(RIGHT|WRONG)[^,]*,(?:\s*(\d+) tokens,)?\s*([0-9.]+) tok/s',l)
        if m: d[int(m.group(1))]=(m.group(2),m.group(3).strip(),m.group(4)=='RIGHT',m.group(5) or '',float(m.group(6)))
        m=re.match(r'\s+overall\s+([0-9.]+)\s+gen\s+([0-9.]+) tok/s',l)
        if m: ov=float(m.group(2))
    return d,ov
def page(mode,title,note):
    old,oo=rd(O+f'hard-muse15-iq3xxs-strata0238tc4-{mode}-v100-512k.log'); new,no=rd(R+f'hard-muse15-iq3xxs-strata0238tc5-attn-{mode}-v100-512k.log')
    assert len(new)==72 and len(old)==72
    L=[f'# Accuracy test, {title}, 512K context (V100, engine of 2026-12-24)','',
       'Our own test of 7 parts with reasoning on (highest effort), temperature 0, no token limits that cut answers. 72 questions.',
       'Engine of 2026-12-24: attention on the tensor cores. The last column is the engine of 2026-12-23 on the same questions.','',
       '| Part | Right | Mean speed (tok/s) | Engine of 12-23 (tok/s) |','|---|---|---|---|']
    tot=[0,0,0.0,0.0]
    for k,nm in PART.items():
        q=[i for i in new if new[i][0]==k]; r=sum(new[i][2] for i in q); a=sum(new[i][4] for i in q)/len(q); b=sum(old[i][4] for i in q)/len(q)
        ag=' (last short step of each task only)' if k=='agent' else ''
        L.append(f'| {nm} | {r} of {len(q)} | {a:.0f}{ag} | {b:.0f} |'); tot[0]+=r; tot[1]+=len(q); tot[2]+=sum(new[i][4] for i in q); tot[3]+=sum(old[i][4] for i in q)
    L+=[f'| **All** | **{tot[0]} of {tot[1]}** | {tot[2]/72:.0f} | {tot[3]/72:.0f} |','',note.format(new=no,old=oo),'',
        '| # | Part | Question | Result | Tokens | tok/s | Engine of 12-23 (tok/s) |','|---|---|---|---|---|---|---|']
    for i in sorted(new):
        k,q,ok,t,v=new[i]; L.append(f"| {i} | {PART[k]} | {q[:40]} | {'right' if ok else '**wrong**'} | {t} | {v} | {old[i][4]} |")
    open(PUB+f'accuracy-test-{mode}-512k.md','w',encoding='utf-8',newline='\n').write('\n'.join(L)+'\n'); print(mode,tot[0],'of',tot[1],'mean %.1f'%(tot[2]/72),'overall',no)
page('exact','exact drafting','Speed over all generated tokens: {new} tok/s (engine of 12-23: {old}; first engine of 12-22: 74.7; both 72 of 72). The loop breaker acted once. The card was at about 81 C in this run (clock held near 1,000 of 1,530 MHz); a cooler card is faster.')
page('margin3','margin 3 drafting','Speed over all generated tokens: {new} tok/s (engine of 12-23: {old}, 72 of 72). With margin 3 the text is not the model\'s own: see the main README.\n\nThe missed question (`calc`): the answer\'s inner functions assign to a variable without declaring it `nonlocal`, so the code fails when run. Exact drafting on the same engine got it right. Asked again with margin 3 at temperature 1.0, three times at each of four effort levels, it was right in 10 of 12 runs; the same runs with the previous attention kernels (`GLIMMER_VOLTA_TC_ATTN=0`): 11 of 12. Margin drafting slips on this question about one time in ten with either kernel.')
