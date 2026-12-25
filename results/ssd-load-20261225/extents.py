# extents.py FILE...: in how many separate pieces a file lies on its drive (1 = one piece; thousands = scattered,
# which makes a hard disk seek all the time while it reads the file). Only asks the file system; reads no file data.
import ctypes, ctypes.wintypes as wt, os, struct, sys
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE]
k32.CreateFileW.restype = wt.HANDLE
k32.DeviceIoControl.argtypes = [wt.HANDLE, wt.DWORD, wt.LPVOID, wt.DWORD, wt.LPVOID, wt.DWORD, ctypes.POINTER(wt.DWORD), wt.LPVOID]
k32.DeviceIoControl.restype = wt.BOOL
k32.CloseHandle.argtypes = [wt.HANDLE]
FSCTL_GET_RETRIEVAL_POINTERS = 0x00090073
def extents(path):
    h = k32.CreateFileW('\\\\?\\' + os.path.abspath(path), 0x80, 7, None, 3, 0, None)   # FILE_READ_ATTRIBUTES
    if h == wt.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error(), path)
    try:
        n, vcn, size = 0, 0, 1 << 20
        out = ctypes.create_string_buffer(size)
        while True:
            start = ctypes.c_longlong(vcn); got = wt.DWORD(0)
            ok = k32.DeviceIoControl(h, FSCTL_GET_RETRIEVAL_POINTERS, ctypes.byref(start), 8, out, size, ctypes.byref(got), None)
            err = ctypes.get_last_error()
            if not ok and err != 234:                       # 234 = more data follows
                if err == 38: return n                      # nothing (left) to list
                raise ctypes.WinError(err, path)
            count = struct.unpack_from('<I', out.raw, 0)[0]
            n += count
            if ok: return n
            vcn = struct.unpack_from('<q', out.raw, 16 + (count - 1) * 16)[0]   # NextVcn of the last piece listed
    finally:
        k32.CloseHandle(h)
for p in sys.argv[1:]:
    try:
        s = os.path.getsize(p); e = extents(p)
        print(f'{e:8d} pieces | {s / 1e9:6.2f} GB | {s / 1e6 / max(e, 1):9.1f} MB per piece | {p}')
    except Exception as ex:
        print(f'   error | {p}: {ex}')
