# ssd_copy.py PLAN.json: copies model folders from the hard disk to the SSD and proves every copy.
#
# PLAN.json: {"src_root": "D:/Launcher/models", "dst_root": "E:/Launcher/models", "manifest": "copy-1.json",
#             "items": [{"folder": "muse-glimmer-1.5-q8"}, {"folder": "x", "exclude": ["name-or-subfolder", ...]},
#                       {"folder": "y", "include": ["only/this/file.gguf", "only-this-subfolder"]}]}
#
# Each file is read once from the source (SHA-256 taken from the bytes that were read), written to the destination,
# then the destination is read back and its SHA-256 must be the same. Reads and writes skip the Windows file cache
# (FILE_FLAG_NO_BUFFERING), so a 100 GB copy does not fill the RAM, the speeds printed are the drives' own, and the
# new files are not left in the cache (a load right after it is a cold load). Nothing is overwritten: a destination
# file that already exists stops the run. Exit code 0 only if every file matches.
import ctypes, ctypes.wintypes as wt, hashlib, json, os, sys, time

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE]
k32.CreateFileW.restype = wt.HANDLE
k32.ReadFile.argtypes = [wt.HANDLE, wt.LPVOID, wt.DWORD, ctypes.POINTER(wt.DWORD), wt.LPVOID]
k32.ReadFile.restype = wt.BOOL
k32.WriteFile.argtypes = [wt.HANDLE, wt.LPVOID, wt.DWORD, ctypes.POINTER(wt.DWORD), wt.LPVOID]
k32.WriteFile.restype = wt.BOOL
k32.CloseHandle.argtypes = [wt.HANDLE]
k32.FlushFileBuffers.argtypes = [wt.HANDLE]
k32.SetFilePointerEx.argtypes = [wt.HANDLE, ctypes.c_longlong, ctypes.POINTER(ctypes.c_longlong), wt.DWORD]
k32.SetFilePointerEx.restype = wt.BOOL
k32.SetEndOfFile.argtypes = [wt.HANDLE]
k32.SetEndOfFile.restype = wt.BOOL
k32.VirtualAlloc.argtypes = [wt.LPVOID, ctypes.c_size_t, wt.DWORD, wt.DWORD]
k32.VirtualAlloc.restype = wt.LPVOID

INVALID = wt.HANDLE(-1).value
GENERIC_READ, GENERIC_WRITE = 0x80000000, 0x40000000
SHARE_ALL, OPEN_EXISTING, CREATE_NEW = 7, 3, 1
NO_BUFFERING, SEQUENTIAL = 0x20000000, 0x08000000
ALIGN = 4096
CHUNK = 16 * 1024 * 1024
ADDR = k32.VirtualAlloc(None, CHUNK, 0x3000, 0x04)          # page-aligned, as unbuffered I/O needs
if not ADDR:
    raise OSError('VirtualAlloc failed')
BUF = memoryview((ctypes.c_char * CHUNK).from_address(ADDR))


def win(path):
    return '\\\\?\\' + os.path.abspath(path)


def open_read(path):
    h = k32.CreateFileW(win(path), GENERIC_READ, SHARE_ALL, None, OPEN_EXISTING, NO_BUFFERING | SEQUENTIAL, None)
    if h == INVALID:
        raise ctypes.WinError(ctypes.get_last_error(), path)
    return h


def read_chunk(h):
    n = wt.DWORD(0)
    if not k32.ReadFile(h, ADDR, CHUNK, ctypes.byref(n), None):
        err = ctypes.get_last_error()
        if err == 38:                                       # end of file
            return 0
        raise ctypes.WinError(err)
    return n.value


def sha_of(path, size):
    """SHA-256 of a file read without the file cache; returns (hex, seconds)."""
    t0 = time.time()
    sha = hashlib.sha256()
    if size:
        h = open_read(path)
        try:
            left = size
            while left > 0:
                n = read_chunk(h)
                if n == 0:
                    break
                n = min(n, left)
                sha.update(BUF[:n])
                left -= n
        finally:
            k32.CloseHandle(h)
        if left:
            raise IOError(f'{path}: {left} bytes short on read-back')
    return sha.hexdigest(), time.time() - t0


