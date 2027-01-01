"""把 grok.py 跑出來的拼圖切成單張 webp。用法：python3 tools/cut.py 來源資料夾 [只切哪張…]
每格先去掉黑色隔線，再裁成目標比例；缺的邊用最外圈的顏色補，不切到主體。"""
import sys
from pathlib import Path
from PIL import Image
import numpy as np
SRC, ONLY, OUT = Path(sys.argv[1]), sys.argv[2:], Path(__file__).parent.parent / 'web/assets/ui'
FOLK = lambda s: ['w_' + k for k in s.split()]
JOBS = {
    'folk1': (3, 3, (224, 224), FOLK('bram tilda osric wenna dunn pell garrick joss ivo')),
    'folk2': (3, 3, (224, 224), FOLK('hale sable corvin ysolde thane mirela ulf aurelia noct')),
    'folk3': (3, 2, (224, 224), FOLK('edda rook v_fur v_gem v_herb v_lost')),
    'build': (4, 4, (224, 224), ['b_' + k for k in 'barracks stable lumber inn trade store smelter eng alch ench scribe hall mine herb fish plan'.split()]),
    'threat': (5, 4, (112, 112), [*('t_' + k for k in 'ambush frost armor swarm curse trap beast dark'.split()), *('c_' + k for k in 'ambush frost armor swarm curse trap beast dark'.split()), 'r_lucky', 'r_swift', 'r_mentor', 'r_hardy']),
    'quest': (4, 4, (560, 315), ['q_' + k for k in 'wall wagon wolves tower rats shaft grave bandit bridge sled rune troll ship border field tree'.split()]),
    'abil': (4, 3, (160, 160), 'mount charge smash bash quake whirl shout taunt wall _ recall _'.split()),
    'item1': (5, 5, (144, 144), 'potion ore_iron coal ore_silver gem frostleaf emberroot snowbell mistcap silverfin icepike lanternfish boot idol iron_bar silver_bar steel blast rocket rig glider swift oil dye_red dye_green'.split()),
    'item2': (5, 5, (144, 144), 'dye_blue dust ench_pick ench_hoof ench_flame ink parchment seekmap glyph_charge glyph_recall timber shingle supply coins p_mine p_herb p_fish p_eng p_alch p_ench p_scribe bag boots chest_open chest'.split()),
    'decor': (8, 5, (144, 144), ['d_' + k for k in 'lamp lamp2 barrels waterbarrel crates crateapple sacks hay woodpile planks cart carthay stallfood stallarms well campfire flagpole rack dummy target table bench brazier hedge planter snowman tent tentred anvil signpost herostone deerstone fountain garland archway obelisk trophy wolfrug icestag shingle'.split()]),
}
def trim(a):
    """由外往內去掉近黑的整行整列，最多一成"""
    h, w = a.shape[:2]; g = a.max(axis=2); y0 = x0 = 0; y1, x1 = h, w; dark = lambda v: np.percentile(v, 90) < 16
    while y0 < h * .1 and dark(g[y0]): y0 += 1
    while h - y1 < h * .1 and dark(g[y1 - 1]): y1 -= 1
    while x0 < w * .1 and dark(g[:, x0]): x0 += 1
    while w - x1 < w * .1 and dark(g[:, x1 - 1]): x1 -= 1
    return a[y0 + 3:y1 - 3, x0 + 3:x1 - 3]
def lines(g, n):
    """隔線：六成以上像素全黑的那幾條，取離等分點最近的一組的中間"""
    v = np.percentile(g, 60, axis=1); L = len(v); d = np.flatnonzero(v < 4); run = [r for r in np.split(d, np.flatnonzero(np.diff(d) > 1) + 1) if len(r)]; o = [0]
    for i in range(1, n): m = L * i / n; c = min((float(r.mean()) for r in run), key=lambda x: abs(x - m), default=m); o.append(round(c if abs(c - m) < L / n * .22 else m))
    return o + [L]
def shape(a, size, pad):
    h, w = a.shape[:2]; r = size[0] / size[1]
    if pad:
        if w / h > r: n = round(w / r) - h; a = np.pad(a, ((n // 2, n - n // 2), (0, 0), (0, 0)), mode='edge')
        else: n = round(h * r) - w; a = np.pad(a, ((0, 0), (n // 2, n - n // 2), (0, 0)), mode='edge')
    elif w / h > r: n = round(h * r); s = (w - n) // 2; a = a[:, s:s + n]
    else: n = round(w / r); s = (h - n) // 3; a = a[s:s + n]
    return Image.fromarray(a).resize(size, Image.LANCZOS)
tot = 0
for f, (c, r, size, names) in JOBS.items():
    if ONLY and f not in ONLY: continue
    A = np.array(Image.open(SRC / f'{f}.jpg').convert('RGB')); H, W = A.shape[:2]; assert len(names) == c * r, f; g = A.astype(float).mean(axis=2); X, Y = lines(g.T, c), lines(g, r)
    for i, n in enumerate(names):
        if n == '_': continue
        x, y = i % c, i // c; im = shape(trim(A[Y[y]:Y[y + 1], X[x]:X[x + 1]]), size, f == 'decor'); p = OUT / f'{n}.webp'; im.save(p, quality=86 if size[0] < 300 else 80, method=6); tot += p.stat().st_size
if not ONLY or 'chart' in ONLY: p = OUT / 'chart.webp'; Image.open(SRC / 'chart.jpg').convert('RGB').resize((1248, 832), Image.LANCZOS).save(p, quality=82, method=6); tot += p.stat().st_size
print(f'共 {tot / 1e6:.2f} MB')
