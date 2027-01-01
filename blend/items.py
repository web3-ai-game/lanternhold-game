"""物品與貨幣圖標。貨幣是去背小圖，其餘跟技能圖標同一套底色。參數 fast 只算一半取樣"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iconkit import *
def cut(name, sub, al, px=96):
    """去背圖標：深色描邊，縮到 px"""
    a = np.clip(kuwahara(np.clip(sub*1.15, 0, 1), 1), 0, 1); ed = al.copy()
    for t in range(16): ed = np.maximum(ed, np.roll(np.roll(al, int(round(5*math.cos(t*PI/8))), 1), int(round(5*math.sin(t*PI/8))), 0))
    a = a*al+C('140C06')*(1-al); q = np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a, 1e-6), 1/2.4)-.055); im = bpy.data.images.new('e', S, S, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'; im.pixels = np.dstack([np.clip(q, 0, 1), ed]).astype(np.float32).ravel(); im.scale(px, px); im.filepath_raw = os.path.join(UI, name+'.webp'); im.file_format = 'WEBP'; im.save(quality=94); print('EXPORT- icon', name)
# 錢幣：六角燈印，三種金屬
def coin(m, a, b, dk):
    R = lambda y, r, n=28: [V((r*math.cos(2*PI*i/n), y, r*math.sin(2*PI*i/n))) for i in range(n)]; m.loft([R(.12, .90), R(.10, 1.0), R(-.10, 1.0), R(-.15, .93), R(-.15, .82), R(-.09, .78)][::-1], lambda i, j: lin(a if i in (1, 2, 4) else b), 'metal', smooth=False); H = lambda r, y: [V((r*math.sin(PI/3*i), y, r*math.cos(PI/3*i))) for i in range(6)]
    m.poly([V((.80*math.cos(2*PI*i/28), -.09, .80*math.sin(2*PI*i/28))) for i in range(28)], dk, 'metal'); m.loft([H(.56, -.08), H(.54, -.19), H(.40, -.19), H(.36, -.09)], a, 'metal', smooth=False); m.loft([H(.22, -.08), H(.18, -.22), H(.02, -.25)], a, 'metal', smooth=False)
    for i in range(6): t = PI/3*i+PI/6; m.block(frame((.67*math.cos(t), -.12, .67*math.sin(t))), (.09, .07, .09), a, .02)
for n, cols, rim in (('coin_g', ('FFD35A', 'E0A030', 'A8691C'), (1, .7, .3)), ('coin_s', ('E8EEF4', 'B8C2CE', '76828F'), (.6, .8, 1)), ('coin_c', ('EE9A62', 'C26A3A', '7E3C1E'), (1, .5, .3))): sub, al = render([fit(mk(lambda m: coin(m, *cols)), (.10, .0, .28), 1.84)], rim=rim); cut(n, sub, al)
# 物資：釘鐵條的木箱，上面插著捲布、木料與礦石
def supply(m):
    m.block(frame((0, 0, -.30)), (1.5, 1.1, .92), WOOD[1], .05); [m.block(frame((sg*.62, 0, -.30)), (.16, 1.2, 1.02), STEEL3, .03) for sg in (-1, 1)]; [m.block(frame((0, 0, z)), (1.58, 1.18, .12), WOOD[0], .03) for z in (-.74, .14)]; m.block(frame((0, -.60, -.30)), (.34, .10, .40), GOLD, .05); m.block(frame((0, -.66, -.30), 0, 0, PI/4), (.16, .08, .16), BLUE2, .03)
    for i, (x, y, c) in enumerate(((-.50, .1, BLUE), (-.24, .22, 'C9B78E'))): m.tube([(x, y, .1), (x-.12, y, .92+.1*i)], .15, c, 10, cap=(1, 1)); m.tube([(x-.07, y, .60), (x-.08, y, .68)], .17, GOLD, 10)
    for i, (x, y) in enumerate(((.08, .25), (.30, .30), (.20, .05))): m.tube([(x, y, .1), (x+.16, y, 1.0-.1*i)], .10, WOOD[i % 3], 8, cap=(1, 1), smooth=False)
    for i in range(6): x, y, z, r = ((.58, -.1, .30, .24), (.34, -.30, .28, .21), (.60, -.38, .24, .17), (.05, -.34, .27, .17), (.46, -.2, .46, .16), (-.2, -.36, .25, .14))[i]; m.loft([ring((x, y, z+q*r), w*r, w*r, 6, rot=i) for q, w in ((-1, .4), (-.3, 1), (.4, .85), (1, .3))], ('7E8896', '5E8FC8', '98A4B2')[i % 3], smooth=False)
sub, al = render([fit(mk(supply), (.30, 0, .42), 2.0, (0, -.03))], rim=(1, .7, .35)); comp('supply', sub, al, '10182A', '3A5C8A', burst(0, .2, 'FFC870', 12, .16, 1.3, 7)*.35)
