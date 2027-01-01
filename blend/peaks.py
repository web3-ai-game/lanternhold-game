"""遠景：環繞谷地的雪山與外圍雪原"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
reset(); f = Mesh('peaks'); na, nr = 220, 40
def H(x, y):
    r = math.hypot(x, y); a = math.atan2(x, y); p = V((x*.0085, y*.0085, 1.7)); rd = 0; amp = 1; q = p
    for o in range(4): v = 1-abs(N.noise(q)); rd += amp*v**2.4; amp *= .48; q = q*2.07+V((3.1, 1.7, .4))
    ss = lambda A, B, v: (lambda t: t*t*(3-2*t))(min(1, max(0, (v-A)/(B-A)))); open_ = .62+.38*math.sin(a*1.5+.9); return ss(95, 330, r)*(8+rd*74*open_)-ss(200, 420, r)*0+G(x, y)*(1-ss(30, 50, r))+ss(34, 70, r)*N.noise(V((x*.03, y*.03, 5)))*2.5-.35*(1-ss(25, 30, r))-.12
R = [30*(560/30)**(j/nr) for j in range(nr+1)]; ids = f.pts([(R[j]*math.sin(2*PI*i/na), R[j]*math.cos(2*PI*i/na), H(R[j]*math.sin(2*PI*i/na), R[j]*math.cos(2*PI*i/na))) for i in range(na) for j in range(nr+1)])
for i in range(na):
    for j in range(nr):
        q = [ids+i*(nr+1)+j, ids+i*(nr+1)+j+1, ids+((i+1) % na)*(nr+1)+j+1, ids+((i+1) % na)*(nr+1)+j]
        for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            t = t[::-1]; a, b, c = (V(f.v[k]) for k in t); n = (b-a).cross(c-a).normalized(); z = (a+b+c).z/3; s = n.z+.18*N.noise(a*.02)+(.12 if z > 70 else 0); col = tint(SNOW, .03) if s > .74 else tint('AFC3D8', .05) if s > .60 else tint('74859B', .07) if s > .42 else tint('55657D', .08)
            f.face(list(t), col, [((lambda t: (t*r_/22, (r_+p.z*1.4)/22))(math.atan2(p.x, p.y)*1.0+(2*PI if i > na//2-2 and math.atan2(p.x, p.y) < 0 else 0))) for p in (a, b, c) for r_ in (R[j],)], 0, 'main', True)
out([f.done()], 'peaks')
