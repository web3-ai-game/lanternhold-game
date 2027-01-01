"""松枝貼圖：逐根畫針葉與壓雪，存成帶透明的 web/assets/pine.webp。直接跑：python3 blend/needles.py。左半是長枝、右半是短簇（灌木與樹梢用）"""
import math, random, os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
random.seed(5); S = 3; W, H = 512*S, 512*S; im = Image.new('RGBA', (W*2, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sm = Image.new('L', im.size, 0); sd = ImageDraw.Draw(sm); hx = lambda h: tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
G = [hx(c) for c in ('17392F', '235042', '2F6853', '3F8267', '5A9E7C', '86BD98')]; mix = lambda a, b, t: tuple(int(x+(y-x)*t) for x, y in zip(a, b)); SN = (hx('A9C4E2'), hx('F2F7FD'))
def needle(x, y, a, L, w, c, snow=0):
    x2, y2 = x+math.cos(a)*L, y+math.sin(a)*L; n = (-math.sin(a)*w, math.cos(a)*w); d.polygon([(x-n[0], y-n[1]), (x+math.cos(a)*L*.55-n[0]*1.1, y+math.sin(a)*L*.55-n[1]*1.1), (x2, y2), (x+math.cos(a)*L*.55+n[0]*1.1, y+math.sin(a)*L*.55+n[1]*1.1), (x+n[0], y+n[1])], fill=(*c, 255))
def twig(x, y, a, L, lay, snow, dens=1.0, nl=1.0):
    n = int(L/(5.2*S)*dens); px, py = x, y; pts = []
    for i in range(n+1): t = i/n; pts.append((px, py, a, t)); a += random.uniform(-.02, .02); px += math.cos(a)*L/n; py += math.sin(a)*L/n
    d.line([p[:2] for p in pts], fill=(*hx('3A2A20'), 255), width=int(3.2*S))
    for px, py, aa, t in pts:
        for s in (-1, 1):
            for k in range(3): l = (27*S)*(1-.55*t)*random.uniform(.75, 1.15)*nl; b = min(4.99, max(0, lay*3.1+t*1.5+random.uniform(-.5, .6))); c = mix(G[int(b)], G[int(b)+1], b-int(b)); needle(px, py, aa+s*random.uniform(.45, 1.05)*(1-.45*t), l, 2.0*S, c)
        if t > .93: [needle(px, py, aa+random.uniform(-.5, .5), 22*S*nl, 2.0*S, G[4]) for _ in range(4)]
    for px, py, aa, t in pts:      # 壓在枝上的雪：先畫藍影、再畫白面
        if snow and random.random() < snow*(.45+.6*t):
            r = random.uniform(3.5, 8.5)*S*(1-.30*t); [sd.ellipse([px+ox*r-r*k, py+oy*r-r*k*.8, px+ox*r+r*k, py+oy*r+r*k*.8], fill=255) for ox, oy, k in ((0, 0, 1), (random.uniform(-1.4, 1.4), random.uniform(-.9, .9), .65))]
# 長枝：根在下方中央、往上長
for lay in (0, 1, 2):
    cx = W/2; y0 = H-6*S; L = H*.93
    for i in range(15-lay*2):
        t = (i+.6+lay*.3)/15; y = y0-L*t*.93
        for s in (-1, 1): l = W*.50*math.sin(min(1, t*1.25+.30)*math.pi*.60)*(1-.72*t**1.7)*random.uniform(.86, 1.05); twig(cx+random.uniform(-3, 3)*S, y, -math.pi/2+s*(1.12-.42*t+random.uniform(-.09, .09)), l, lay/2, (0, .16, .62)[lay])
    twig(cx, y0, -math.pi/2, L*.97, lay/2, (0, .2, .6)[lay])
# 短簇
for lay in (0, 1, 2):
    for i in range(17): a = i*2.399+lay; q = W*.16*math.sqrt(i/17); x, y = W*1.5+q*math.cos(a), H*.52+q*math.sin(a); twig(x, y, a+random.uniform(-.3, .3), W*random.uniform(.20, .30)*(1-.15*lay), lay/2, (0, .15, .5)[lay], 1.1, 1.05)
# 雪團：糊開再切邊，連成不規則的一片；下緣壓藍影
q = np.asarray(sm.filter(ImageFilter.GaussianBlur(4.5*S))).astype(np.float32)/255; j = np.asarray(Image.fromarray((np.random.default_rng(3).random((H//(5*S)+1, W*2//(5*S)+1))*255).astype(np.uint8)).resize((W*2, H), Image.BICUBIC)).astype(np.float32)/255; q += (j-.5)*.22; m = np.clip((q-.40)*9, 0, 1); lo = np.roll(m, -int(4*S), 0); A = np.asarray(im).astype(np.float32).copy(); shade = np.clip(lo*.75+.25*j+.1, 0, 1)[..., None]; col = np.array(SN[0])*(1-shade)+np.array(SN[1])*shade; A[:, :, :3] = A[:, :, :3]*(1-m[..., None])+col*m[..., None]; A[:, :, 3] = np.maximum(A[:, :, 3], m*255*(q > .42)); im = Image.fromarray(A.clip(0, 255).astype(np.uint8), 'RGBA')
im = im.resize((1024, 512), Image.LANCZOS); a = np.asarray(im).astype(np.float32); al = a[:, :, 3:]/255
# 透明處填上鄰近的綠，縮小時邊緣才不會泛黑
f = np.asarray(im.convert('RGB').filter(ImageFilter.GaussianBlur(9))).astype(np.float32); w = np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(9))).astype(np.float32)[..., None]/255; fill = np.where(w > .02, f/np.maximum(w, .02), np.array(G[2])); rgb = a[:, :, :3]*al+np.clip(fill, 0, 255)*(1-al)
Image.fromarray(np.dstack([rgb, a[:, :, 3]]).clip(0, 255).astype(np.uint8), 'RGBA').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'pine.webp'), quality=90, exact=True)
