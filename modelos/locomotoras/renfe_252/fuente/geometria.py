"""Forma analitica de la caja y constructor de mallas. Metros, Z arriba, cabina 1 hacia -Y."""
import bpy, numpy as np, math
from mathutils import Vector, Matrix, Quaternion
V = Vector

# ---------- superficie de la caja (interseccion suavizada de planos) ----------
def rmax(a, b, r):
    return np.minimum(np.maximum(a, b), -r) + np.hypot(np.maximum(a + r, 0), np.maximum(b + r, 0))

def halfw(y):
    return 1.5 - np.maximum(0, np.abs(y) - 6.5) * 0.0415

def f(x, y, z):
    x = np.abs(x); yy = -np.abs(y); w = halfw(y)
    side = x - w
    slope = ((x + (1.5 - w)) - 1.492) * .821 + (z - 3.22) * .571
    S = rmax(side, slope, .10)
    by = yy - 1.0e-4 * 1000 * x * x          # testero abombado en planta (15 cm a 1,23 m)
    front = -(by + 9.807) * .899 + (z - 1.988) * .439
    low = -(by + 9.807) * .967 - (z - 1.988) * .256
    F = rmax(front, low, .012)
    B = rmax(F, S, .26)
    cap = 3.809 + (yy + 8.759) * .172 - .185 * x * x
    ramp = 4.075 - (yy + 7.22 + .1 * x * x) * 1.9
    roof = np.maximum(3.79, np.minimum(cap, ramp))
    return rmax(B, (z - roof) * .985, np.where(yy < -7.05, .17, .03))

def bis(fn, lo, hi, n=44):
    lo = np.array(lo, float); hi = np.array(hi, float)
    for _ in range(n):
        m = (lo + hi) / 2; g = fn(m)
        lo = np.where(g < 0, m, lo); hi = np.where(g < 0, hi, m)
    return (lo + hi) / 2

def psurf(o, d, t1, off=0.):
    """punto donde el rayo o+t*d cruza f=off"""
    t = float(bis(lambda t: f(o[0]+t*d[0], o[1]+t*d[1], o[2]+t*d[2]) - off, 0., t1))
    return V((o[0]+t*d[0], o[1]+t*d[1], o[2]+t*d[2]))
def pf(x, z, off=0.): return psurf((x, -8.0 if z > 3.3 else -8.3, z), (0, -1, 0), 3., off)
def ps(y, z, off=0., s=1): return psurf((0, y, z), (s, 0, 0), 2.5, off)
def grad(p):
    e = 1e-4; x, y, z = p
    g = V((float(f(x+e,y,z)-f(x-e,y,z)), float(f(x,y+e,z)-f(x,y-e,z)), float(f(x,y,z+e)-f(x,y,z-e))))
    return g.normalized() if g.length > 0 else V((0,0,1))

def roundpoly(pts, r, seg=4):
    out = []; n = len(pts); rs = r if isinstance(r, (list, tuple)) else [r]*n
    for i in range(n):
        p = V(pts[i]); a = (V(pts[i-1]) - p); b = (V(pts[(i+1) % n]) - p); rr = rs[i]
        if rr <= 0: out.append(tuple(p)); continue
        ang = a.angle(b); d = min(rr / math.tan(ang/2), a.length*.49, b.length*.49)
        p0 = p + a.normalized()*d; p1 = p + b.normalized()*d
        for k in range(seg+1):
            t = k/seg; out.append(tuple((1-t)**2*p0 + 2*t*(1-t)*p + t*t*p1))
    return out
def subdiv(poly, step):
    out = []
    for i in range(len(poly)):
        a = V(poly[i]); b = V(poly[(i+1) % len(poly)]); n = max(1, math.ceil((b-a).length/step))
        out += [tuple(a.lerp(b, k/n)) for k in range(n)]
    return out
