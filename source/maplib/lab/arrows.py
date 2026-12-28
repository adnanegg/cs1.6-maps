"""arrows.py (run from source/): follow the shortest walk from every street plate of de_medina and compare its first 150-650 units with the arrow.
The targets T and the map name are written in here; change them for another map."""
import sys,json,re,ast,math,heapq
sys.path.insert(0,'maplib')
from bigcheck import Near
b=Near(__import__('pathlib').Path('de_medina/build/de_medina.bsp')); meta=json.load(open('de_medina/build/meta.json')); b.sky=tuple(meta['sky'])
lo,hi=b.models[0][:3],b.models[0][3:6]
b.rooms(meta['zones'],lo)
g=b.routes(lo,hi,max_drop=600)
g={n:[e for e in o if e[0][2]-n[2]>=-260] for n,o in g.items()}
P=meta['places']; T={'TANNERY':meta['sites']['A']['spot'],'FUNDUQ':meta['sites']['B']['spot'],'SOUK':P['covered souk'],'KASBAH':P['rampart foot'],'FERRAN':P['bakers'],'CITY GATE':meta['starts']['T']}
near=lambda p:min(g,key=lambda n:abs(n[0]-p[0])+abs(n[1]-p[1])+2*abs(n[2]-p[2]))
rev=b.reverse(g); D={k:b.times(rev,near(v)) for k,v in T.items()}
for l in open('de_medina/build/gen.log'):
    m=re.match(r"sign (\[.*\]) at (\(.*?\)) seen towards (-?\d+)",l)
    if not m: continue
    x,y=ast.literal_eval(m[2]); deg=int(m[3]); X,Y=x-2450,y-2720
    st=min((n for n in g if math.dist(n[:2],(X,Y))<50),key=lambda n:(abs(n[2]-n[2]),math.dist(n[:2],(X,Y))))
    lows=[n for n in g if math.dist(n[:2],(X,Y))<40]
    lows=[n for n in lows if n[2]>-30]; st=min(lows,key=lambda n:n[2])
    for ar,la,le,arrow in ast.literal_eval(m[1]):
        d=D[la]; n=st; walked=0; out=[]
        if n not in d: print(la,(x,y),'UNREACHABLE');continue
        marks={}
        while d[n]>0 and walked<700:
            k=min((e for e in g[n] if e[0] in d),key=lambda e:e[1]+d[e[0]])[0]
            walked+=math.dist(k[:2],n[:2]); n=k
            for q in (150,300,450,650):
                if walked>=q and q not in marks: marks[q]=(round(math.degrees(math.atan2(n[1]-st[1],n[0]-st[0]))-deg+180)%360-180)
        want={-1:'left(+)',1:'right(-)',2:'ahead(0)'}[arrow]
        print(f"{la:10}{(x,y)} deg {deg} {want:9} real {marks}  {d[st]:.1f}s")
