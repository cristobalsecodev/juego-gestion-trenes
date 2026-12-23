"""Lo que comparten la cisterna RR92 y la tolva TT8, que tambien lo fue: el tanque quebrado, con sus fondos y soldaduras, y la forma de pintarlo.
El tanque se pinta desenrollado: su altura en el atlas es ZU + R*angulo, con el angulo contado desde la horizontal. El resto (atlas, topes, bogie, montaje) viene de renfe_mmc3/fuente/plataforma.py."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi, Matrix; co = pl.co; B = '@sucio'

class Tanque:
    """R radio; L semilargo del cilindro; H fondo de los extremos; z0 altura del eje en el centro y zl en los extremos; ZU altura del eje en el atlas"""
    def __init__(s, R, L, H, z0, zl, ZU): s.R, s.L, s.H, s.z0, s.zl, s.ZU = R, L, H, z0, zl, ZU
    def eje(s, y): return s.z0+(s.zl-s.z0)*min(1, abs(y)/s.L)
    def pto(s, y, a, d=0): r = s.R+d; return V((r*cos(a), y, s.eje(y)+r*sin(a)))              # angulo a desde +X hacia arriba
    def radio(s, y): return s.R if abs(y) <= s.L else s.R*max(0, 1-((abs(y)-s.L)/s.H)**2)**.5
    def volumen(s): return pi*s.R**2*(2*s.L+4/3*s.H)
    def cuerpo(s, P, tex, zona, cortes=(), boca=None):
        """virolas y fondos. cortes: posiciones de las soldaduras; zona: pintura de los fondos; boca=(semilargo, semiancho): abertura en la cumbrera, sin chapa"""
        lv = P.lv; n = (48, 26, 12)[lv]; paso = (.6, 1.4, 99)[lv]; bl, ba = (boca[0], np.arcsin(boca[1]/s.R)) if boca else (0, 0); ys = sorted({-s.L, 0., s.L, bl, -bl, *(cortes if lv < 2 else ())}); Y = [ys[0]]
        for a, b in zip(ys, ys[1:]): k = max(1, round((b-a)/paso)); Y += [a+(b-a)*(i+1)/k for i in range(k)]
        A = [-pi/2+2*pi*i/n for i in range(n+1)]; A = sorted({*(a for a in A if not boca or abs(a-pi/2) > ba+.03 or abs(a-pi/2) < 1e-6), *((pi/2-ba, pi/2+ba) if boca else ())}); n = len(A)-1; vs = [s.pto(y, a) for y in Y for a in A]; fs, uv = [], []; W = n+1
        for j in range(len(Y)-1):
            for i in range(n):
                if boca and abs(Y[j]+Y[j+1]) < 2*bl and abs((A[i]+A[i+1])/2-pi/2) < ba: continue
                q = (j*W+i, (j+1)*W+i, (j+1)*W+i+1, j*W+i+1); sd = 1 if A[i]+A[i+1] < pi else -1; fs.append(q); uv.append([])
                for k in q: a = A[k % W]; t = a if sd > 0 else pi-a; uv[-1].append((*tex.uv_lado(Y[k//W], s.ZU+s.R*t, sd), 0))
        P.ab.add(P.npr); P.add(vs, fs, '#uv', uv)
        m = (7, 4, 2)[lv]
        for e in (1, -1):
            rs = [(s.R*cos(pi/2*i/m), s.H*sin(pi/2*i/m)) for i in range(m)]; vs = [(r*cos(a), e*(s.L+h), s.zl+r*sin(a)) for r, h in rs for a in A[:-1]]+[(0, e*(s.L+s.H), s.zl)]; fs = []
            for i in range(m-1): fs += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
            fs += [((m-1)*n+j, (m-1)*n+(j+1) % n, m*n) for j in range(n)]; fs = fs if e < 0 else [f[::-1] for f in fs]
            P.ab.add(P.npr); P.add(vs, fs, '#uv', [[(*tex.uv_zona(zona, vs[k][0]+3+4*(e > 0), vs[k][2]-s.zl+s.R), 0) for k in f] for f in fs])
    def aro(s, P, y, w, g, a0, a1, col):
        """fleje pegado al tanque entre dos angulos"""
        n = max(3, round(abs(a1-a0)/(2*pi)*(44, 24, 12)[P.lv])); P.loft([[s.pto(y-w/2, a, 0), s.pto(y-w/2, a, g), s.pto(y+w/2, a, g), s.pto(y+w/2, a, 0)] for a in (a0+(a1-a0)*i/n for i in range(n+1))], col)
def relieve(cortes, zmin=1.3):
    """soldaduras de las virolas, para el relieve del atlas, por encima de zmin"""
    def f(r, z):
        h = np.zeros(np.broadcast_shapes(r.shape, z.shape), np.float32)
        for c in cortes: h += 1.6*np.exp(-((r-c)/.009)**2)*(z > zmin)
        return h
    return f
