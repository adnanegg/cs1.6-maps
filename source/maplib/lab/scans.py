import sys,time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
import assets as A,numpy as np; from PIL import Image,ImageDraw; from concurrent.futures import ProcessPoolExecutor
L=[eval(a) for a in sys.argv[2:]]
def g(a):
    t=time.time(); m=A.thing(*a[:3],**(a[3] if len(a)>3 else {})); k=list(m.strips)[0]; st=m.strips[k]
    P=np.array([c[0] for s in st for c in s]);N=np.array([c[1] for s in st for c in s]);uv=np.array([c[2:4] for s in st for c in s]); I=np.arange(len(P)).reshape(-1,3)
    v=[(P,N,uv,I,m.skins[k],'')]; return a,len(I),A.shot(v,(260,220),25,18,over=2)[0],A.shot(v,(260,220),140,35,over=2)[0],np.ptp(P,axis=0).round(),time.time()-t
def safe(a):
    try: return g(a)
    except Exception as e: print(a[0],'does not load:',repr(e)[:90]); b=Image.new('RGBA',(260,220)); return a,0,b,b,np.zeros(3),0
im=Image.new('RGB',(6*264,-(-len(L)//3)*240),(140,165,200)); d=ImageDraw.Draw(im)
for i,(a,n,p,q,s,t) in enumerate(ProcessPoolExecutor(4).map(safe,L)):
    x,y=i%3*528,i//3*240; im.paste(p,(x,y),p); im.paste(q,(x+264,y),q); d.text((x,y+224),f'{a[0]} {n} tris {s} {t:.0f}s',fill='black')
im.save(sys.argv[1],quality=90)
