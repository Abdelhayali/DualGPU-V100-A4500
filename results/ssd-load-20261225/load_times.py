# load_times.py LABEL MODEL PRESET KERNEL: unloads what the Launcher has loaded, loads one Launcher option through the
# Launcher's own API and reports how long it took until it was ready, which drive the model file was read from, and one
# short answer (tokens and tok/s) to show that it works. One line is added to load-times.jsonl.
import json, os, re, subprocess, sys, time, urllib.request

label, mid, preset, kernel = sys.argv[1:5]
API = 'http://127.0.0.1:7860'
HERE = os.path.dirname(os.path.abspath(__file__))


def post(path, body, timeout=300):
    req = urllib.request.Request(API + path, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    return urllib.request.urlopen(req, timeout=timeout).read()


def status():
    return json.load(urllib.request.urlopen(API + '/api/status', timeout=30))


def cards():
    out = subprocess.run('nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits', capture_output=True, text=True).stdout
    return [int(x) for x in out.split()]


try:
    post('/api/stop', {'slot': 0})
except Exception as e:
    print('stop:', e, flush=True)
for _ in range(90):                                   # both cards must be free before the timed load starts
    time.sleep(2)
    if all(u < 1200 for u in cards()):
        break
time.sleep(3)

t0 = time.time()
post('/api/start', {'id': mid, 'preset': preset, 'kernel': kernel, 'params': None, 'slot': 0})
health = None
for i in range(900):
    time.sleep(2)
    try:
        health = status().get('health')
    except Exception:
        continue                                      # the Launcher answers slowly while a big file loads
    if health == 'ready' or (health in ('stopped', 'failed', 'error') and i > 5):
        break
load_s = time.time() - t0

files = []
try:
    log = ' '.join(str(l) for l in (status().get('log') or []))
    files = sorted(set(re.findall(r'[A-Za-z]:[/\\][^ "\']+?\.(?:gguf|strata)', log)))
except Exception:
    pass
drives = sorted(set(f[0].upper() for f in files))

answer = {}
if health == 'ready':
    body = {'model': 'local', 'max_tokens': 400, 'temperature': 0,
            'messages': [{'role': 'user', 'content': 'Write a Python function that checks whether a number is prime. Code only.'}]}
    t1 = time.time()
    try:
        req = urllib.request.Request('http://127.0.0.1:8900/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'})
        d = json.load(urllib.request.urlopen(req, timeout=600))
        dt = time.time() - t1
        n = d['usage']['completion_tokens']
        answer = {'tokens': n, 'seconds': round(dt, 1), 'tok_s': round(n / dt, 1), 'has_text': bool((d['choices'][0]['message'].get('content') or '').strip())}
    except Exception as e:
        answer = {'error': str(e)[:200]}

rec = {'label': label, 'model': mid, 'preset': preset, 'kernel': kernel, 'health': health, 'load_s': round(load_s),
       'model_files': [f.replace('\\', '/') for f in files], 'drives': drives, 'answer': answer, 'cards_mib': cards(),
       'time': time.strftime('%Y-%m-%d %H:%M:%S')}
with open(os.path.join(HERE, 'load-times.jsonl'), 'a', encoding='utf-8') as f:
    f.write(json.dumps(rec) + '\n')
print(f"{label} | {preset} | {health} after {load_s:.0f} s | model files on drive {','.join(drives) or '?'} | "
      f"answer: {answer.get('tokens', '-')} tokens at {answer.get('tok_s', '-')} tok/s | cards MiB {rec['cards_mib']}", flush=True)
sys.exit(0 if health == 'ready' else 1)
