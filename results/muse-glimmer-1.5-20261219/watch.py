# watch.py <server log> <suite log>: exit 0 with a line when the suite is done or an answer loops
import re,sys,time
while True:
    s=open(sys.argv[1],errors='ignore').read()
    L=[int(x) for x in re.findall(r"\|\s+eval time =\s+[\d.]+ ms /\s+(\d+) tokens",s)]
    g=re.findall(r"n_gen =\s+(\d+)",s[-400:]); cur=int(g[-1]) if g else 0
    r=re.findall(r"tg_3s =\s+([\d.]+)",s[-400:]); fast=float(r[-1]) if r else 0
    if max(L+[0])>=100000 or cur>60000 or (cur>30000 and fast>200): print('LOOP after',len(L),'answers, longest',max(L+[0]),'current',cur,'speed',fast); break
    if 'overall' in open(sys.argv[2],errors='ignore').read(): print('SUITE DONE'); break
    time.sleep(30)
print(open(sys.argv[2],errors='ignore').read()[-700:])
