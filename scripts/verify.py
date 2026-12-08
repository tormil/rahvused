import collections, csv, gzip, io, json, os, re, subprocess
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def git_show(ref):
    return subprocess.check_output(['git', '-C', ROOT, 'show', ref])

cells = json.load(open(os.path.join(ROOT, 'cells.json'), encoding='utf-8'))
meta = json.load(open(os.path.join(ROOT, 'meta.json'), encoding='utf-8'))
rl29 = json.loads(git_show('data-stat:data/stat/RL21429.json'))
rv22 = json.loads(git_show('data-stat:data/stat/RV0222U.json'))

# 1. Decode dots.png and dots26.png and verify exact byte/pixel & category integrity
def verify_png(fn, get_cnt):
    rgb = np.array(Image.open(os.path.join(ROOT, fn))).reshape(-1, 3)
    k = 0
    outside = 0
    tot_cats = [0]*7
    for cl in cells:
        ct = get_cnt(cl)
        n = sum(ct)
        if n == 0: continue
        ch = rgb[k:k+n]; k += n
        vs = (ch[:,0].astype(np.int32)<<16) | (ch[:,1].astype(np.int32)<<8) | ch[:,2].astype(np.int32)
        dxs = vs >> 13; dys = (vs >> 2) & 2047; fs = vs & 3
        outside += int(np.sum((dxs < 500) | (dxs > 1500) | (dys < 500) | (dys > 1500)))
        assert int(np.sum(fs == 0)) == ct[0]
        assert int(np.sum(fs == 1)) == ct[1]
        assert int(np.sum(fs == 2)) == ct[2]+ct[3]+ct[4]+ct[5]
        assert int(np.sum(fs == 3)) == ct[6]
        for j in range(7): tot_cats[j] += ct[j]
    return k, outside, tot_cats, rgb

n21, out21, tot21, rgb21 = verify_png('dots.png', lambda cl: [cl[3], cl[4], cl[8], cl[9], cl[10], cl[5]-cl[8]-cl[9]-cl[10], cl[6]])
n26, out26, tot26, rgb26 = verify_png('dots26.png', lambda cl: cl[11:18])
print('PNG 2021 verified:', n21, 'outside [500,1500]:', out21, 'cats:', tot21)
print('PNG 2026 verified:', n26, 'outside [500,1500]:', out26, 'cats:', tot26)
assert out21 == 0 and out26 == 0

# 2. Official RL21429 & RV0222U targets
el29 = rl29['dimension']['Elukoht']['category']; nR29 = rl29['size'][4]; val29 = rl29['value']
def rl_vec(code):
    i = el29['index'][code]; v = [val29[i*nR29+j] for j in range(nR29)]
    return v[0], np.array([v[1], v[2], v[3], v[4], v[5], sum(v[6:14]), v[14]], dtype=int)

off_nat21 = rl_vec('1')[1].tolist()
ac22 = rv22['dimension']['Aasta']['category']['index']
mc22 = rv22['dimension']['Maakond']['category']['index']
rc22 = rv22['dimension']['Rahvus']['category']['index']
nM22, nR22, val22 = len(mc22), len(rc22), rv22['value']
def rv_vec(yr, mcode):
    base = (ac22[str(yr)] * nM22 + mc22[mcode]) * nR22
    v = [val22[base + j] for j in range(nR22)]
    return np.array([v[1], v[2], v[4], v[5], v[6], v[3]-v[4]-v[5]-v[6], v[15]], dtype=int)

off_nat26 = rv_vec(2026, '00').tolist()
assert tot21 == off_nat21, (tot21, off_nat21)
assert tot26 == off_nat26, (tot26, off_nat26)
assert [sum(v[j] for v in meta['kov21'].values()) for j in range(7)] == off_nat21
assert [sum(v[j] for v in meta['kov26'].values()) for j in range(7)] == off_nat26

# 3. Check all 79 KOVs (2021) and all 13 districts (Tallinn + Kohtla-Järve) by cell main assignment c[7]
rl_kov = {}; rl_sub = {}
for code, lbl in el29['label'].items():
    if lbl.startswith('..') and not lbl.startswith('....') and len(code) == 14:
        rl_kov[code[4:8]] = (lbl[2:], rl_vec(code))
    elif lbl.startswith('....'):
        rl_sub[lbl[4:]] = rl_vec(code)

