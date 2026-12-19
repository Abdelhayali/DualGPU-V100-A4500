import json,time,urllib.request,re,sys
U='http://127.0.0.1:8910/v1/chat/completions'
Q=[("What is 17*23? Answer with the number only.","391"),
   ("What is the capital of Australia? One word.","canberra"),
   ("Translate to Spanish: 'The cat is sleeping on the chair.'","gato"),
   ("Which planet is known as the Red Planet? One word.","mars"),
   ("If a train travels 120 km in 1.5 hours, what is its average speed in km/h? Number only.","80"),
   ("Write a Python one-liner that reverses a string s.","[::-1]"),
   ("A farmer has 17 sheep; all but 9 run away. How many are left? Number only.","9"),
   ("What is the chemical symbol for gold?","au")]
out=[]
for q,a in Q:
    b={"messages":[{"role":"user","content":q}],"max_tokens":1900}
    t=time.time(); r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=600)); dt=time.time()-t
    m=r['choices'][0]['message']; c=(m.get('content') or ''); tm=r['timings']
    fin=r['choices'][0].get('finish_reason')
    tail=c[-200:].replace('\n',' ')
    row={"q":q,"expect":a,"finish":fin,"tokens":tm['predicted_n'],"tps":round(tm['predicted_per_second'],1),"found_in_tail":a.lower() in c[-300:].lower(),"tail":tail}
    print(json.dumps(row)); out.append(row)
json.dump(out,open(sys.argv[1],'w'),indent=1)
