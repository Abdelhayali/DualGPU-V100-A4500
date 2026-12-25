# read_speed.py FILE [GB] [START_GB]: reads part of a file straight from the drive (no Windows file cache, no check sum)
# and prints the drive's read speed. Changes nothing.
import ctypes, ctypes.wintypes as wt, os, sys, time
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE]; k32.CreateFileW.restype = wt.HANDLE
k32.ReadFile.argtypes = [wt.HANDLE, wt.LPVOID, wt.DWORD, ctypes.POINTER(wt.DWORD), wt.LPVOID]; k32.ReadFile.restype = wt.BOOL
k32.SetFilePointerEx.argtypes = [wt.HANDLE, ctypes.c_longlong, ctypes.POINTER(ctypes.c_longlong), wt.DWORD]; k32.SetFilePointerEx.restype = wt.BOOL
k32.CloseHandle.argtypes = [wt.HANDLE]
k32.VirtualAlloc.argtypes = [wt.LPVOID, ctypes.c_size_t, wt.DWORD, wt.DWORD]; k32.VirtualAlloc.restype = wt.LPVOID
path = sys.argv[1]; gb = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0; start = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
CH = 16 * 1024 * 1024
buf = k32.VirtualAlloc(None, CH, 0x3000, 0x04)
h = k32.CreateFileW('\\\\?\\' + os.path.abspath(path), 0x80000000, 7, None, 3, 0x20000000 | 0x08000000, None)
if h == wt.HANDLE(-1).value: raise ctypes.WinError(ctypes.get_last_error(), path)
k32.SetFilePointerEx(h, int(start * 1e9) // CH * CH, None, 0)
want = int(gb * 1e9); done = 0; n = wt.DWORD(0); t0 = time.time(); worst = 0.0
while done < want:
    t = time.time()
    if not k32.ReadFile(h, buf, CH, ctypes.byref(n), None) or n.value == 0: break
    worst = max(worst, time.time() - t); done += n.value
dt = time.time() - t0; k32.CloseHandle(h)
print(f'{done / 1e6 / dt:6.0f} MB/s | {done / 1e9:.1f} GB in {dt:.1f} s from {start:.0f} GB | slowest 16 MB block {worst * 1000:.0f} ms | {path}')
