"""自製筆刷貼圖（可無縫拼接，不取用任何外部圖片）：R 厚塗筆觸明暗、G 木刻排線門檻、B 顏料厚度的浮雕光"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
S = 1024; rng = np.random.default_rng(7)
def noise(fx, fy, seed):     # 週期性平滑雜訊
    g = np.random.default_rng(seed).random((fy, fx)); x = np.arange(S)/S*fx; y = np.arange(S)/S*fy
    xi, yi = x.astype(int), y.astype(int); f = lambda t: t*t*(3-2*t); u, v = f(x-xi)[None], f(y-yi)[:, None]
    a, b, c, d = g[np.ix_(yi % fy, xi % fx)], g[np.ix_(yi % fy, (xi+1) % fx)], g[np.ix_((yi+1) % fy, xi % fx)], g[np.ix_((yi+1) % fy, (xi+1) % fx)]
    return (a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
val = np.full((S, S), .5, np.float32); hgt = np.zeros((S, S), np.float32)
for i in range(2600):
    k = i/2600; L = rng.uniform(150, 330)*(1-.55*k); W = rng.uniform(26, 58)*(1-.5*k); th = rng.normal(0, .16); cx, cy = rng.uniform(0, S, 2); R = int(L/2+W)
    yy, xx = np.mgrid[-R:R+1, -R:R+1].astype(np.float32); bend = rng.uniform(-.0016, .0016); u = xx*math.cos(th)+yy*math.sin(th); v = -xx*math.sin(th)+yy*math.cos(th)+bend*u*u
    n = 32; br = np.interp((v/W+.5)*n, np.arange(n+1), rng.random(n+1)); end = L/2-rng.uniform(0, 1)*0-br*W*.9      # 刷毛拖尾，兩端參差
    m = np.clip((W/2-np.abs(v))/2.2, 0, 1)*np.clip((end-np.abs(u))/3, 0, 1); m *= np.where((u > L*.15) & (br > .72), .25, 1)
    ix = (cx.astype(int)+np.arange(-R, R+1)) % S; iy = (cy.astype(int)+np.arange(-R, R+1)) % S; g = np.ix_(iy, ix)
    t = np.clip(rng.normal(.5, .19), .05, .95); val[g] = val[g]*(1-m*.92)+(t+(br-.5)*.13)*m*.92
    ridge = br*.6+.55*np.clip(1-(W/2-np.abs(v))/4, 0, 1); hgt[g] = hgt[g]*(1-m)+(hgt[g]*.35+ridge)*m
gx = np.roll(hgt, 1, 1)-np.roll(hgt, -1, 1); gy = np.roll(hgt, 1, 0)-np.roll(hgt, -1, 0); emb = np.clip(.5+(gx*.35+gy*.65)*.42, 0, 1)
v = np.arange(S)[:, None]/S*16+(noise(5, 4, 1)-.5)*1.5+(noise(24, 16, 2)-.5)*.35; tri = np.abs(v-np.floor(v)-.5)*2
hat = np.clip(tri*.86+(noise(9, 48, 3)-.5)*.55+(noise(90, 90, 4)-.5)*.16+.07, 0, 1); r = hat.ravel().argsort().argsort().reshape(S, S)/(S*S)   # 等化成均勻分布，門檻才線性
save(np.dstack([val, r, emb]), os.path.join(OUT, 'brush.webp'), srgb=False, q=90); print('EXPORT- brush', val.mean().round(3), emb.std().round(3))
