import struct,collections,re
NAMES={0:'F32',1:'F16',8:'Q8_0',16:'IQ2_XXS',17:'IQ2_XS',18:'IQ3_XXS',19:'IQ1_S',21:'IQ3_S',22:'IQ2_S',23:'IQ4_XS',29:'IQ1_M',30:'BF16'}
def read(p):
    f=open(p,'rb'); f.read(8); nt,nk=struct.unpack('<QQ',f.read(16)); S={0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}; align=32
    def s(): n,=struct.unpack('<Q',f.read(8)); return f.read(n).decode('utf-8','replace')
    def val(t):
        if t==8: return s()
        if t==9:
            et,n=struct.unpack('<IQ',f.read(12))
            if et==8:
                for _ in range(n): s()
            else: f.read(S[et]*n)
            return None
        return f.read(S[t])
    for _ in range(nk):
        k=s(); t,=struct.unpack('<I',f.read(4)); v=val(t)
        if k=='general.alignment': align=struct.unpack('<I',v)[0]
    T=[]
    for _ in range(nt):
        n=s(); d,=struct.unpack('<I',f.read(4)); dims=struct.unpack('<%dQ'%d,f.read(8*d)); pos=f.tell(); t,off=struct.unpack('<IQ',f.read(12)); T.append((n,dims,t,off,pos))
    return T,(f.tell()+align-1)//align*align,align
if __name__=='__main__':
    c={}
    for tag,p in (('2bit','D:/Launcher/models/nemochonk-gsq-rco-iq2/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ2_XXS.gguf'),('3bit','E:/Launcher/models/nemochonk-gsq-rco/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf')):
        T,start,al=read(p); print(tag,len(T),'tensors, data at',start,'align',al)
        for n,d,t,o,_ in T: c.setdefault(re.sub(r'blk\.\d+\.','',n),{}).setdefault(tag,collections.Counter())[NAMES.get(t,t)]+=1
    for k,v in c.items():
        if v.get('2bit')!=v.get('3bit'): print(k,'| 2bit',dict(v.get('2bit',{})),'| 3bit',dict(v.get('3bit',{})))
