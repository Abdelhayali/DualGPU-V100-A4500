"""compare.py NORMAL SPARSE: how far the sparse run's next-word probabilities are from the normal run's (same text, 64 best words)."""
import glob, os, sys
import numpy as np
def load(p):
    b = open(p, 'rb').read(); P, K = np.frombuffer(b, '<i4', 2); o = 8
    i = np.frombuffer(b, '<i4', P*K, o).reshape(P, K); o += 4*P*K
    l = np.frombuffer(b, '<f4', P*K, o).reshape(P, K); o += 4*P*K
    return i, l - np.frombuffer(b, '<f4', P, o)[:, None]
for a in sorted(glob.glob(sys.argv[1] + '/*.tf.bin')):
    b = os.path.join(sys.argv[2], os.path.basename(a))
    if not os.path.exists(b): continue
    (i, l), (j, m) = load(a), load(b); kl = []
    for r in range(len(i)):
        q = dict(zip(j[r], m[r])); low = m[r].min()
        kl.append(sum(np.exp(x)*(x - q.get(t, low)) for t, x in zip(i[r], l[r])))
    print(f"{os.path.basename(a)[:-7]}: same best word {np.mean(i[:,0]==j[:,0])*100:.1f}%, KLD mean {np.mean(kl):.5f}, worst {np.max(kl):.4f}, {len(i)} words")