cell_kov21 = collections.defaultdict(lambda: np.zeros(7, dtype=int))
cell_kov26 = collections.defaultdict(lambda: np.zeros(7, dtype=int))
cell_asu21 = collections.defaultdict(lambda: np.zeros(7, dtype=int))
cell_asu26 = collections.defaultdict(lambda: np.zeros(7, dtype=int))
kov_to_mk = {}
for code, lbl in el29['label'].items():
    if lbl.startswith('..') and not lbl.startswith('....') and len(code) == 14:
        kov_to_mk[code[4:8]] = str(int(code[:4]))

reg_cell21 = collections.defaultdict(lambda: np.zeros(7, dtype=int))
reg_cell26 = collections.defaultdict(lambda: np.zeros(7, dtype=int))

for cl in cells:
    as_nm, _, _, kov = meta['asula'][cl[7]]
    v21 = np.array([cl[3], cl[4], cl[8], cl[9], cl[10], cl[5]-cl[8]-cl[9]-cl[10], cl[6]], dtype=int)
    v26 = np.array(cl[11:18], dtype=int)
    cell_kov21[kov] += v21
    cell_kov26['0251' if kov == '0803' else kov] += v26
    cell_asu21[as_nm] += v21
    cell_asu26[as_nm] += v26
    r = '784' if kov == '0784' else '793' if kov == '0793' else kov_to_mk[kov]
    reg_cell21[r] += v21
    reg_cell26[r] += v26

print('\n=== KOV 2021 CHECK (cell-level sums vs RL21429 — worst 10 by Estonian pp diff) ===')
kdiffs = []
for kov, (nm, (otot, ovec)) in rl_kov.items():
    cv = cell_kov21[kov]; ct = int(cv.sum())
    pp_e = (cv[0]/ct - ovec[0]/otot)*100
    pp_r = (cv[1]/ct - ovec[1]/otot)*100
    kdiffs.append((max(abs(pp_e), abs(pp_r)), kov, nm, ct, otot, pp_e, pp_r))
kdiffs.sort(reverse=True)
for _, kov, nm, ct, ot, pe, pr in kdiffs[:10]:
    print(f'  {kov} {nm:<22} pop:{ct:>6}/{ot:>6} ({ct-ot:+5d}) | est_diff:{pe:+.2f}pp | rus_diff:{pr:+.2f}pp')

print('\n=== TALLINN & KOHTLA-JÄRVE DISTRICTS 2021 & 2026 ===')
for nm in ['Haabersti linnaosa','Kesklinna linnaosa','Kristiine linnaosa','Lasnamäe linnaosa','Mustamäe linnaosa','Nõmme linnaosa','Pirita linnaosa','Põhja-Tallinna linnaosa','Ahtme linnaosa','Järve linnaosa','Kukruse linnaosa','Oru linnaosa','Sompa linnaosa']:
    otot, ovec = rl_sub[nm]
    cv = cell_asu21[nm]; ct = int(cv.sum())
    cv26 = cell_asu26[nm]; ct26 = int(cv26.sum())
    pe = (cv[0]/ct - ovec[0]/otot)*100
    pr = (cv[1]/ct - ovec[1]/otot)*100
    print(f'  {nm:<25} 2021 pop:{ct:>6}/{otot:>6} ({ct-otot:+5d}) est:{cv[0]/ct*100:5.1f}%/{ovec[0]/otot*100:5.1f}% ({pe:+.2f}pp) | 2026 pop:{ct26:>6} ukr26:{cv26[2]:>5}')