def copy_file(src, dst, size, label):
    """Copy src to dst; returns (sha256 of what was read from src, seconds)."""
    t0 = time.time()
    sha = hashlib.sha256()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.lexists(dst):
        raise FileExistsError(dst)
    if size == 0:
        open(dst, 'xb').close()
        return sha.hexdigest(), 0.0
    padded = (size + ALIGN - 1) // ALIGN * ALIGN
    hs = open_read(src)
    hd = k32.CreateFileW(win(dst), GENERIC_WRITE, 0, None, CREATE_NEW, NO_BUFFERING | SEQUENTIAL, None)
    if hd == INVALID:
        err = ctypes.get_last_error()
        k32.CloseHandle(hs)
        raise ctypes.WinError(err, dst)
    ok = False
    try:
        # take the whole space first: one piece on the SSD, and "disk full" shows before the copy, not after
        if not (k32.SetFilePointerEx(hd, padded, None, 0) and k32.SetEndOfFile(hd) and k32.SetFilePointerEx(hd, 0, None, 0)):
            raise ctypes.WinError(ctypes.get_last_error(), dst)
        done, mark, tm = 0, 0, time.time()
        while done < size:
            n = read_chunk(hs)
            if n == 0:
                raise IOError(f'{src}: ended at {done} of {size} bytes')
            n = min(n, size - done)
            sha.update(BUF[:n])
            w = (n + ALIGN - 1) // ALIGN * ALIGN
            if w > n:
                ctypes.memset(ADDR + n, 0, w - n)           # the last block is padded, the file is cut to size below
            wrote = wt.DWORD(0)
            if not k32.WriteFile(hd, ADDR, w, ctypes.byref(wrote), None) or wrote.value != w:
                raise ctypes.WinError(ctypes.get_last_error(), dst)
            done += n
            if done - mark >= 8 * 1024 ** 3:
                now = time.time()
                print(f'    {label}: {done / 1e9:6.1f} of {size / 1e9:.1f} GB, {(done - mark) / 1e6 / (now - tm):6.0f} MB/s', flush=True)
                mark, tm = done, now
        if not k32.FlushFileBuffers(hd):
            raise ctypes.WinError(ctypes.get_last_error(), dst)
        ok = True
    finally:
        k32.CloseHandle(hs)
        k32.CloseHandle(hd)
        if not ok and os.path.exists(dst):
            os.remove(dst)                                  # a broken partial copy is not left behind
    if padded != size:
        os.truncate(dst, size)
    return sha.hexdigest(), time.time() - t0


def main():
    plan = json.load(open(sys.argv[1], encoding='utf-8'))
    here = os.path.dirname(os.path.abspath(sys.argv[1]))
    src_root, dst_root = plan['src_root'], plan['dst_root']
    manifest_path = os.path.join(here, plan['manifest'])
    files = []
    for item in plan['items']:
        base = os.path.join(src_root, item['folder'])
        skip = {os.path.normcase(os.path.normpath(os.path.join(base, e))) for e in item.get('exclude', [])}
        # "include": only these files or sub-folders of the folder; without it, the whole folder
        starts = [os.path.join(base, i) for i in item['include']] if item.get('include') else [base]
        for start in starts:
            if os.path.isfile(start):
                files.append((os.path.relpath(start, src_root).replace('\\', '/'), os.path.getsize(start)))
                continue
            if not os.path.isdir(start):
                raise FileNotFoundError(start)
            for root, dirs, names in os.walk(start):
                dirs[:] = sorted(d for d in dirs if os.path.normcase(os.path.join(root, d)) not in skip)
                rel_dir = os.path.relpath(root, src_root)
                os.makedirs(os.path.join(dst_root, rel_dir), exist_ok=True)      # empty folders too
                for name in sorted(names):
                    p = os.path.join(root, name)
                    if os.path.normcase(p) in skip:
                        continue
                    files.append((os.path.relpath(p, src_root).replace('\\', '/'), os.path.getsize(p)))
    files.sort(key=lambda f: f[1])                           # small files first: a mistake shows in seconds
    total = sum(s for _, s in files)
    print(f'{len(files)} files, {total / 1e9:.2f} GB, {src_root} -> {dst_root}', flush=True)
    out, bad, t_all = [], 0, time.time()
    for rel, size in files:
        src, dst = os.path.join(src_root, rel), os.path.join(dst_root, rel)
        rec = {'file': rel, 'size': size}
        try:
            h_src, t_copy = copy_file(src, dst, size, rel.split('/')[-1][:40])
            h_dst, t_read = sha_of(dst, size)
            st = os.stat(src)
            os.utime(dst, (st.st_atime, st.st_mtime))
            same = h_src == h_dst and os.path.getsize(dst) == size
            rec.update(sha256=h_src, sha256_copy=h_dst, match=same,
                       copy_s=round(t_copy, 1), copy_mb_s=round(size / 1e6 / t_copy) if t_copy > 0.5 else None,
                       readback_s=round(t_read, 1), readback_mb_s=round(size / 1e6 / t_read) if t_read > 0.5 else None)
            if not same:
                bad += 1
            if size >= 64 * 1024 * 1024 or not same:
                print(f'  {"OK " if same else "BAD"} {rel} | {size / 1e9:.2f} GB | copy {rec["copy_mb_s"]} MB/s in {t_copy:.0f} s | '
                      f'read back from the SSD {rec["readback_mb_s"]} MB/s in {t_read:.0f} s | sha256 {h_src[:16]}', flush=True)
        except Exception as e:                               # e.g. a file another program holds: reported, the rest goes on
            bad += 1
            rec.update(match=False, error=f'{type(e).__name__}: {e}')
            print(f'  FAILED {rel}: {type(e).__name__}: {e}', flush=True)
        out.append(rec)
        json.dump({'src_root': src_root, 'dst_root': dst_root, 'files': out}, open(manifest_path, 'w', encoding='utf-8'), indent=1)
    small = sum(1 for r in out if r.get('match') and r['size'] < 64 * 1024 * 1024)
    print(f'{len(out) - bad} of {len(out)} files copied and proven the same ({small} of them small), '
          f'{total / 1e9:.2f} GB in {(time.time() - t_all) / 60:.1f} min; {bad} failed', flush=True)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
