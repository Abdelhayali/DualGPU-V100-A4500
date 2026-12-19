import json,re,sys,time,urllib.request
d=json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status')); l=d.get('log') or []; s='\n'.join(l) if isinstance(l,list) else str(l)
g=re.findall(r'n_gen =\s+(\d+), tg =\s+([\d.]+)',s[-800:])
print(time.strftime('%H:%M'),d['preset'],d['health'],'current',g[-1] if g else None)
print(open(sys.argv[1],errors='ignore').read().strip()[-420:])
