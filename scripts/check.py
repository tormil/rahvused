import json,csv,re,collections,numpy as np
cells=json.load(open('site2/cells.json'));m=json.load(open('site2/meta.json'))
g={}
for r in csv.DictReader(open('stat/grid2021_ehak.csv',encoding='utf-8-sig')):
    mm=re.match(r'1kmN(\d+)E(\d+)',r['GRD_INSPIR']);g[(int(mm.group(2)),int(mm.group(1)))]=r
d=json.load(open('stat/data/stat/RL21429.json'));el=d['dimension']['Elukoht']['category'];nR=d['size'][4];val=d['value']
def rl(code):
    i=el['index'][code];v=[val[i*nR+j] for j in range(nR)];return np.array([v[1],v[2],v[3],v[4],v[5],sum(v[6:14]),v[14]],float)
y=m['y2026'];C26=y['comp26']
asreg={}
for c in cells:
    k=(c[0],c[1])
    if k in g: r=g[k];o=r['OKOOD'].zfill(4);asreg[k]='784' if o=='0784' else '793' if o=='0793' else str(int(r['MKOOD']))
# new cells: by asula kov -> nearest; reuse c26.json asu mapping via asula kov
names=y['regName'];acc21=collections.defaultdict(lambda:np.zeros(7));acc26=collections.defaultdict(lambda:np.zeros(7))
xy=np.array([k for k in asreg]);keys=list(asreg)
for c in cells:
    k=(c[0],c[1])
    if k not in asreg: asreg[k]=asreg[keys[int(np.argmin(((xy-np.array(k))**2).sum(1)))]]
    r=asreg[k];v21=np.array([c[3],c[4],c[8],c[9],c[10],c[5]-c[8]-c[9]-c[10],c[6]]);v26=np.array(c[11:18])
    acc21[r]+=v21;acc26[r]+=v26
REG={'37':'00370000000000','39':'00390000000000','45':'00450000000000','50':'00500000000000','52':'00520000000000','56':'00560000000000','60':'00600000000000','64':'00640000000000','68':'00680000000000','71':'00710000000000','74':'00740000000000','79':'00790000000000','81':'00810000000000','84':'00840000000000','87':'00870000000000'}
O21={k:rl(v) for k,v in REG.items()};O21['784']=rl('003707840000L4');O21['793']=rl('00790793000001');O21['37']-=O21['784'];O21['79']-=O21['793']
O26={k:np.array(C26[k],float) for k in REG};O26['784']=np.array(C26['784'],float);O26['793']=np.array(C26['793'],float);O26['37']-=O26['784'];O26['79']-=O26['793']
rows=[];worst=0
for r in ['784','37','45','793','79','68','60','74','84','87','81','64','50','52','56','71','39']:
    for yr,A,O in [(2021,acc21,O21),(2026,acc26,O26)]:
        a=A[r];o=O[r];da=(a[:2]/a.sum()-o[:2]/o.sum())*100;worst=max(worst,abs(da).max())
        rows.append((names[r].replace('..','')+(' (v.a Tallinn)' if r=='37' else ' (v.a Tartu linn)' if r=='79' else ''),yr,a[0]/a.sum()*100,o[0]/o.sum()*100,a[1]/a.sum()*100,o[1]/o.sum()*100))
print('worst pp',worst)
for r in rows: print('%-28s %d  est %.1f/%.1f  rus %.1f/%.1f'%r)
