# speedq.py: speed-per-question.png, the tok/s of every question of the accuracy test for Q8 before (llama.cpp, margin 3),
# Q8 now (our two-card engine, exact) and the 4-bit default, from the three hard-*.log files.
import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
R='D:/DualGPU/results/'
def parse(p):
    d={}
    for l in open(p,encoding='utf-8',errors='ignore'):
        m=re.match(r'\s+\[(\d+)\]\s+(\w+)\s+(.*?)\s+(RIGHT|WRONG)(?:, (\d+) tokens)?(?:, ([\d.]+) tok/s)?',l)
        if m: d[int(m.group(1))]=(m.group(2),m.group(3).strip(),m.group(4),float(m.group(6)) if m.group(6) else None)
    return d
new=parse(R+'muse-glimmer15-q8-both-20261224/hard-muse15-q8-both-0238b2-exact-300k.log')
old=parse(R+'muse-glimmer15-q8-20261223/hard-muse15-q8-llama-both-margin3-224k.log')
i4=parse(R+'a4500-round-length-20261224/hard-muse15-int4-a4500-0241b3-auto-300k.log')
names={'coding':'Coding','reasoning':'Reasoning','ifeval':'Instructions','search':'Search','agent':'Agent','vision':'Pictures','longctx':'Long text'}
rows=[]; last=None
for n in sorted(old):
    sec,q,_,_=old[n]
    if sec!=last: rows.append(('S',names.get(sec,sec),sec)); last=sec
    rows.append(('R',n,q[:34],old.get(n),new.get(n),i4.get(n)))
def cell(v):
    if v is None: return ('...','#999999')
    return (('%.1f'%v[3] if v[3] is not None else '-')+('' if v[2]=='RIGHT' else '  WRONG'),'#1b1b1b' if v[2]=='RIGHT' else '#b00020')
def mean(d,sec):
    v=[x[3] for x in d.values() if x[0]==sec and x[3] is not None]
    return ('%.0f'%(sum(v)/len(v))) if v else '...'
hr=0.30; H=len(rows)*hr+1.6
fig=plt.figure(figsize=(8.6,H),dpi=150); ax=fig.add_axes([0.02,0.005,0.96,0.99]); ax.set_xlim(0,1); ax.set_ylim(0,H); ax.axis('off')
x=[0.0,0.055,0.50,0.68,0.86]; ink='#1b1b1b'; sub='#555555'; y=H-0.15
ax.text(0,y-0.2,'Speed of each question, tok/s (accuracy test, 2026-12-24)',fontsize=13,fontweight='bold',color=ink,va='center'); y-=0.5
ax.add_patch(Rectangle((0,y-0.62),1,0.62,facecolor='#ececec',edgecolor='none'))
for xi,t in ((x[0],'#'),(x[1],'Question'),(x[2],'Q8 before\n(margin 3)'),(x[3],'Q8 now\n(exact)'),(x[4],'4-bit\ndefault')):
    ax.text(xi+0.008,y-0.31,t,fontsize=9.5,fontweight='bold',color=ink,va='center',linespacing=1.1)
y-=0.62
for r in rows:
    if r[0]=='S':
        ax.add_patch(Rectangle((0,y-hr),1,hr,facecolor='#dfe6ee',edgecolor='none'))
        ax.text(0.008,y-hr/2,r[1],fontsize=10,fontweight='bold',color=ink,va='center')
        for xi,d in ((x[2],old),(x[3],new),(x[4],i4)): ax.text(xi+0.008,y-hr/2,'mean '+mean(d,r[2]),fontsize=9,color=sub,va='center')
    else:
        _,n,q,o,nw,f=r
        ax.text(x[0]+0.008,y-hr/2,str(n),fontsize=9,color=sub,va='center'); ax.text(x[1]+0.008,y-hr/2,q,fontsize=9.3,color=ink,va='center')
        for xi,v in ((x[2],o),(x[3],nw),(x[4],f)):
            s,c=cell(v); ax.text(xi+0.008,y-hr/2,s,fontsize=9.5,color=c,va='center')
        ax.plot([0,1],[y-hr,y-hr],color='#e2e2e2',lw=0.6)
    y-=hr
ax.text(0,y-0.2,'Q8 before: llama.cpp engine, margin 3, 224K. Q8 now: our two-card engine, no margin, 300K. Picture rows: writing speed only.',fontsize=8.2,color=sub,va='center')
fig.savefig(R+'muse-glimmer15-q8-both-20261224/speed-per-question.png',facecolor='white')
