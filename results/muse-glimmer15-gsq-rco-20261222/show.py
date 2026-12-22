# show.py <log>: one short line per strata-speed.py result
import json,re,sys
for l in open(sys.argv[1],encoding='utf-8'):
    m=re.match(r"(\S+) (\w+) (\d): .*?(\{.*?\})",l)
    if m: t=json.loads(m[4]); print(m[1],m[2],m[3],'write',t.get('predicted_per_second'),f"({t.get('predicted_n')} tok)",'read',t.get('prompt_per_second'),'acc',t.get('draft_n_accepted'),'/',t.get('draft_n'))
    elif l.strip(): print(l.strip()[:200])
