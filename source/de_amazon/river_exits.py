"""river_exits.py build/de_amazon.bsp: seconds from the river to dry land, per stretch. Run in de_amazon/."""
import sys; sys.path.insert(0,'../maplib')
import json,numpy as np,heapq
from pathlib import Path
from bigcheck import Near
def run(bsp):
    b=Near(Path(bsp)); meta=json.loads(Path('build/meta.json').read_text())
    lo,hi=b.models[0][:3],b.models[0][3:6]; lo=(lo[0],lo[1],-452.); b.rooms(meta['zones'],lo)
    g=b.routes(lo,hi); s=min(g,key=lambda n:abs(n[0]+2400)+abs(n[1]+2850)); ok=b.times(g,s)
    back={}
    for n,es in g.items():
        for m,t in es: back.setdefault(m,[]).append((n,t))
    d={n:0 for n in ok if n[2]>0 }; q=[(0,n) for n in d]; heapq.heapify(q)
    while q:
        t,n=heapq.heappop(q)
        if t>d[n]: continue
        for m,c in back.get(n,()):
            if t+c<d.get(m,1e9): d[m]=t+c; heapq.heappush(q,(t+c,m))
    R=[(d.get(n,99),n) for n in ok if n[2]<-160 and -3500<n[0]<3300 and n[1]<900]
    for x in range(-3500,3300,400):
        v=[t for t,n in R if x<=n[0]<x+400]
        if v: print(x,'median %.1f worst %.1f s'%(np.median(v),max(v)),end=' | ')
    print()
run(sys.argv[1])
