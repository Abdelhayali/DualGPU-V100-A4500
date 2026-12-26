"""run_jobs.py JOBS OUT [sparse [CHOSEN RECENT]]: one engine process, our INT4 default settings (300K, A4500), no server.
Refuses to start while a model is loaded in the Launcher or RAM is short."""
import json, os, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
jobs, out = sys.argv[1], os.path.join(HERE, sys.argv[2])
st = json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status', timeout=10))
if any(s.get('model') for s in [st] + (st.get('slots') or [])): sys.exit('a model is loaded in the Launcher: not started')
free = float(subprocess.check_output(['powershell', '-NoProfile', '-c', '(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB']).decode())
if free < 25: sys.exit(f'only {free:.0f} GB RAM free: not started')
c = json.load(open('D:/DualGPU/configs/strata/muse15-int4-a4500-0241-exact-300k.json'))
a = c['args'][:]
for k in ('--mmproj', '--vision-mode'): i = a.index(k); del a[i:i + 2]
env = dict(os.environ, CUDA_DEVICE_ORDER='PCI_BUS_ID', CUDA_VISIBLE_DEVICES='1')
if len(sys.argv) > 3:
    env['GLIMMER_KVQSA_DIR'] = 'D:/DualGPU/models/kvqsa-muse-glimmer-1.5'
    if len(sys.argv) > 5: env['GLIMMER_KVQSA_TOPK'], env['GLIMMER_KVQSA_PIN'] = sys.argv[4], sys.argv[5]
os.makedirs(out, exist_ok=True); log = open(os.path.join(out, 'engine.log'), 'w')
p = subprocess.Popen(['D:/DualGPU/kernel/strata-glimmer-0241-kvqsa/strata-glimmer.exe', *a, '--jobs', os.path.join(HERE, jobs), '--jobs-out', out],
                     env=env, stdout=log, stderr=log, cwd=out)
seen, top, t0 = set(), 0, time.time()
while True:
    done = p.poll() is not None
    m = subprocess.run(['nvidia-smi', '-i', '1', '--query-gpu=memory.used', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.strip()
    top = max(top, int(m or 0))
    for f in sorted(x for x in os.listdir(out) if x.endswith('.gen.json')):
        if f in seen: continue
        try: g = json.load(open(os.path.join(out, f)))
        except ValueError: continue
        seen.add(f); n = len(g['gen_ids'])
        print(f"{time.time()-t0:5.0f} s  {g['id']}: write {g['decode_tok_s']:.1f} tok/s, {1000*n/max(g['decode_tok_s'],.01)/max(g['rounds'],1):.1f} ms a round, "
              f"{n/max(g['rounds'],1):.1f} tokens a round, read {g['pp_tok_s']:.0f} tok/s, {n} tokens, nan {g['nan']}", flush=True)
    if done: break
    time.sleep(3)
print('exit', p.returncode, '| most card memory', top, 'MiB')
