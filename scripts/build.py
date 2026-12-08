"""Reproducible data builder for Rahvuste paiknemine Eestis (cells.json, meta.json, dots.png, dots26.png).

Run from repo root:
  uv run --with pyshp --with shapely --with pillow python scripts/build.py
"""
import collections, csv, gzip, io, json, math, os, random, re, subprocess, urllib.request, zipfile
import numpy as np
import shapefile
from PIL import Image
from shapely.geometry import Polygon, Point, box, shape
from shapely import STRtree, points, prepared

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, '.cache')
os.makedirs(CACHE, exist_ok=True)

def git_show(ref):
    return subprocess.check_output(['git', '-C', ROOT, 'show', ref])

def post_json(url, payload):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers={'User-Agent': 'rahvused-build/1.0', 'Content-Type': 'application/json'}
    )
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))

def cached_px(fn, url, payload):
    p = os.path.join(CACHE, fn)
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    d = post_json(url, payload)
    json.dump(d, open(p, 'w', encoding='utf-8'))
    return d

def cached_download(fn, url):
    p = os.path.join(CACHE, fn)
    if os.path.exists(p):
        return open(p, 'rb').read()
    b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'rahvused-build/1.0'}), timeout=60).read()
    open(p, 'wb').write(b)
    return b

print('1. Loading official statistical tables...')
rl29 = json.loads(git_show('data-stat:data/stat/RL21429.json'))
rv22 = json.loads(git_show('data-stat:data/stat/RV0222U.json'))
d004 = cached_px(
    'RL21004.json',
    'https://andmed.stat.ee/api/v1/et/stat/rahvaloendus/rel2021/rahvastiku_paiknemine/elukoht-ja-soo-vanusjaotus/RL21004.px',
    {'query': [{'code': 'Elukoht', 'selection': {'filter': 'all', 'values': ['*']}}, {'code': 'Näitaja', 'selection': {'filter': 'item', 'values': ['1', '2', '3']}}], 'response': {'format': 'json-stat2'}}
)
d068 = cached_px(
    'RV068.json',
    'https://andmed.stat.ee/api/v1/et/stat/rahvastik/rahvastikunaitajad-ja-koosseis/rahvaarv-ja-rahvastiku-koosseis/RV068.px',
    {'query': [{'code': 'Aasta', 'selection': {'filter': 'item', 'values': ['2022', '2026']}}, {'code': 'Elukoht', 'selection': {'filter': 'all', 'values': ['*']}}, {'code': 'Kodakondsus', 'selection': {'filter': 'all', 'values': ['*']}}], 'response': {'format': 'json-stat2'}}
)

el29 = rl29['dimension']['Elukoht']['category']; nR29 = rl29['size'][4]; val29 = rl29['value']
def rl29_vec(code):
    i = el29['index'][code]; v = [val29[i*nR29 + j] for j in range(nR29)]
    return v[0], np.array([v[1], v[2], v[3], v[4], v[5], sum(v[6:14]), v[14]], dtype=float)

NAT21_tot, NAT21 = rl29_vec('1')
codes29 = sorted(el29['index'], key=lambda k: el29['index'][k])
kov_units = {}; kov_subs = collections.defaultdict(list); cur_kov = None
for k in codes29:
    L = el29['label'][k]
    if L.startswith('..') and not L.startswith('....') and len(k) == 14:
        cur_kov = k[4:8]; t, v = rl29_vec(k); kov_units[cur_kov] = (k, L[2:], t, v)
    elif L.startswith('....'):
        t, v = rl29_vec(k); kov_subs[cur_kov].append((k, L[4:], t, v))

leaf_units = {}
for kov4, (k, nm, t, v) in kov_units.items():
    if kov4 in kov_subs:
        for sk, snm, st, sv in kov_subs[kov4]:
            leaf_units[sk] = {'kov': kov4, 'name': snm, 'tot': st, 'vec': np.maximum(0.0, sv)}
        if kov4 == '0321':
            rem_t = t - sum(st for _, _, st, _ in kov_subs[kov4])
            rem_v = np.maximum(0.0, v - sum(sv for _, _, _, sv in kov_subs[kov4]))
            if rem_t > 0:
                leaf_units['0321_viiv'] = {'kov': '0321', 'name': 'Viivikonna linnaosa', 'tot': rem_t, 'vec': rem_v}
    else:
        leaf_units['K' + kov4] = {'kov': kov4, 'name': nm, 'tot': t, 'vec': np.maximum(0.0, v)}
assert sum(u['tot'] for u in leaf_units.values()) == int(NAT21_tot)

