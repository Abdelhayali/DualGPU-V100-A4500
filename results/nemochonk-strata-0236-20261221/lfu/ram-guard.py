"""While stock + --peer-pool is loaded: free RAM < 2 GB -> unload slot 0 at once. Ends when that run is over."""
import ctypes, json, time, urllib.request
class MS(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong)] + [(c, ctypes.c_ulonglong) for c in "abcde"]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30
L = "D:/DualGPU/results/nemochonk-strata-0236-20261221/lfu/peerpool-quick.log"
while True:
    t = open(L).read() if __import__("os").path.exists(L) else ""
    if "before (engine before today)" in t or "Ultra 512K (new engine) loading" in t: break
    if free_gb() < 2.0:
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:7860/api/stop", data=b'{"slot":0}', headers={"Content-Type": "application/json"}, method="POST"), timeout=30)
        open(L, "a").write(time.strftime("%H:%M:%S") + f" RAM GUARD (always-on): {free_gb():.1f} GB free, unloaded\n"); break
    time.sleep(2)
