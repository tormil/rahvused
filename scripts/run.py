import json,csv,re,collections,numpy as np,random,sys
sys.path.insert(0,'calib');from ipf import ipf,integerize
ST='stat/data/stat/'
U=json.load(open('calib/units.json'));units=U['units']
au=json.load(open('calib/asula_unit.json'))
m=json.load(open('site2/meta.json'));raw=json.load(open('data/raw.json'));cells=raw['cells'];A=m['asula']
N=len(cells);K=7
d=json.load(open(ST+'RL21429.json'));el=d['dimension']['Elukoht']['category'];nR=d['size'][4];val=d['value']
def rl(code):
    i=el['index'][code];v=[val[i*nR+j] for j in range(nR)];return v[0],np.array([v[1],v[2],v[3],v[4],v[5],sum(v[6:14]),v[14]],float)
NAT21_tot,NAT21=rl('1')
# grid attributes
g={}
for r in csv.DictReader(open('stat/grid2021_ehak.csv',encoding='utf-8-sig')):
    mm=re.match(r'1kmN(\d+)E(\d+)',r['GRD_INSPIR']);g[(int(mm.group(2)),int(mm.group(1)))]=r
def region(okood,mkood):
    if okood=='0784':return '784'
    if okood=='0793':return '793'
    return str(int(mkood))
reg=[region(g[(c[0],c[1])]['OKOOD'].zfill(4),g[(c[0],c[1])]['MKOOD']) for c in cells]
# census region vectors 2021
REGCODE={'37':'00370000000000','39':'00390000000000','45':'00450000000000','50':'00500000000000','52':'00520000000000','56':'00560000000000','60':'00600000000000','64':'00640000000000','68':'00680000000000','71':'00710000000000','74':'00740000000000','79':'00790000000000','81':'00810000000000','84':'00840000000000','87':'00870000000000'}
R21={k:rl(v)[1] for k,v in REGCODE.items()}
R21['784']=rl('003707840000L4')[1];R21['793']=rl('00790793000001')[1];R21['37']=R21['37']-R21['784'];R21['79']=R21['79']-R21['793']
# ---- 2021 cell totals with -4 imputation
tot=np.array([c[2] if c[2]>=0 else 2 for c in cells],float)
mask4=np.array([c[2]<0 for c in cells])
R=int(NAT21_tot-tot.sum());print('residual for -4 cells',R)
# reduce cells to 1 in units where grid exceeds census most
ucensus={k:u['tot'] for k,u in units.items()}
ugrid=collections.Counter();
for i,c in enumerate(cells): ugrid[au[c[7]]]+=tot[i]
order=sorted([i for i in range(N) if mask4[i]],key=lambda i:-(ugrid[au[cells[i][7]]]-ucensus.get(au[cells[i][7]],ugrid[au[cells[i][7]]]))/max(1,ucensus.get(au[cells[i][7]],1)))
rr=random.Random(7)
for i in order[:(-R if R<0 else 0)]: tot[i]=1
if R>0:
    for i in order[::-1][:R]: tot[i]=3
assert tot.sum()==NAT21_tot,(tot.sum(),NAT21_tot)
# ---- seeds
def uvec(uid):
    u=units[uid];return np.array(u['vec'],float)
seed=np.zeros((N,K))
for i,c in enumerate(cells):
    a=A[c[7]];uv=uvec(au[c[7]]);
    es=(a[2]/a[1]) if (a[1] and a[2] is not None and a[1]>0) else uv[0]/uv.sum()
    es=min(max(es,0),1);ne=uv[1:]/max(uv[1:].sum(),1e-9)
    seed[i]=tot[i]*np.r_[es,(1-es)*ne]+1e-3*uv/uv.sum()
cons=[]
idx_by=lambda keyf:{k:np.array(v) for k,v in (lambda dd:[dd.setdefault(keyf(i),[]).append(i) or None for i in range(N)] and dd)({}).items()}
def groups(keyf):
    dd=collections.defaultdict(list)
    for i in range(N): dd[keyf(i)].append(i)
    return {k:np.array(v) for k,v in dd.items()}
G_as=groups(lambda i:cells[i][7]);G_u=groups(lambda i:au[cells[i][7]]);G_r=groups(lambda i:reg[i])
for a,idx in G_as.items():
    x=A[a]
    if x[1] and x[2] is not None and x[1]>=20: cons.append((idx,0,tot[idx].sum()*min(1,x[2]/x[1])))
for u,idx in G_u.items():
    v=uvec(u);gt=tot[idx].sum()
    for k in range(K): cons.append((idx,k,gt*v[k]/v.sum()))
for r,idx in G_r.items():
    v=R21[r];gt=tot[idx].sum()
    for k in range(K): cons.append((idx,k,gt*v[k]/v.sum()))
allidx=np.arange(N)
for k in range(K): cons.append((allidx,k,NAT21[k]))
X,it,err=ipf(seed,tot,cons,iters=300)
print('ipf21',it,err)
from regfix import region_targets
regs=list(G_r);T=region_targets(regs,{r:tot[G_r[r]].sum() for r in regs},R21,NAT21)
F21=integerize(X,tot,[(G_r[r],T[r]) for r in regs])
print('national 2021',F21.sum(0).tolist(),NAT21.astype(int).tolist())
for r in ['784','37','45','793','79','68']:
    idx=G_r[r];print(r,F21[idx].sum(0).tolist(),R21[r].astype(int).tolist())
np.save('calib/F21.npy',F21);np.save('calib/tot21.npy',tot)
