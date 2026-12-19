import re,time
s=open('server-hard-300k-guard3.log',errors='ignore').read()
P=re.findall(r"\|\s+eval time =\s+([\d.]+) ms /\s+(\d+) tokens",s)
t=sum(float(a) for a,b in P); n=sum(int(b) for a,b in P)
g=re.findall(r"n_gen =\s+(\d+)",s[-400:])
print(time.strftime('%H:%M'),len(P),'answers, longest',max([int(b) for a,b in P]+[0]),', avg',round(n/(t/1000),1) if t else 0,'tok/s, current',g[-1] if g else 0)
print(open('hard-300k-guard3.log',errors='ignore').read().strip()[-400:])
