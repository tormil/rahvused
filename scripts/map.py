import json,collections
U=json.load(open('calib/units.json'));units=U['units'];kov_sub=U['kov_sub']
m=json.load(open('site2/meta.json'));raw=json.load(open('data/raw.json'))
cells=raw['cells']
def unit_of_asula(a):
    nm,pop,est,kov=a
    subs=kov_sub.get(kov)
    if not subs: return 'K'+kov
    for s in subs:
        n=units[s]['name']
        if n.endswith(' asustusüksusena') and n[:-len(' asustusüksusena')]==nm: return s
        if n==nm: return s
    rest=[s for s in subs if ', v.a ' in units[s]['name']]
    if rest: return rest[0]
    return None
au=[unit_of_asula(a) for a in m['asula']]
bad=[(m['asula'][i][0],m['asula'][i][3]) for i,u in enumerate(au) if u is None]
print('unmapped asula',len(bad),bad[:20])
missingK=set(a[3] for a in m['asula'] if 'K'+a[3] not in units);print('missing KOV',missingK)
cu=collections.Counter(au[c[7]] for c in cells)
# feasibility of -4 cells
known=collections.Counter();n4=collections.Counter()
for c in cells:
    u=au[c[7]]
    if c[2]<0:n4[u]+=1
    else: known[u]+=c[2]
fin=[k for k in units if not (k.startswith('K') and kov_sub.get(units[k]['kov'])) ]
out=[]
for u in fin:
    R=units[u]['tot']-known[u];n=n4[u]
    if not(n<=R<=3*n): out.append((units[u]['name'],units[u]['tot'],known[u],n,R))
print('units',len(fin),'infeasible',len(out));print(out[:30])
json.dump(au,open('calib/asula_unit.json','w'))
