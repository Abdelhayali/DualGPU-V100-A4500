# suite_speed.py <server.log>...: all tokens written / writing time, from the engine's "done" lines
import re,sys
for f in sys.argv[1:]:
    t=[(int(a),float(b)) for a,b in re.findall(r"done: (\d+) tokens in [\d.]+ s \(([\d.]+) tok/s\)",open(f,encoding="utf-8",errors="replace").read()) if float(b)>0]
    T=sum(a for a,_ in t); print(f, len(t),"requests",T,"tokens",round(T/sum(a/b for a,b in t),1),"tok/s")