ac22 = rv22['dimension']['Aasta']['category']['index']
mc22 = rv22['dimension']['Maakond']['category']['index']
rc22 = rv22['dimension']['Rahvus']['category']['index']
nM22, nR22, val22 = len(mc22), len(rc22), rv22['value']
def rv22_vec(yr, mcode):
    base = (ac22[str(yr)] * nM22 + mc22[mcode]) * nR22
    v = [val22[base + j] for j in range(nR22)]
    vec = np.array([v[1], v[2], v[4], v[5], v[6], v[3]-v[4]-v[5]-v[6], v[15]], dtype=float)
    assert int(vec.sum()) == v[0]
    return vec

NAT26 = rv22_vec(2026, '00'); NAT26_tot = int(NAT26.sum())
REG17 = ['37','39','45','50','52','56','60','64','68','71','74','79','81','84','87','784','793']
R26, R22 = {}, {}
for r in REG17:
    v26, v22 = rv22_vec(2026, r), rv22_vec(2022, r)
    if r == '37': v26 -= rv22_vec(2026, '784'); v22 -= rv22_vec(2022, '784')
    elif r == '79': v26 -= rv22_vec(2026, '793'); v22 -= rv22_vec(2022, '793')
    R26[r], R22[r] = v26, v22

def reg_of_kov21(kov4, mk4):
    return '784' if kov4 == '0784' else '793' if kov4 == '0793' else str(int(mk4))

ec68 = d068['dimension']['Elukoht']['category']
kc68 = d068['dimension']['Kodakondsus']['category']
nE68, nK68, v68 = len(ec68['index']), len(kc68['index']), d068['value']
rv68_by_label = {}; cur_kov_lbl68 = None
for code in sorted(ec68['index'], key=lambda k: ec68['index'][k]):
    lbl = ec68['label'][code]; ei = ec68['index'][code]
    t22, t26 = v68[ei*nK68], v68[nE68*nK68 + ei*nK68]
    u22, u26 = v68[ei*nK68 + 5], v68[nE68*nK68 + ei*nK68 + 5]
    if lbl.startswith('..') and not lbl.startswith('....'):
        cur_kov_lbl68 = lbl[2:]; rv68_by_label[('KOV', cur_kov_lbl68)] = (t22, t26, u22, u26)
    elif lbl.startswith('....'):
        rv68_by_label[('SUB', cur_kov_lbl68, lbl[4:])] = (t22, t26, u22, u26)

unit_26_info = {}
for uid, u in leaf_units.items():
    kov4 = u['kov']; kov_nm = kov_units[kov4][1]
    if uid.startswith('K'):
        if kov4 == '0803': unit_26_info[uid] = None
        else:
            t22, t26, u22, u26 = rv68_by_label[('KOV', kov_nm)]
            unit_26_info[uid] = (t26, max(0, (u26 or 0) - (u22 or 0)))
    elif uid == '0321_viiv':
        unit_26_info[uid] = (20, 0)
    else:
        norm_nm = u['name'].replace(' and ', ' ja ')
        rec68 = rv68_by_label.get(('SUB', kov_nm, u['name'])) or rv68_by_label.get(('SUB', kov_nm, norm_nm))
        if not rec68 and ', v.a ' in u['name']:
            cands = [v for (tp, kn, sn), v in rv68_by_label.items() if tp == 'SUB' and kn == kov_nm and ', v.a ' in sn]
            rec68 = cands[0] if cands else rv68_by_label.get(('KOV', kov_nm))
        t22, t26, u22, u26 = rec68 or rv68_by_label.get(('KOV', kov_nm), (None, None, 0, 0))
        unit_26_info[uid] = (t26, max(0, (u26 or 0) - (u22 or 0)))

johvi_rural_uid = [uid for uid, u in leaf_units.items() if u['name'] == 'Jõhvi vald, v.a Jõhvi linn asustusüksusena'][0]

print('2. Loading Maa- ja Ruumiamet EHAK polygons...')
ec4 = d004['dimension']['Elukoht']['category']; v4 = d004['value']
by_ak4, by_kov_name4, kov_nm_to_21 = {}, {}, {}
by_name4 = collections.defaultdict(list)
cur_k21 = cur_knm = None
for code in sorted(ec4['index'], key=lambda k: ec4['index'][k]):
    lbl = ec4['label'][code]; idx = ec4['index'][code]; pop, est = v4[idx*3], v4[idx*3+1]
    if lbl.startswith('..') and not lbl.startswith('....') and len(code) == 14:
        cur_k21, cur_knm = code[4:8], lbl[2:]
        kov_nm_to_21[cur_knm] = (cur_k21, code[:4])
        by_kov_name4[(cur_knm, cur_knm)] = (cur_k21, code[:4], cur_knm, pop, est)
    elif lbl.startswith('....'):
        raw_nm = lbl[4:]; m = re.match(r'^(\d{4})\s+(.+)$', raw_nm)
        ak, nm = (m.group(1), m.group(2)) if m else (code[8:12], raw_nm)
        rec = (cur_k21, code[:4], nm, pop, est)
        by_ak4[ak] = rec; by_kov_name4[(cur_knm, nm)] = rec; by_name4[nm].append(rec)

