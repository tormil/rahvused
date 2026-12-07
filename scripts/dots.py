import json,gzip,numpy as np,random
from shapely.geometry import Polygon,box,Point
from shapely import prepared
from collections import defaultdict
from PIL import Image
cells=json.load(open('calib/cells_old.json'));binb=open('ehr/dots.bin','rb').read()
F21=np.load('calib/F21.npy');F26=np.load('calib/F26.npy');c26=json.load(open('calib/c26.json'))
new=[tuple(k) for k in c26['new']];asu=c26['asu'];N=len(cells);NA=N+len(new)
allc=[(c[0],c[1]) for c in cells]+new
# residential polygons per cell
B=defaultdict(list)
for line in gzip.open('/tmp/elamud.ndjson.gz','rt'):
    d=json.loads(line);p=d['p']
    if len(p)<3: x,y=p[0];poly=box(x-4,y-4,x+4,y+4)
    else:
        poly=Polygon(p)
        if not poly.is_valid: poly=poly.buffer(0)
        if poly.is_empty or poly.area<4: x,y=p[0];poly=box(x-4,y-4,x+4,y+4)
    f=max(1,min(d.get('f') or 1,30));w=f*(d.get('r') or 1)*(0.1 if d['o']=='11103' else 1)
    a,b,c_,e=poly.bounds
    for cx in range(int(a//1000),int(c_//1000)+1):
        for cy in range(int(b//1000),int(e//1000)+1): B[(cx,cy)].append((poly,w))
rng=random.Random(2026)
def sampler(key):
    cb=box(key[0]*1000,key[1]*1000,key[0]*1000+1000,key[1]*1000+1000);parts=[]
    for poly,w in B.get(key,[]):
        g=poly.intersection(cb)
        if not g.is_empty and g.area>=1: parts.append((g,g.area*w))
    if not parts: return None
    cum=np.cumsum([p[1] for p in parts]);cum=cum/cum[-1]
    def s():
        g=parts[min(int(np.searchsorted(cum,rng.random())),len(parts)-1)][0];a,b,c_,e=g.bounds;pg=prepared.prep(g)
        for _ in range(60):
            x=rng.uniform(a,c_);y=rng.uniform(b,e)
            if pg.contains(Point(x,y)):return x,y
        q=g.representative_point();return q.x,q.y
    return s
def enc(out,x,y,cat,bx,by):
    v=(min(2047,max(0,int(round(x-bx))))<<13)|(min(2047,max(0,int(round(y-by))))<<2)|cat;out+=bytes(((v>>16)&255,(v>>8)&255,v&255))
def cats4(F):  # est,rus,ukr,bel,fin,rest,unk -> list of 2-bit cats, muud dots ordered ukr,bel,fin,rest handled by order in file
    return [0]*F[0]+[1]*F[1]+[3]*F[6], [2]*(F[2]+F[3]+F[4]+F[5])
def write(F,positions_for,fn):
    out=bytearray();tot=0
    for i in range(NA):
        F_i=[int(v) for v in F[i]];n=sum(F_i)
        if n==0: continue
        key=allc[i];bx=key[0]*1000-500;by=key[1]*1000-500
        P=positions_for(i,n)
        a,b=cats4(F_i);cl=a+b;rng.shuffle(cl)
        for (x,y),ct in zip(P,cl): enc(out,x,y,ct,bx,by)
        tot+=n
    open(fn+'.bin','wb').write(out)
    W=1200;H=-(-len(out)//(W*3));Image.frombytes('RGB',(W,H),bytes(out+bytes(W*H*3-len(out)))).save(fn+'.png',optimize=True)
    print(fn,tot,len(out)//3)
# existing positions (2021, EHR-adjusted)
old=[];k=0
for c in cells:
    n=c[3]+c[4]+c[5]+c[6];bx=c[0]*1000-500;by=c[1]*1000-500;L=[]
    for q in range(n):
        v=(binb[3*k]<<16)|(binb[3*k+1]<<8)|binb[3*k+2];L.append((bx+(v>>13),by+((v>>2)&2047)));k+=1
    old.append(L)
assert k*3==len(binb)
P21={}
def pos21(i,n):
    L=list(old[i]) if i<N else []
    rng.shuffle(L)
    if len(L)>=n: P=L[:n]
    else:
        s=sampler(allc[i]);P=L[:]
        while len(P)<n:
            if s: P.append(s())
            elif L: x,y=rng.choice(L);P.append((x+rng.uniform(-3,3),y+rng.uniform(-3,3)))
            else: P.append((allc[i][0]*1000+rng.uniform(0,1000),allc[i][1]*1000+rng.uniform(0,1000)))
    P21[i]=P;return P
write(F21.astype(int) if F21.shape[0]==NA else np.vstack([F21,np.zeros((NA-N,7),int)]),pos21,'calib/dots21')
def pos26(i,n):
    L=list(P21.get(i,[]));rng.shuffle(L)
    if len(L)>=n: return L[:n]
    s=sampler(allc[i]);P=L[:]
    while len(P)<n:
        if s: P.append(s())
        elif L: x,y=rng.choice(L);P.append((x+rng.uniform(-3,3),y+rng.uniform(-3,3)))
        else: P.append((allc[i][0]*1000+rng.uniform(0,1000),allc[i][1]*1000+rng.uniform(0,1000)))
    return P
write(F26.astype(int),pos26,'calib/dots26')
# cells.json
F21x=np.vstack([F21,np.zeros((NA-N,7))]).astype(int);F26i=F26.astype(int)
out=[]
for i in range(NA):
    E,Nn=allc[i];a=F21x[i];b=F26i[i]
    raw=cells[i][2] if i<N else 0
    out.append([E,Nn,raw,int(a[0]),int(a[1]),int(a[2]+a[3]+a[4]+a[5]),int(a[6]),asu[i],int(a[2]),int(a[3]),int(a[4])]+[int(v) for v in b])
json.dump(out,open('calib/cells.json','w'),separators=(',',':'))
print('cells',len(out))
