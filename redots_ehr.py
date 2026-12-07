import json,gzip,numpy as np,random,sys
from shapely.geometry import Polygon,box,Point
from shapely import prepared, STRtree, points
from collections import defaultdict
from PIL import Image
S='/home/claude/work/site2/'
cells=json.load(open(S+'cells.json'));binb=open(S+'dots.bin','rb').read()
def load(fn,res):
    B=defaultdict(list)
    for line in gzip.open(fn,'rt'):
        d=json.loads(line);p=d['p']
        if len(p)<3: x,y=p[0];poly=box(x-4,y-4,x+4,y+4)
        else:
            poly=Polygon(p)
            if not poly.is_valid: poly=poly.buffer(0)
            if poly.is_empty or poly.area<4: x,y=p[0];poly=box(x-4,y-4,x+4,y+4)
        w=1
        if res:
            f=max(1,min(d.get('f') or 1,30));w=f*(d.get('r') or 1)*(0.1 if d['o']=='11103' else 1)
        minx,miny,maxx,maxy=poly.bounds
        for cx in range(int(minx//1000),int(maxx//1000)+1):
            for cy in range(int(miny//1000),int(maxy//1000)+1): B[(cx,cy)].append((poly,w))
    return B
R=load('/tmp/elamud.ndjson.gz',1);N=load('/tmp/mitteelamud.ndjson.gz',0)
rng=random.Random(42);out=bytearray(binb);k=0;moved=stuck=total=0
for i,cl in enumerate(cells):
    n=cl[3]+cl[4]+cl[5]+cl[6];bx=cl[0]*1000-500;by=cl[1]*1000-500
    nonres=[g for g,_ in N.get((cl[0],cl[1]),[])]
    if n and nonres:
        tree=STRtree(nonres)
        xs=[];ys=[]
        for q in range(n):
            v=(binb[3*(k+q)]<<16)|(binb[3*(k+q)+1]<<8)|binb[3*(k+q)+2];xs.append(bx+(v>>13));ys.append(by+((v>>2)&2047))
        hit=set(tree.query(points(np.c_[xs,ys]),predicate='intersects')[0].tolist())
        if hit:
            cb=box(cl[0]*1000,cl[1]*1000,cl[0]*1000+1000,cl[1]*1000+1000);parts=[]
            for poly,w in R.get((cl[0],cl[1]),[]):
                g=poly.intersection(cb)
                if not g.is_empty and g.area>=1: parts.append((g,g.area*w))
            if parts:
                cum=np.cumsum([p[1] for p in parts]);cum=cum/cum[-1]
                for q in hit:
                    g=parts[min(int(np.searchsorted(cum,rng.random())),len(parts)-1)][0];minx,miny,maxx,maxy=g.bounds;pg=prepared.prep(g)
                    for _ in range(60):
                        x=rng.uniform(minx,maxx);y=rng.uniform(miny,maxy)
                        if pg.contains(Point(x,y)):break
                    else: c=g.representative_point();x,y=c.x,c.y
                    cat=binb[3*(k+q)+2]&3;v=(min(2047,max(0,int(round(x-bx))))<<13)|(min(2047,max(0,int(round(y-by))))<<2)|cat
                    out[3*(k+q)]=(v>>16)&255;out[3*(k+q)+1]=(v>>8)&255;out[3*(k+q)+2]=v&255;moved+=1
            else: stuck+=len(hit)
    k+=n;total+=n
print('total',total,'moved',moved,'left in nonres (no residential in cell)',stuck)
open('/home/claude/work/ehr/dots.bin','wb').write(out)
W=1200;H=-(-len(out)//(W*3));Image.frombytes('RGB',(W,H),bytes(out+bytes(W*H*3-len(out)))).save('/home/claude/work/ehr/dots.png',optimize=True)