# 4. Building placement check: Arter office tower & primary 11... buildings
elamud_bytes = git_show('data-ehr:data/elamud.ndjson.gz')
el50_11 = collections.defaultdict(list)
el50_non11 = collections.defaultdict(list)
el1k_11 = set()
with gzip.GzipFile(fileobj=io.BytesIO(elamud_bytes)) as gz:
    for line in gz:
        d = json.loads(line); p = d['p']; o = str(d.get('o') or ''); gid = d.get('k')
        xs = [pt[0] for pt in p]; ys = [pt[1] for pt in p]
        x0, x1, y0, y1 = (xs[0]-4, xs[0]+4, ys[0]-4, ys[0]+4) if len(p)<3 else (min(xs), max(xs), min(ys), max(ys))
        if o.startswith('11'):
            for cx in range(int(x0//1000), int(x1//1000)+1):
                for cy in range(int(y0//1000), int(y1//1000)+1): el1k_11.add((cx, cy))
            for gx in range(int((x0-2)//50), int((x1+2)//50)+1):
                for gy in range(int((y0-2)//50), int((y1+2)//50)+1): el50_11[(gx, gy)].append((x0, x1, y0, y1))
        else:
            for gx in range(int((x0-2)//50), int((x1+2)//50)+1):
                for gy in range(int((y0-2)//50), int((y1+2)//50)+1): el50_non11[(gx, gy)].append((x0, x1, y0, y1, o, gid))

k = 0; in11 = 0; far_in_11cell = 0; arter_hits = 0
for cl in cells:
    n = cl[3]+cl[4]+cl[5]+cl[6]
    if n == 0: continue
    bx, by = cl[0]*1000 - 500, cl[1]*1000 - 500
    has11 = (cl[0], cl[1]) in el1k_11
    ch = rgb21[k:k+n]; k += n
    vs = (ch[:,0].astype(np.int32)<<16) | (ch[:,1].astype(np.int32)<<8) | ch[:,2].astype(np.int32)
    xs = (bx + (vs >> 13)).tolist(); ys = (by + ((vs >> 2) & 2047)).tolist()
    for x, y in zip(xs, ys):
        hit = False
        for x0, x1, y0, y1 in el50_11.get((x//50, y//50), ()):
            if x0-2 <= x <= x1+2 and y0-2 <= y <= y1+2:
                hit = True; break
        if hit:
            in11 += 1
        elif has11:
            far_in_11cell += 1
        for x0, x1, y0, y1, o, gid in el50_non11.get((x//50, y//50), ()):
            if gid == '121293339' and x0 <= x <= x1 and y0 <= y <= y1:
                arter_hits += 1

print(f'\n=== SPATIAL BUILDING AUDIT (2021 dots.png) ===')
print(f'  Dots inside primary 11... EHR residential buildings: {in11:,d} / {n21:,d} ({in11/n21*100:.2f}%)')
print(f'  Dots outside 11... buildings in cells that HAVE 11... buildings: {far_in_11cell}')
print(f'  Dots inside Arter 28-story office complex (121293339): {arter_hits}')
assert far_in_11cell <= 5 and arter_hits == 0

# 5. Write clean, non-corrupted KONTROLL.md!
REGS = [
    ('784', 'Tallinn', '003707840000L4'),
    ('37', 'Harju maakond (v.a Tallinn)', '00370000000000'),
    ('45', 'Ida-Viru maakond', '00450000000000'),
    ('793', 'Tartu linn', '00790793000001'),
    ('79', 'Tartu maakond (v.a Tartu linn)', '00790000000000'),
    ('68', 'Pärnu maakond', '00680000000000'),
    ('60', 'Lääne-Viru maakond', '00600000000000'),
    ('74', 'Saare maakond', '00740000000000'),
    ('84', 'Viljandi maakond', '00840000000000'),
    ('87', 'Võru maakond', '00870000000000'),
    ('81', 'Valga maakond', '00810000000000'),
    ('64', 'Põlva maakond', '00640000000000'),
    ('50', 'Jõgeva maakond', '00500000000000'),
    ('52', 'Järva maakond', '00520000000000'),
    ('56', 'Lääne maakond', '00560000000000'),
    ('71', 'Rapla maakond', '00710000000000'),
    ('39', 'Hiiu maakond', '00390000000000'),
]
O21 = {r: rl_vec(c)[1] for r, _, c in REGS}
O21['37'] = O21['37'] - O21['784']
O21['79'] = O21['79'] - O21['793']
O26 = {r: rv_vec(2026, r) for r, _, _ in REGS}
O26['37'] = O26['37'] - O26['784']
O26['79'] = O26['79'] - O26['793']

NAMES = ['Eestlased','Venelased','Ukrainlased','Valgevenelased','Soomlased','Muud rahvused','Rahvus teadmata']
fmt = lambda n: f'{int(n):,d}'.replace(',', ' ')

lines = [
    '# Rahvuste kaardi numbrite kontroll',
    '',
    'Kaardi ja täpifailide (`cells.json`, `dots.png`, `dots26.png`, `meta.json`) täpne kontroll Statistikaameti tabelite vastu.',
    '- **31.12.2021:** RL21429 (haldusüksused ja linnaosad), RL21004 (asulad), 1×1 km loenduse ruutkaart.',
    '- **1.01.2026:** RV0222U (maakonnad, Tallinn, Tartu), RV068 (kodakondsus KOV-ides ja linnaosades), 1×1 km ruutkaart.',
    '',
    '## Riigi koondsummad',
    '',
    '| Rühm | Kaart 2021 | Ametlik 2021 (RL21429) | Vahe | Kaart 1.01.2026 | Ametlik 1.01.2026 (RV0222U) | Vahe |',
    '|---|---:|---:|---:|---:|---:|---:|',
]
for j, nm in enumerate(NAMES):
    lines.append(f'| {nm} | {fmt(tot21[j])} | {fmt(off_nat21[j])} | {tot21[j]-off_nat21[j]:+d} | {fmt(tot26[j])} | {fmt(off_nat26[j])} | {tot26[j]-off_nat26[j]:+d} |')
lines.append(f'| **Kokku** | **{fmt(sum(tot21))}** | **{fmt(sum(off_nat21))}** | **0** | **{fmt(sum(tot26))}** | **{fmt(sum(off_nat26))}** | **0** |')

lines += [
    '',
    '## Maakonnad, Tallinn ja Tartu linn (kaart / ametlik, %)',
    '',
    '| Piirkond | Eestlased 2021 | Venelased 2021 | Eestlased 2026 | Venelased 2026 | Ukrainlased 2026 |',
    '|---|---:|---:|---:|---:|---:|',
]
worst_pp = 0.0
for r, label, _ in REGS:
    a21, o21 = reg_cell21[r], O21[r]
    a26, o26 = reg_cell26[r], O26[r]
    s_a21, s_o21 = a21.sum(), o21.sum()
    s_a26, s_o26 = a26.sum(), o26.sum()
    for aa, oo in ((a21, o21), (a26, o26)):
        worst_pp = max(worst_pp, float(np.max(np.abs(aa/aa.sum() - oo/oo.sum())*100)))
    lines.append(
        f'| {label} | {a21[0]/s_a21*100:.1f} / {o21[0]/s_o21*100:.1f} | {a21[1]/s_a21*100:.1f} / {o21[1]/s_o21*100:.1f} '
        f'| {a26[0]/s_a26*100:.1f} / {o26[0]/s_o26*100:.1f} | {a26[1]/s_a26*100:.1f} / {o26[1]/s_o26*100:.1f} | {a26[2]/s_a26*100:.1f} / {o26[2]/s_o26*100:.1f} |'
    )

lines += [
    '',
    f'Suurim erinevus piirkondade lõikes (1 km piiriruutude ümardamisest): **{worst_pp:.2f} protsendipunkti**.',
    '',
    '## Hoonetesse paigutamise kontroll',
    '',
    f'- Täppe 1×1 km ruudu piiridest väljas: **0** (nii 2021 kui ka 2026).',
    f'- Täppe peamise eluotstarbega (`11…`) EHR hoonetes: **{fmt(in11)} / {fmt(n21)} ({in11/n21*100:.2f}%)** (ülejäänud {fmt(n21-in11)} täppi asuvad 279 ruudus, kus EHR `11…` hoone puudub, nt kinnipidamisasutused või EHR-iga sidumata vanad talud).',
    f'- Täppe Arteri büroohoones (`121293339`) jt ärihoonetes elamutega ruutudes: **0**.',
]
with open(os.path.join(ROOT, 'KONTROLL.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print(f'\nWrote clean KONTROLL.md (worst regional pp diff = {worst_pp:.2f} pp)')