def offpoly(poly, d):
    """desplaza un poligono (antihorario => d>0 hacia fuera)"""
    n = len(poly); A = sum(poly[i][0]*poly[(i+1)%n][1]-poly[(i+1)%n][0]*poly[i][1] for i in range(n))
    s = 1 if A > 0 else -1; out = []
    for i in range(n):
        p = V(poly[i]); e0 = (p - V(poly[i-1])); e1 = (V(poly[(i+1)%n]) - p)
        if e0.length < 1e-9: e0 = e1
        if e1.length < 1e-9: e1 = e0
        e0.normalize(); e1.normalize()
        n0 = V((e0.y, -e0.x))*s; n1 = V((e1.y, -e1.x))*s; m = (n0+n1)
        m = m.normalized() if m.length > 1e-6 else n0
        out.append(tuple(p + m*(d/max(.35, m.dot(n0)))))
    return out

# ---------- constructor ----------
class Part:
    def __init__(s): s.v = []; s.f = []; s.c = []; s.M = Matrix(); s.uvq = {}
    def add(s, vs, fs, col, uvs=None):
        b = len(s.v); s.v += [s.M @ V(p) for p in vs]
        for i, q in enumerate(fs):
            if uvs: s.uvq[len(s.f)] = uvs[i]
            s.f.append([b+k for k in q]); s.c.append(col)
    def box(s, a, b, col, bev=.006, R=None):
        """caja entre esquinas a,b con chaflan; R = matriz aplicada alrededor del centro"""
        a = V(a); b = V(b); c = (a+b)/2; h = (b-a)/2; h = V([abs(t) for t in h])
        bev = min(bev, min(h)*.6); R = R or Matrix.Identity(3)
        if bev <= 0:
            vs = [c + R @ V((sx*h.x, sy*h.y, sz*h.z)) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
            s.add(vs, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], col); return
        vs = []; idx = {}
        for sx in (-1,1):
            for sy in (-1,1):
                for sz in (-1,1):
                    for ax in range(3):
                        p = V((sx*h.x, sy*h.y, sz*h.z)); sg = (sx,sy,sz)
                        for k in range(3):
                            if k != ax: p[k] -= sg[k]*bev
                        idx[(sx,sy,sz,ax)] = len(vs); vs.append(c + R @ p)
        fs = []
        for ax in range(3):
            u, w = (ax+1)%3, (ax+2)%3
            for sg in (-1,1):
                q = []
                for (i,j) in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    t = [0,0,0]; t[ax]=sg; t[u]=i; t[w]=j; q.append(idx[(*t,ax)])
                fs.append(q if sg>0 else q[::-1])
        for ax in range(3):          # aristas paralelas a ax
            u, w = (ax+1)%3, (ax+2)%3
            for i in (-1,1):
                for j in (-1,1):
                    def k(e, a2): t=[0,0,0]; t[ax]=e; t[u]=i; t[w]=j; return idx[(*t,a2)]
                    q = [k(-1,u),k(-1,w),k(1,w),k(1,u)]
                    fs.append(q[::-1] if i*j>0 else q)
        for sx in (-1,1):
            for sy in (-1,1):
                for sz in (-1,1):
                    q = [idx[(sx,sy,sz,a2)] for a2 in range(3)]
                    fs.append(q if sx*sy*sz>0 else q[::-1])
        s.add(vs, fs, col)
    def loft(s, rings, col, caps=True, close=True, flip=False):
        n = len(rings[0]); vs = [p for r in rings for p in r]; fs = []
        for i in range(len(rings)-1):
            for j in range(n if close else n-1):
                q = (i*n+j, i*n+(j+1)%n, (i+1)*n+(j+1)%n, (i+1)*n+j); fs.append(q[::-1] if flip else q)
        if caps and close:
            a = list(range(n))[::-1]; b = [(len(rings)-1)*n+j for j in range(n)]
            fs += [a[::-1], b[::-1]] if flip else [a, b]
        s.add(vs, fs, col)
    @staticmethod
    def frame(d):
        d = V(d).normalized(); u = d.cross(V((0,0,1)) if abs(d.z) < .9 else V((1,0,0))).normalized(); return u, d.cross(u)
    def lathe(s, o, d, prof, n, col, caps=True, ph=0):
        """prof: [(radio, distancia a lo largo de d)]"""
        o = V(o); d = V(d).normalized(); u, w = s.frame(d)
        s.loft([[o + d*h + (u*math.cos(ph+2*math.pi*k/n) + w*math.sin(ph+2*math.pi*k/n))*max(r,1e-4) for k in range(n)] for r, h in prof], col, caps)
    def cyl(s, a, b, r, n, col, r2=None, bev=0, ph=0):
        a = V(a); b = V(b); L = (b-a).length; r2 = r if r2 is None else r2
        pr = [(r,0),(r2,L)] if not bev else [(r-bev,0),(r,bev),(r2,L-bev),(r2-bev,L)]
        s.lathe(a, b-a, pr, n, col, ph=ph)
    def tube(s, pts, r, n, col, bend=0, seg=4, closed=False):
        P = [V(p) for p in pts]
        if bend:
            Q = [P[0]]
            for i in range(1, len(P)-1):
                a = P[i-1]-P[i]; b = P[i+1]-P[i]; d = min(bend, a.length*.49, b.length*.49)
                p0 = P[i]+a.normalized()*d; p1 = P[i]+b.normalized()*d
                Q += [(1-t)**2*p0 + 2*t*(1-t)*P[i] + t*t*p1 for t in [k/seg for k in range(seg+1)]]
            P = Q + [P[-1]]
        T = [((P[min(i+1,len(P)-1)]-P[i]).normalized() + (P[i]-P[max(i-1,0)]).normalized()).normalized() for i in range(len(P))]
        u, _ = s.frame(T[0]); rings = []
        for i, p in enumerate(P):
            u = (u - T[i]*u.dot(T[i])).normalized(); w = T[i].cross(u)
            rings.append([p + (u*math.cos(2*math.pi*k/n) + w*math.sin(2*math.pi*k/n))*r for k in range(n)])
        s.loft(rings, col)
    def coil(s, a, b, R, r, turns, col, seg=12, n=6):
        a = V(a); b = V(b); d = b-a; u, w = s.frame(d); N = int(turns*seg)
        s.tube([a + d*(r/d.length + (1-2*r/d.length)*min(1,max(0,(i/N*turns-.6)/(turns-1.2)))) + (u*math.cos(2*math.pi*i/seg)+w*math.sin(2*math.pi*i/seg))*R for i in range(N+1)], r, n, col)
    def prism(s, poly, ax, a, b, col, bev=0):
        """extruye poligono 2D (ejes restantes en orden xyz) a lo largo de ax"""
        A = sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
        if A < 0: poly = poly[::-1]
        a, b = min(a,b), max(a,b)
        def P(p, t): q = list(p); q.insert('xyz'.index(ax), t); return V(q)
        L = [(poly,a),(poly,b)] if not bev else [(offpoly(poly,-bev),a),(poly,a+bev),(poly,b-bev),(offpoly(poly,-bev),b)]
        s.loft([[P(p,t) for p in pl] for pl, t in L], col, flip=(ax=='y'))
    def bolt(s, p, d, r, col, h=None):
        d = V(d).normalized(); s.cyl(V(p)-d*.002, V(p)+d*(h or r*.8), r, 6, col)
    def ring2(s, A, B, col, flip=False):
        """banda entre dos bucles cerrados de igual numero de puntos"""
        n = len(A); s.add(A+B, [((j,(j+1)%n,n+(j+1)%n,n+j)[::-1] if flip else (j,(j+1)%n,n+(j+1)%n,n+j)) for j in range(n)], col)
