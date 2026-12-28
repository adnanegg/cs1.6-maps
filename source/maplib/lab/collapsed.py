import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
import assets as A,pickle,numpy as np
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
d=defaultdict(list)
for f in (A.STORE/'baked').glob('*.pkl'):
    a=f.stem.rsplit('_',3); d[a[0]].append((a[1],int(a[2]),f))
def g(kv):
    n,L=kv; o=[]
    try: parts=A.load(n)
    except Exception as e: return [f'{n}: {e}']
    for pick,c,f in L:
        p=parts if pick=='None' else [parts[int(pick)]] if pick.isdigit() else [q for q in parts if pick in q[5]]
        if c<=0: continue
        Q=pickle.loads(f.read_bytes())[0]; r=np.ptp(Q,axis=0)/np.maximum(np.ptp(np.concatenate([q[0] for q in p]),axis=0),1e-9)
        if r.min()<.88: o.append(f'{f.stem} {r.round(2)}')
    return o
for o in ProcessPoolExecutor(3).map(g,d.items()):
    for l in o: print(l)
