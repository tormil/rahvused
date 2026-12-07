import json,csv,re,collections,numpy as np,sys
sys.path.insert(0,'calib');from ipf import ipf,integerize
exec(open('calib/run.py').read().split('# ---- 2021 cell totals')[0])  # reuse loaders
F21=np.load('calib/F21.npy');tot21=np.load('calib/tot21.npy')
y=m['y2026'];C26=y['comp26'];C22=y['comp22']
def rv(k,cc):
    v=np.array(cc[k],float)
    if k=='37': v=v-np.array(cc['784'],float)
    if k=='79': v=v-np.array(cc['793'],float)
    return v
NAT26=np.array(C26['00'],float);print('NAT26',NAT26.sum())
g26={}
for r in csv.DictReader(open(ST+'rahvastik_1km_01012026.csv',encoding='utf-8'),delimiter=';'):
    mm=re.match(r'1kmN(\d+)E(\d+)',r['GRD_INSPIR']);n=int(r['RAHVAARV'])
    if n>0:g26[(int(mm.group(2)),int(mm.group(1)))]=n
pos={(c[0],c[1]):i for i,c in enumerate(cells)}
new=sorted(k for k in g26 if k not in pos)
allc=[(c[0],c[1]) for c in cells]+new
NA=len(allc)
# region + asula for new cells: nearest 2021 populated cell
xy=np.array([(c[0],c[1]) for c in cells])
near={}
for k in new:
    dd=((xy-np.array(k))**2).sum(1);near[k]=int(np.argmin(dd))
reg26=[reg[i] for i in range(N)]+[reg[near[k]] for k in new]
asu=[cells[i][7] for i in range(N)]+[cells[near[k]][7] for k in new]
tot26=np.array([g26.get(k,0) for k in allc],float)
seed=np.zeros((NA,K))
for i in range(NA):
    if tot26[i]==0: continue
    r=reg26[i];f=(rv(r,C26)/rv(r,C26).sum())/np.maximum(rv(r,C22)/rv(r,C22).sum(),1e-9)
    if i<N and F21[i].sum()>0: s=F21[i]/F21[i].sum()*f;s=s/s.sum()
    else: s=rv(r,C26)/rv(r,C26).sum()
    seed[i]=tot26[i]*s+1e-3*rv(r,C26)/rv(r,C26).sum()
cons=[]
G=collections.defaultdict(list)
for i in range(NA):
    if tot26[i]>0:G[reg26[i]].append(i)
for r,idx in G.items():
    idx=np.array(idx);v=rv(r,C26);gt=tot26[idx].sum()
    for k in range(K): cons.append((idx,k,gt*v[k]/v.sum()))
alli=np.arange(NA)
for k in range(K): cons.append((alli,k,NAT26[k]))
X,it,err=ipf(seed,tot26,cons,iters=300);print('ipf26',it,err)
from regfix import region_targets
regs=list(G);GI={r:np.array(G[r]) for r in regs};T=region_targets(regs,{r:tot26[GI[r]].sum() for r in regs},{r:rv(r,C26) for r in regs},NAT26)
F26=integerize(X,tot26,[(GI[r],T[r]) for r in regs])
print('national 2026',F26.sum(0).tolist(),NAT26.astype(int).tolist())
for r in ['784','45','793']:
    idx=np.array(G[r]);print(r,F26[idx].sum(0).tolist(),rv(r,C26).astype(int).tolist())
np.save('calib/F26.npy',F26);json.dump({'new':new,'asu':asu,'tot26':tot26.tolist()},open('calib/c26.json','w'))