g21_raw = git_show('data-stat:data/stat/grid2021_ehak.csv').decode('utf-8-sig')
POST21_KOV = {'3440':('0653','0037'), '6674':('0796','0079'), '4875':('0732','0087'), '4565':('0142','0087'), '3262':('0251','0045'), '2975':('0824','0081')}
for r in csv.DictReader(io.StringIO(g21_raw)):
    if r['AKOOD'] == '3262':
        POST21_KOV['3262'] = (r['OKOOD'].zfill(4), r['MKOOD'].zfill(4)); break

shp_bytes = cached_download('asustusyksus_shp.zip', 'https://s3.pilw.io/rp-kemit-kataster/EHAK/asustusyksus_shp.zip')
zf = zipfile.ZipFile(io.BytesIO(shp_bytes))
sf = shapefile.Reader(shp=io.BytesIO(zf.read('asustusyksus.shp')), dbf=io.BytesIO(zf.read('asustusyksus.dbf')), shx=io.BytesIO(zf.read('asustusyksus.shx')), encoding='cp1257')
asu_polys, asu_recs, asu_info21 = [], [], []
for sr in sf.iterShapeRecords():
    g = shape(sr.shape.__geo_interface__)
    if not g.is_valid: g = g.buffer(0)
    asu_polys.append(g); r = sr.record.as_dict(); asu_recs.append(r)
    ak, nm, onm = r['AKOOD'], r['ANIMI'], r['ONIMI']
    if ak in by_ak4: info = by_ak4[ak]
    elif (onm, nm) in by_kov_name4: info = by_kov_name4[(onm, nm)]
    elif onm == 'Jõhvi vald' and ('Toila vald', nm) in by_kov_name4: info = by_kov_name4[('Toila vald', nm)]
    elif len(by_name4.get(nm, [])) == 1: info = by_name4[nm][0]
    elif ak in POST21_KOV: info = (POST21_KOV[ak][0], POST21_KOV[ak][1], nm, None, None)
    else:
        k21, m21 = kov_nm_to_21[onm]
        info = by_kov_name4.get((onm, onm), (k21, m21, nm, None, None))
    asu_info21.append(info)

def leaf_of_asu(ai):
    kov21, _, nm, _, _ = asu_info21[ai]
    if kov21 not in kov_subs: return 'K' + kov21
    for sk, snm, _, _ in kov_subs[kov21]:
        if snm == nm or (snm.endswith(' asustusüksusena') and snm[:-len(' asustusüksusena')] == nm): return sk
    if kov21 == '0321': return '0321_viiv'
    return [sk for sk, snm, _, _ in kov_subs[kov21] if ', v.a ' in snm][0]

asu_uid = [leaf_of_asu(ai) for ai in range(len(asu_recs))]
asu_reg = [reg_of_kov21(asu_info21[ai][0], asu_info21[ai][1]) for ai in range(len(asu_recs))]
asu_tree = STRtree(asu_polys)

print('3. Intersecting EHR residential buildings with 1km cells and EHAK polygons...')
elamud_bytes = git_show('data-ehr:data/elamud.ndjson.gz')
b_polys, b_pts, b_attrs = [], [], []
with gzip.GzipFile(fileobj=io.BytesIO(elamud_bytes)) as gz:
    for line in gz:
        d = json.loads(line); p = d['p']; o = str(d.get('o') or '')
        if len(p) < 3:
            x, y = p[0]; poly = box(x-4, y-4, x+4, y+4); cx_p, cy_p = float(x), float(y)
        else:
            poly = Polygon(p)
            if not poly.is_valid: poly = poly.buffer(0)
            if poly.is_empty or poly.area < 4: x, y = p[0]; poly = box(x-4, y-4, x+4, y+4)
            rp = poly.representative_point(); cx_p, cy_p = rp.x, rp.y
        is11, is_suv = o.startswith('11'), (o == '11103')
        f = max(1, min(d.get('f') or 1, 30)); r = float(d.get('r') or 1.0)
        w_mult = (f * r) if is11 else (min(f, 2) * min(r, 0.25))
        b_polys.append(poly); b_pts.append((cx_p, cy_p)); b_attrs.append((is11, is_suv, w_mult))

