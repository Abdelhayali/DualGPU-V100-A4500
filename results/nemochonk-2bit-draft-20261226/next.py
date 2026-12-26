import json
P={p['id']:p['ids'] for p in json.load(open('prompts.json'))}; o=[]
for l in open('q3-gen.out'):
    if l.startswith('GEN '): h,t=l.split(' :',1); k=h.split()[1]; g=[int(x) for x in t.split()]; o.append({'id':k,'ids':P[k]+g,'n_prompt':len(P[k])}); print(h,len(g))
json.dump(o,open('follow.json','w'))
