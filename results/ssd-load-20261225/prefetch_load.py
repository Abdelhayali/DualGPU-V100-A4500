# prefetch_load.py LABEL MODEL PRESET KERNEL FILE...: like load_times.py, but while the Launcher loads the option the
# listed model files are read ahead in big blocks, so the engine finds them in Windows' file cache instead of waiting
# for its own small reads from the drive. Before the timed load the files are dropped from the cache (cold start).
import ctypes, ctypes.wintypes as wt, json, os, subprocess, sys, threading, time, urllib.request
label, mid, preset, kernel = sys.argv[1:5]; files = sys.argv[5:]
API = 'http://127.0.0.1:7860'; HERE = os.path.dirname(os.path.abspath(__file__))
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE]; k32.CreateFileW.restype = wt.HANDLE
k32.CloseHandle.argtypes = [wt.HANDLE]
def post(path, b): return urllib.request.urlopen(urllib.request.Request(API + path, json.dumps(b).encode(), {'Content-Type': 'application/json'}), timeout=300).read()
def cards(): return [int(x) for x in subprocess.run('nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits', capture_output=True, text=True).stdout.split()]
def drop_from_cache(p):   # an unbuffered open makes Windows drop the file's cached pages (when nothing else has it open)
    h = k32.CreateFileW('\\\\?\\' + os.path.abspath(p), 0x80000000, 7, None, 3, 0x20000000, None)
    if h != wt.HANDLE(-1).value: k32.CloseHandle(h)
pre = {}
def prefetch():
    t = time.time(); n = 0
    for p in files:
        fd = os.open(p, os.O_RDONLY | os.O_BINARY | os.O_SEQUENTIAL)
        try:
            while True:
                b = os.read(fd, 8 * 1024 * 1024)
                if not b: break
                n += len(b)
        finally: os.close(fd)
    pre.update(gb=round(n / 1e9, 2), s=round(time.time() - t, 1))
post('/api/stop', {'slot': 0})
for _ in range(90):
    time.sleep(2)
    if all(u < 1200 for u in cards()): break
time.sleep(3)
for p in files: drop_from_cache(p)
t0 = time.time(); th = threading.Thread(target=prefetch); th.start()
post('/api/start', {'id': mid, 'preset': preset, 'kernel': kernel, 'params': None, 'slot': 0})
health = None
for i in range(900):
    time.sleep(2)
    try: health = json.load(urllib.request.urlopen(API + '/api/status', timeout=30)).get('health')
    except Exception: continue
    if health == 'ready' or (health in ('stopped', 'failed', 'error') and i > 5): break
load_s = time.time() - t0; th.join()
rec = {'label': label, 'model': mid, 'preset': preset, 'kernel': kernel, 'health': health, 'load_s': round(load_s), 'read_ahead': pre, 'cards_mib': cards(), 'time': time.strftime('%Y-%m-%d %H:%M:%S')}
open(os.path.join(HERE, 'load-times.jsonl'), 'a', encoding='utf-8').write(json.dumps(rec) + '\n')
print(f"{label} | {preset} | {health} after {load_s:.0f} s | read ahead {pre.get('gb')} GB in {pre.get('s')} s ({pre.get('gb', 0) * 1000 / max(pre.get('s', 1), 0.1):.0f} MB/s) | cards MiB {rec['cards_mib']}", flush=True)
