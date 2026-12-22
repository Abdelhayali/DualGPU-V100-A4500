# sampled-table.py <suffix>...: right answers per coding question over the varied passes, totals, paired permutation test between the first setup and each other
import json,glob,sys,random
def load(n):
    d={}
    for f in sorted(glob.glob(f'hard/codingT0.7-{n}-s*.json')):
        for r in json.load(open(f,encoding='utf-8'))['log']: d.setdefault(r['task'],[]).append(bool(r['ok']))
    return d
S={n:load(n) for n in sys.argv[1:]}; names=list(S)
print('question'.ljust(15),*[n.replace('-resident','').ljust(9) for n in names])
for t in S[names[0]]: print(t.ljust(15),*[f"{sum(S[n].get(t,[]))}/{len(S[n].get(t,[]))}".ljust(9) for n in names])
for n in names: x=[v for q in S[n].values() for v in q]; print(n,f'{sum(x)}/{len(x)} = {100*sum(x)/len(x):.1f}')
random.seed(1); a=S[names[0]]
for n in names[1:]:
    b=S[n]; obs=sum(map(sum,b.values()))-sum(map(sum,a.values())); c=0; N=20000
    for _ in range(N):
        s=0
        for t in a:
            z=a[t]+b[t]; random.shuffle(z); s+=sum(z[len(a[t]):])-sum(z[:len(a[t])])
        c+=abs(s)>=abs(obs)
    print(f'{names[0]} vs {n}: {obs:+d} answers, p = {c/N:.3f} (shuffled within each question)')
