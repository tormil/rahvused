import json,re,collections
ST='/home/claude/work/stat/data/stat/'
d=json.load(open(ST+'RL21429.json'))
ids=d['id'];size=d['size'];val=d['value']
el=d['dimension']['Elukoht']['category'];rv=d['dimension']['Rahvus']['category']
nE=size[2];nR=size[4]
def get(code):
    i=el['index'][code];return [val[i*nR+j] for j in range(nR)]
lab=el['label']
codes=sorted(el['index'],key=lambda k:el['index'][k])
NAT7=lambda v:[v[1],v[2],v[3],v[4],v[5],sum(v[6:14]),v[14]]  # est,rus,ukr,bel,fin,rest,unk ; v[0]=total
units={}  # unit_id -> dict(kov, kind, name, vec)
kov_sub=collections.defaultdict(list)
for k in codes:
    L=lab[k]
    if L.startswith('....'):
        nm=L[4:]
        units[k]={'name':nm,'vec':NAT7(get(k)),'tot':get(k)[0]}
for k in codes:
    L=lab[k]
    if L.startswith('..') and not L.startswith('....') and len(k)==14:
        kov=k[4:8];units_k=None
        units.setdefault('K'+kov,{'name':L[2:],'vec':NAT7(get(k)),'tot':get(k)[0],'kov':kov})
# attach kov to sub-units by position (sub-units follow their KOV in code order)
curkov=None
for k in codes:
    L=lab[k]
    if L.startswith('..') and not L.startswith('....') and len(k)==14: curkov=k[4:8]
    elif L.startswith('....'): units[k]['kov']=curkov;kov_sub[curkov].append(k)
json.dump({'units':units,'kov_sub':kov_sub},open('/home/claude/work/calib/units.json','w'),ensure_ascii=False)
print(len(units),sum(1 for u in units.values() if u['name'].startswith('..')))
tot=sum(u['tot'] for k,u in units.items() if k.startswith('K'));print('sum KOV',tot)
for kov,subs in list(kov_sub.items())[:6]: print(kov,[units[s]['name'] for s in subs], units['K'+kov]['tot'], sum(units[s]['tot'] for s in subs))