q_b, q_a = asu_tree.query(points(np.array(b_pts)), predicate='intersects')
b_ai = [None] * len(b_polys)
for bi, ai in zip(q_b.tolist(), q_a.tolist()): b_ai[bi] = ai
unm = [i for i, v in enumerate(b_ai) if v is None]
if unm:
    for idx_i, ai in zip(unm, asu_tree.nearest(points(np.array([b_pts[i] for i in unm]))).tolist()): b_ai[idx_i] = int(ai)

cell_b11 = collections.defaultdict(lambda: collections.defaultdict(list))
cell_bmix = collections.defaultdict(lambda: collections.defaultdict(list))
for bi, poly in enumerate(b_polys):
    is11, is_suv, w_mult = b_attrs[bi]; ai = b_ai[bi]
    minx, miny, maxx, maxy = poly.bounds
    cx0, cx1, cy0, cy1 = int(minx//1000), int(maxx//1000), int(miny//1000), int(maxy//1000)
    if cx0 == cx1 and cy0 == cy1:
        if is11: cell_b11[(cx0, cy0)][ai].append((poly, poly.area * w_mult, is_suv))
        else:    cell_bmix[(cx0, cy0)][ai].append((poly, poly.area * w_mult))
    else:
        for cx in range(cx0, cx1+1):
            for cy in range(cy0, cy1+1):
                g = poly.intersection(box(cx*1000, cy*1000, cx*1000+1000, cy*1000+1000))
                if not g.is_empty and g.area >= 1.0:
                    if is11: cell_b11[(cx, cy)][ai].append((g, g.area * w_mult, is_suv))
                    else:    cell_bmix[(cx, cy)][ai].append((g, g.area * w_mult))

old_cells_89 = json.loads(git_show('8901366:cells.json'))
old_rgb_89 = np.array(Image.open(io.BytesIO(git_show('8901366:dots.png')))).reshape(-1, 3)
fallback_pts = {}; k89 = 0
for cl in old_cells_89:
    n = cl[3]+cl[4]+cl[5]+cl[6]; key = (cl[0], cl[1])
    if key not in cell_b11 and key not in cell_bmix and n > 0:
        bx, by = cl[0]*1000 - 500, cl[1]*1000 - 500; ch = old_rgb_89[k89:k89+n]
        vs = (ch[:,0].astype(np.int32)<<16) | (ch[:,1].astype(np.int32)<<8) | ch[:,2].astype(np.int32)
        xs = np.clip(bx + (vs >> 13), cl[0]*1000 + 1, cl[0]*1000 + 999)
        ys = np.clip(by + ((vs >> 2) & 2047), cl[1]*1000 + 1, cl[1]*1000 + 999)
        fallback_pts[key] = list(zip(xs.tolist(), ys.tolist()))
    k89 += n

print('4. Loading 2021 and 2026 1km grids and running hierarchical 2D IPF...')
g21_cells = {}
for r in csv.DictReader(io.StringIO(g21_raw)):
    v = int(r['TOTAL2021'])
    if v != 0:
        m = re.match(r'1kmN(\d+)E(\d+)', r['GRD_INSPIR']); g21_cells[(int(m.group(2)), int(m.group(1)))] = v

g26_raw = git_show('data-stat:data/stat/rahvastik_1km_01012026.csv').decode('utf-8-sig')
g26_cells = {}
for r in csv.DictReader(io.StringIO(g26_raw), delimiter=';'):
    v = int(r['RAHVAARV'])
    if v > 0:
        m = re.match(r'1kmN(\d+)E(\d+)', r['GRD_INSPIR']); g26_cells[(int(m.group(2)), int(m.group(1)))] = v

all_keys = sorted(set(g21_cells.keys()) | set(g26_cells.keys())); NC = len(all_keys)
cell_parts, cell_ai_w = [], []
for key in all_keys:
    if key in cell_b11:
        bmap = cell_b11[key]; has_perm = any(not is_suv for lst in bmap.values() for _, _, is_suv in lst)
        parts = {ai: [(g, w * (0.06 if (is_suv and has_perm) else 1.0)) for g, w, is_suv in lst] for ai, lst in bmap.items()}
        cell_parts.append(parts); cell_ai_w.append({ai: sum(x[1] for x in pl) for ai, pl in parts.items()})
    elif key in cell_bmix:
        bmap = cell_bmix[key]
        cell_parts.append(dict(bmap)); cell_ai_w.append({ai: sum(x[1] for x in lst) for ai, lst in bmap.items()})
    elif key in fallback_pts:
        _, q_a = asu_tree.query(points(np.array(fallback_pts[key])), predicate='intersects')
        cnt = collections.Counter(q_a.tolist())
        if not cnt: cnt[int(asu_tree.nearest(Point(key[0]*1000+500, key[1]*1000+500)))] = 1
        cell_parts.append({}); cell_ai_w.append(dict(cnt))
    else:
        cb = box(key[0]*1000, key[1]*1000, key[0]*1000+1000, key[1]*1000+1000)
        aw = {ai: asu_polys[ai].intersection(cb).area for ai in asu_tree.query(cb, predicate='intersects').tolist()}
        aw = {ai: ar for ai, ar in aw.items() if ar > 1.0} or {int(asu_tree.nearest(Point(key[0]*1000+500, key[1]*1000+500))): 1.0}
        cell_parts.append({}); cell_ai_w.append(aw)

raw21 = np.array([g21_cells.get(k, 0) for k in all_keys], dtype=int)
tot21 = np.array([v if v > 0 else (2 if v < 0 else 0) for v in raw21], dtype=int)
mask_m4 = (raw21 < 0); res21 = int(NAT21_tot) - int(tot21.sum())
cell_main_uid = [asu_uid[max(aw.items(), key=lambda x: x[1])[0]] for aw in cell_ai_w]
u_cur = collections.Counter()
for i in range(NC):
    if tot21[i] > 0:
        tw = sum(cell_ai_w[i].values())
        for ai, w in cell_ai_w[i].items(): u_cur[asu_uid[ai]] += tot21[i] * (w / tw)

m4_indices = [i for i in range(NC) if mask_m4[i]]
random.Random(2021).shuffle(m4_indices)
for _ in range(abs(res21)):
    if res21 < 0:
        bi = max(m4_indices, key=lambda i: (u_cur[cell_main_uid[i]] - leaf_units[cell_main_uid[i]]['tot'])/max(10.0, leaf_units[cell_main_uid[i]]['tot']) if tot21[i]==2 else -1e9)
        tot21[bi] = 1; u_cur[cell_main_uid[bi]] -= 1.0
    else:
        bi = min(m4_indices, key=lambda i: (u_cur[cell_main_uid[i]] - leaf_units[cell_main_uid[i]]['tot'])/max(10.0, leaf_units[cell_main_uid[i]]['tot']) if tot21[i]==2 else 1e9)
        tot21[bi] = 3; u_cur[cell_main_uid[bi]] += 1.0
for _ in range(800):
    i_sur = max(m4_indices, key=lambda i: (u_cur[cell_main_uid[i]] - leaf_units[cell_main_uid[i]]['tot']) if tot21[i] > 1 else -1e9)
    i_def = min(m4_indices, key=lambda i: (u_cur[cell_main_uid[i]] - leaf_units[cell_main_uid[i]]['tot']) if tot21[i] < 3 else 1e9)
    if (u_cur[cell_main_uid[i_sur]] - leaf_units[cell_main_uid[i_sur]]['tot']) - (u_cur[cell_main_uid[i_def]] - leaf_units[cell_main_uid[i_def]]['tot']) <= 2.0: break
    tot21[i_sur] -= 1; u_cur[cell_main_uid[i_sur]] -= 1.0; tot21[i_def] += 1; u_cur[cell_main_uid[i_def]] += 1.0

sub_cells, cell_subs = [], [[] for _ in range(NC)]
for i in range(NC):
    tw = sum(cell_ai_w[i].values())
    for ai, w in sorted(cell_ai_w[i].items()):
        cell_subs[i].append(len(sub_cells)); sub_cells.append((i, ai, w / tw))
NS = len(sub_cells)

def split_cell_pops(cell_tot, unit_target_map, uid_of_sub, iters=25):
    p = np.array([cell_tot[i] * ws for (i, ai, ws) in sub_cells], dtype=float)
    u_subs = collections.defaultdict(list)
    for s, (i, _, _) in enumerate(sub_cells):
        if cell_tot[i] > 0: u_subs[uid_of_sub(s)].append(s)
    u_subs = {u: np.array(idx, dtype=int) for u, idx in u_subs.items()}
    for _ in range(iters):
        for u, idx in u_subs.items():
            tgt = unit_target_map.get(u)
            if tgt and p[idx].sum() > 0: p[idx] *= max(0.25, min(4.0, tgt / p[idx].sum()))
        for i in range(NC):
            t = cell_tot[i]
            if not t: continue
            subs = cell_subs[i]
            if len(subs) == 1: p[subs[0]] = float(t)
            else:
                sm = sum(p[s] for s in subs)
                for s in subs: p[s] = (p[s] * t / sm) if sm > 0 else (t * sub_cells[s][2])
    n_sub = np.zeros(NS, dtype=int)
    for i in range(NC):
        t = int(cell_tot[i])
        if not t: continue
        subs = cell_subs[i]
        if len(subs) == 1: n_sub[subs[0]] = t
        else:
            raw = [p[s] for s in subs]; fl = [int(math.floor(v)) for v in raw]; rem = t - sum(fl)
            for k in sorted(range(len(subs)), key=lambda k: -(raw[k]-fl[k]))[:rem]: fl[k] += 1
            for k, s in enumerate(subs): n_sub[s] = fl[k]
    return n_sub

def ipf_2d_exact(seed_mat, row_tots, col_tots, iters=400):
    R, K = seed_mat.shape; rt = np.asarray(row_tots, float); ct = np.asarray(col_tots, float)
    if int(round(rt.sum())) == 0: return np.zeros((R, K), dtype=int)
    M = seed_mat.astype(float).copy(); active = rt > 0
    eps_vec = np.where(ct > 0, ct / max(1.0, ct.sum()), 0.0)
    M[active] += 1e-9 * rt[active, None] * eps_vec[None, :]; M[~active] = 0.0
    for _ in range(iters):
        cs = M.sum(0); m_c = (ct > 0) & (cs > 0); f_c = np.zeros(K); f_c[m_c] = ct[m_c] / cs[m_c]; M *= f_c[None, :]
        rs = M.sum(1); m_r = (rt > 0) & (rs > 0); M[m_r] *= (rt[m_r] / rs[m_r])[:, None]
        if max(np.max(np.abs(M.sum(0) - ct)), np.max(np.abs(M.sum(1) - rt))) < 1e-7: break
    F = np.floor(M).astype(int); rem_mat = M - F
    for i in np.where(active)[0]:
        need = int(round(rt[i])) - int(F[i].sum())
        if need > 0: top = np.argsort(-rem_mat[i])[:need]; F[i, top] += 1; rem_mat[i, top] -= 1.0
    d = np.round(ct).astype(int) - F.sum(0)
    while np.any(d != 0):
        a, b = int(np.argmin(d)), int(np.argmax(d))
        sc = rem_mat[:, b] - rem_mat[:, a]; sc[F[:, a] <= 0] = -1e9; br = int(np.argmax(sc))
        F[br, a] -= 1; F[br, b] += 1; rem_mat[br, a] += 1.0; rem_mat[br, b] -= 1.0; d[a] += 1; d[b] -= 1
    return F

n21_sub = split_cell_pops(tot21, {uid: float(u['tot']) for uid, u in leaf_units.items()}, lambda s: asu_uid[sub_cells[s][1]])
tot26 = np.array([g26_cells.get(k, 0) for k in all_keys], dtype=int)
uid26_group = lambda s: johvi_rural_uid if asu_uid[sub_cells[s][1]] == 'K0803' else asu_uid[sub_cells[s][1]]
n26_sub = split_cell_pops(tot26, {uid: float(info[0]) for uid, info in unit_26_info.items() if info and info[0] is not None}, uid26_group)

uids_list = sorted(leaf_units.keys()); u_idx_map = {u: idx for idx, u in enumerate(uids_list)}
u_subs_list = [[] for _ in uids_list]
for s, (_, ai, _) in enumerate(sub_cells): u_subs_list[u_idx_map[asu_uid[ai]]].append(s)
u_grid_tots21 = np.array([sum(n21_sub[s] for s in subs) for subs in u_subs_list], int)
U_T21 = ipf_2d_exact(np.array([leaf_units[u]['vec']/max(1.0, leaf_units[u]['vec'].sum())*u_grid_tots21[idx] for idx, u in enumerate(uids_list)]), u_grid_tots21, NAT21)

F21_sub = np.zeros((NS, 7), dtype=int)
for idx, u in enumerate(uids_list):
    subs = u_subs_list[idx]; rt = n21_sub[subs]; ct = U_T21[idx]
    if not rt.sum(): continue
    uv = leaf_units[u]['vec']; u_sh = uv / max(1.0, uv.sum())
    ne_sh = uv[1:] / max(1.0, uv[1:].sum()) if uv[1:].sum() > 0 else np.array([1,0,0,0,0,0], float)
    seed_u = np.zeros((len(subs), 7), float)
    for li, s in enumerate(subs):
        if not rt[li]: continue
        _, _, _, pop_a, est_a = asu_info21[sub_cells[s][1]]
        vec = np.r_[min(1.0, max(0.0, float(est_a)/float(pop_a))), (1.0 - min(1.0, max(0.0, float(est_a)/float(pop_a))))*ne_sh] if (pop_a and est_a is not None and pop_a >= 10) else u_sh
        seed_u[li] = rt[li] * (0.999 * vec + 0.001 * u_sh)
    F21_sub[subs] = ipf_2d_exact(seed_u, rt, ct)

reg_subs_list = {r: [] for r in REG17}
for s, (_, ai, _) in enumerate(sub_cells): reg_subs_list[asu_reg[ai]].append(s)
reg_grid_tots26 = np.array([sum(n26_sub[s] for s in reg_subs_list[r]) for r in REG17], int)
REG_T26 = ipf_2d_exact(np.array([R26[r]/max(1.0, R26[r].sum())*reg_grid_tots26[idx] for idx, r in enumerate(REG17)]), reg_grid_tots26, NAT26)

u_pop26_grid = collections.Counter()
for s in range(NS): u_pop26_grid[uid26_group(s)] += n26_sub[s]
u_ukr_add_rate = {uid: min(0.35, float(unit_26_info[johvi_rural_uid if uid=='K0803' else uid][1]) / max(1, u_pop26_grid[johvi_rural_uid if uid=='K0803' else uid])) for uid in leaf_units}

F26_sub = np.zeros((NS, 7), dtype=int)
for idx, r in enumerate(REG17):
    subs = reg_subs_list[r]; rt = n26_sub[subs]; ct = REG_T26[idx]
    if not rt.sum(): continue
    r26_sh = R26[r] / R26[r].sum(); r22_sh = R22[r] / R22[r].sum()
    rel_f = r26_sh / np.maximum(r22_sh, 1e-6); rel_f[2] = 1.0
    seed_r = np.zeros((len(subs), 7), float)
    for li, s in enumerate(subs):
        if not rt[li]: continue
        ai = sub_cells[s][1]; uid = asu_uid[ai]
        if F21_sub[s].sum() > 0: base_sh = F21_sub[s].astype(float) / F21_sub[s].sum()
        else:
            _, _, _, pop_a, est_a = asu_info21[ai]; uv = leaf_units[uid]['vec']; u_sh = uv / max(1.0, uv.sum())
            base_sh = np.r_[min(1.0, max(0.0, float(est_a)/float(pop_a))), (1.0 - min(1.0, max(0.0, float(est_a)/float(pop_a))))*(uv[1:]/uv[1:].sum())] if (pop_a and est_a is not None and pop_a >= 10 and uv[1:].sum() > 0) else u_sh
        ur = u_ukr_add_rate[uid]; adj = base_sh * rel_f
        if adj.sum() > 0: adj = adj / adj.sum() * (1.0 - ur)
        adj[2] += ur
        seed_r[li] = rt[li] * (0.998 * adj + 0.002 * r26_sh)
    F26_sub[subs] = ipf_2d_exact(seed_r, rt, ct)

F21_cell = np.zeros((NC, 7), int); F26_cell = np.zeros((NC, 7), int)
for s, (i, _, _) in enumerate(sub_cells): F21_cell[i] += F21_sub[s]; F26_cell[i] += F26_sub[s]

print('5. Sampling building dots and encoding dots.png, dots26.png, cells.json, meta.json...')
rng = random.Random(20261208)
def make_sub_sampler(i, ai):
    key = all_keys[i]; pl = cell_parts[i].get(ai)
    if pl:
        polys = [p[0] for p in pl]; preps = [prepared.prep(g) for g in polys]; bnds = [g.bounds for g in polys]; reps = [g.representative_point() for g in polys]
        ws = np.array([p[1] for p in pl], float); cum = np.cumsum(ws) / ws.sum()
        def sample_one():
            idx = min(int(np.searchsorted(cum, rng.random())), len(polys)-1); x0, y0, x1, y1 = bnds[idx]; pg = preps[idx]
            for _ in range(60):
                x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
                if pg.contains(Point(x, y)): return int(round(x)), int(round(y))
            return int(round(reps[idx].x)), int(round(reps[idx].y))
        return sample_one
    if key in fallback_pts:
        fpts = fallback_pts[key]
        return lambda: (int(np.clip(round(rng.choice(fpts)[0]+rng.uniform(-2,2)), key[0]*1000+1, key[0]*1000+999)), int(np.clip(round(rng.choice(fpts)[1]+rng.uniform(-2,2)), key[1]*1000+1, key[1]*1000+999)))
    cb = box(key[0]*1000+5, key[1]*1000+5, key[0]*1000+995, key[1]*1000+995); g = asu_polys[ai].intersection(cb)
    if g.is_empty: g = cb
    pg = prepared.prep(g); x0, y0, x1, y1 = g.bounds; rp = g.representative_point()
    def sample_area():
        for _ in range(40):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if pg.contains(Point(x, y)): return int(round(x)), int(round(y))
        return int(round(rp.x)), int(round(rp.y))
    return sample_area

out21, out26 = bytearray(), bytearray()
for i in range(NC):
    E, Nn = all_keys[i]; bx, by = E*1000 - 500, Nn*1000 - 500
    pts21_by_cat, pts26_by_cat = [[] for _ in range(7)], [[] for _ in range(7)]
    for s in cell_subs[i]:
        _, ai, _ = sub_cells[s]; c21, c26 = F21_sub[s], F26_sub[s]; n21, n26 = int(c21.sum()), int(c26.sum())
        if not n21 and not n26: continue
        smp = make_sub_sampler(i, ai); m_pts = [smp() for _ in range(max(n21, n26))]
        p21, p26 = m_pts[:n21], list(m_pts[:n26]); rng.shuffle(p21); rng.shuffle(p26)
        cur = 0
        for cat in range(7):
            cnt = int(c21[cat]); pts21_by_cat[cat].extend(p21[cur:cur+cnt]); cur += cnt
        cur = 0
        for cat in range(7):
            cnt = int(c26[cat]); pts26_by_cat[cat].extend(p26[cur:cur+cnt]); cur += cnt
    for out_buf, by_cat in ((out21, pts21_by_cat), (out26, pts26_by_cat)):
        for cat in (2, 3, 4, 5):
            if len(by_cat[cat]) > 1: rng.shuffle(by_cat[cat])
        f2_queue = by_cat[2] + by_cat[3] + by_cat[4] + by_cat[5]
        slots = [0]*len(by_cat[0]) + [1]*len(by_cat[1]) + [3]*len(by_cat[6]) + [2]*len(f2_queue)
        if not slots: continue
        rng.shuffle(slots); i0 = i1 = i2 = i3 = 0
        for code2 in slots:
            if code2 == 0:   x, y = by_cat[0][i0]; i0 += 1
            elif code2 == 1: x, y = by_cat[1][i1]; i1 += 1
            elif code2 == 2: x, y = f2_queue[i2];  i2 += 1
            else:            x, y = by_cat[6][i3]; i3 += 1
            v = (min(1500, max(500, x - bx)) << 13) | (min(1500, max(500, y - by)) << 2) | code2
            out_buf.extend(((v >> 16) & 255, (v >> 8) & 255, v & 255))

for buf, fn in ((out21, 'dots.png'), (out26, 'dots26.png')):
    W = 1200; H = -(-len(buf) // (W * 3))
    Image.frombytes('RGB', (W, H), bytes(buf) + bytes(W * H * 3 - len(buf))).save(os.path.join(ROOT, fn), optimize=True)

cell_c7 = [sub_cells[max(cell_subs[i], key=lambda s: (F21_sub[s].sum() + F26_sub[s].sum(), sub_cells[s][2]))][1] for i in range(NC)]
cells_out = [[int(all_keys[i][0]), int(all_keys[i][1]), int(raw21[i]), int(F21_cell[i,0]), int(F21_cell[i,1]), int(F21_cell[i,2:6].sum()), int(F21_cell[i,6]), int(cell_c7[i]), int(F21_cell[i,2]), int(F21_cell[i,3]), int(F21_cell[i,4]), *[int(v) for v in F26_cell[i]]] for i in range(NC)]
json.dump(cells_out, open(os.path.join(ROOT, 'cells.json'), 'w', encoding='utf-8'), separators=(',', ':'))

kov_keys_sorted = sorted(kov_units.keys())
k_rt = np.array([kov_units[k][2] for k in kov_keys_sorted], float)
K_T21 = ipf_2d_exact(np.array([np.maximum(0.0, kov_units[k][3])/max(1.0, kov_units[k][3].sum())*kov_units[k][2] for k in kov_keys_sorted]), k_rt, NAT21)
kov_tot26 = collections.defaultdict(lambda: [0]*7)
for s, (_, ai, _) in enumerate(sub_cells):
    k = '0251' if asu_info21[ai][0] == '0803' else asu_info21[ai][0]
    for j in range(7): kov_tot26[k][j] += int(F26_sub[s, j])

json.dump({
    'kov': {k: kov_units[k][1] for k in kov_keys_sorted},
    'asula': [[asu_recs[ai]['ANIMI'], asu_info21[ai][3], asu_info21[ai][4], asu_info21[ai][0]] for ai in range(len(asu_recs))],
    'kov21': {kov_keys_sorted[idx]: K_T21[idx].tolist() for idx in range(len(kov_keys_sorted))},
    'kov26': dict(kov_tot26),
}, open(os.path.join(ROOT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('Done!')
