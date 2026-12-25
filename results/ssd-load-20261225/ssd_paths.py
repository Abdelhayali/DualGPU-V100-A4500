# ssd_paths.py [--apply] CONFIG.json ...: points run settings (configs/strata/*.json) at the SSD copies.
#
# A path is changed only when the copy on the SSD was proven the same as the original (copy-*.json written by
# ssd_copy.py, "match": true). Big files (64 MB and more) are switched; small files stay where they are. A folder is
# switched only if it is listed in DIRS below and every file in it has a proven copy. Without --apply nothing is
# written: the changes are only listed. Running it twice changes nothing more.
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_ROOTS = ['D:/DualGPU/models/', 'D:/Launcher/models/']     # the tested configs use the first, the Launcher the second
SRC, NEW = 'D:/Launcher/models/', 'E:/Launcher/models/'
BIG = 64 * 1024 * 1024
DIRS = ['qwen4-35b-a3b/gsq-rco-iq3-xxs/pack/tokenizer', 'qwen4-35b-a3b/gsq-rco-iq3-xxs/pack',
        'qwen4-35b-a3b/gsq-rco-iq3-xxs/mtp-rt-blk40']

proven = {}
for m in sorted(glob.glob(os.path.join(HERE, 'copy-*.json'))):
    for f in json.load(open(m, encoding='utf-8'))['files']:
        if f.get('match') and os.path.exists(NEW + f['file']) and os.path.getsize(NEW + f['file']) == f['size']:
            proven[f['file']] = f['size']

targets = [rel for rel, size in proven.items() if size >= BIG]
for d in DIRS:
    inside = [os.path.relpath(os.path.join(r, n), SRC).replace('\\', '/') for r, _, ns in os.walk(SRC + d) for n in ns]
    if inside and all(i in proven for i in inside):
        targets.append(d)
    else:
        print(f'folder not switched (not fully copied): {d}')

apply = '--apply' in sys.argv
changed_all = {}
for cfg in [a for a in sys.argv[1:] if a != '--apply']:
    raw = open(cfg, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw.decode('utf-8-sig')
    changed = []
    for rel in targets:
        for old in OLD_ROOTS:
            for a, b in ((old + rel + '"', NEW + rel + '"'),
                         ((old + rel).replace('/', '\\\\') + '"', NEW + rel + '"')):      # "D:\\DualGPU\\models\\..." form
                if a in text:
                    text = text.replace(a, b)
                    changed.append(rel)
    json.loads(text)                                           # still valid JSON
    left = [rel for rel in targets if any((old + rel + '"') in text for old in OLD_ROOTS)]
    assert not left, left
    name = os.path.basename(cfg)
    changed_all[name] = sorted(set(changed))
    print(f'{name}: {len(set(changed))} path(s) -> SSD' + (': ' + ', '.join(r.split('/')[-1] for r in sorted(set(changed))) if changed else ''))
    if apply and changed:
        open(cfg, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8'))
print(('written' if apply else 'dry run, nothing written') + f'; {len(targets)} proven files and folders can be switched')
if apply:
    p = os.path.join(HERE, 'paths-changed.json')
    old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    for k, v in changed_all.items():
        if v:
            old[k] = sorted(set(old.get(k, [])) | set(v))
    json.dump(old, open(p, 'w', encoding='utf-8'), indent=1)
