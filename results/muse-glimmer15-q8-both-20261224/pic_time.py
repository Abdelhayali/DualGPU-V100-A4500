# pic_time.py <port> <label> [names...]: asks the picture questions of the accuracy test one by one (thinking on, xhigh,
# temperature 0, the suite's own checks through tools/eval/rerun_tasks.py) and prints how long each took and both cards' memory.
import os,subprocess,sys,time,re
port,label=sys.argv[1],sys.argv[2]
names=sys.argv[3:] or ['h_table_sum','h_table_lookup','h_chart_value','h_count_dots','h_small_text','h_spatial','h_clock','h_receipt']
R=os.path.dirname(os.path.abspath(__file__)); out=os.path.join(R,'pictures-'+label); os.makedirs(out,exist_ok=True)
env=dict(os.environ,EVAL_THINKING='1',EVAL_TOKEN_SCALE='50',EVAL_EFFORT='xhigh',EVAL_TEMPERATURE='0',EVAL_SEED='1')
def mem(): return subprocess.run('nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits',capture_output=True,text=True).stdout.strip().replace('\n',' / ')
tot=0; right=0
for n in names:
    t0=time.time()
    r=subprocess.run([sys.executable,'-X','utf8','-u','D:/DualGPU/tools/eval/rerun_tasks.py','--port',port,'--reps','1','--label',label+'-'+n,'--out',os.path.join(out,n+'.json'),n],capture_output=True,text=True,env=env,cwd='D:/DualGPU',encoding='utf-8',errors='replace')
    dt=time.time()-t0; tot+=dt
    m=re.search(r'(RIGHT|WRONG)(?:, [\d]+ tokens)?(?:, ([\d.]+) tok/s)?',r.stdout)
    ok=m.group(1) if m else 'NO RESULT'; right+=ok=='RIGHT'
    print(f"{label} | {n:15s} | {ok:5s} | {dt:6.1f} s in all | writing {m.group(2) if m and m.group(2) else '-'} tok/s | cards MiB (V100 / A4500): {mem()}",flush=True)
    if not m: print(r.stdout[-400:],r.stderr[-300:],flush=True)
print(f"{label} | TOTAL {right} of {len(names)} right | {tot:.0f} s for {len(names)} picture questions",flush=True)
