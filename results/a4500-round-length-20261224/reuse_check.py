# reuse_check.py <name> [--url http://127.0.0.1:8931] [--len 64] [--model muse-glimmer-1.5] [--effort medium] [--max 700]
# Does the server reuse a long conversation on the next turn, or read it all again? For a model that is ALREADY RUNNING.
# Turn 1: a long source file + a task. Then four kinds of next request, each after a fresh copy of the same state is not needed:
#   chat      : the normal next turn of a chat, the answer sent back WITHOUT its thinking, plus a short new question
#   chat+think: the same with the thinking sent back too (reasoning_content)
#   chat long : the normal next turn with a long new question (about 1,500 tokens)
#   new tail  : the same file with a different task (the last message replaced)
# For each: tokens in the conversation, tokens the server had to read (timings.prompt_n) and the seconds that took.
import json,sys,time,urllib.request
n=sys.argv[1]; x=sys.argv[2:]
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
url=take('--url','http://127.0.0.1:8931'); L=float(take('--len','64')); model=take('--model','muse-glimmer-1.5'); effort=take('--effort','medium'); mx=int(take('--max','700'))
S='D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/'
src=''.join(open(S+f,encoding='utf-8').read() for f in ('glimmer_kernels.cuh','glimmer_flash_attn_tc.cuh','glimmer_engine.cu','nc_kquant_kernels.cu'))
head="Here is a source file.\n\n"+src[:int(L*1000*3.3)-200]+"\n\nThat was the file. Now a separate task: "
def ask(label,msgs):
    b={"model":model,"messages":msgs,"max_tokens":mx,"temperature":0,"reasoning_effort":effort}
    t0=time.time()
    r=json.load(urllib.request.urlopen(urllib.request.Request(url+'/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
    t=r['timings']; u=r.get('usage') or {}; m=r['choices'][0]['message']
    think=m.get('reasoning_content') or ''; ans=m.get('content') or ''
    print(f"{n} | {label:11s} | conversation {u.get('prompt_tokens',0):>7} tok | had to read {t['prompt_n']:>7} tok in {t.get('prompt_ms',0)/1000:6.1f} s | wrote {t['predicted_n']:>4} tok ({len(think)} chars of thinking, {len(ans)} of answer) at {t['predicted_per_second']:5.1f} tok/s | {time.time()-t0:5.0f} s in all",flush=True)
    return think,ans
u1={"role":"user","content":head+"write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."}
think,ans=ask('turn 1',[u1])
a_plain={"role":"assistant","content":ans}
ask('chat',[u1,a_plain,{"role":"user","content":"Now add type hints."}])
think2,ans2=ask('turn 1 again',[u1])
ask('chat+think',[u1,{"role":"assistant","content":ans2,"reasoning_content":think2},{"role":"user","content":"Now add type hints."}])
think3,ans3=ask('turn 1 again',[u1])
ask('chat long',[u1,{"role":"assistant","content":ans3},{"role":"user","content":"Now add type hints. For reference, here is more of the same project:\n\n"+src[400000:405000]}])
ask('new tail',[{"role":"user","content":head+"write a C function that reverses a singly linked list in place."}])
