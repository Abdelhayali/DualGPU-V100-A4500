# copies Muse Q8 and NemoChonk IQ3_XXS back to the SSD; hashes the source while reading it, then hashes the copy
import hashlib,os,sys,time
D,E='D:/Launcher/models/','E:/Launcher/models/'
for f in ('muse-glimmer-1.5-q8/Muse-Glimmer-1.5-30B-Q8_0.gguf','nemochonk-gsq-rco/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf'):
    if os.path.exists(E+f): sys.exit('already there: '+f)
    t=time.time(); h=hashlib.sha256()
    with open(D+f,'rb',buffering=0) as a, open(E+f+'.part','wb',buffering=0) as b:
        while c:=a.read(1<<24): h.update(c); b.write(c)
        os.fsync(b.fileno())
    g=hashlib.sha256()
    with open(E+f+'.part','rb',buffering=0) as b:
        while c:=b.read(1<<24): g.update(c)
    ok=h.digest()==g.digest() and os.path.getsize(D+f)==os.path.getsize(E+f+'.part')
    if not ok: sys.exit('DIFFERENT: '+f)
    os.rename(E+f+'.part',E+f); print('SAME',f,f'{time.time()-t:.0f} s',flush=True)
