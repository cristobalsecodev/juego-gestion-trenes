"""Tolva de cereales Renfe TT8 (Uagps), hecha en 1986 con cisternas RR: geometria en tres niveles de detalle. El tanque es el de renfe_rr92/fuente/cisterna.py; lo comun con las plataformas, de renfe_mmc3/fuente/plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_rr92/fuente'))
import cisterna as ci; from cisterna import pl, V, sin, cos, pi, Matrix, B; from mathutils import noise; co = pl.co; tx = co.cargar('texturas_tt8', AQUI+'/texturas.py'); tex = tx.tex; VE = tex.Z['verde']; R = '@rojo'
tt5 = co.cargar('modelo_tt5b', co.RAIZ+'/vagones/renfe_tt5/fuente/modelo.py'); tt5.SAL = SAL
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, BOCA_L, BOCA_A, DESC_Z = 15.74, 9.50, 4.22, 12.0, .50, .70
# ---- medidas tomadas del plano de la ficha (ver README)
YB, YT, W = PIVOTES/2, 7.17, 1.25; ZL, ZT, ZF = .95, 1.20, 1.60                                # larguero: canto bajo y alto; borde del faldon
T = ci.Tanque(1.47, 7.12, .57, 2.67, 2.67, tx.ZU); Zt = lambda x: T.z0+(T.R**2-x*x)**.5          # altura del tanque en x
# perfil del fondo: tres lomos a dos aguas entre las bocas; (y, z), simetrico
FON = [(0, 2.38), (1.90, .80), (2.78, .80), (4.76, 2.50), (6.60, .80), (7.09, .80)]
BOCAS = ((1.90, 2.78, .44), (6.60, 7.09, .48))                                                   # desde, hasta y ancho de cada boca, en medio vagon: dos centrales y dos extremas
def fondo(y): return float(np.interp(abs(y), [q[0] for q in FON], [q[1] for q in FON]))
def ancho(z):
    """semiancho interior a la altura z"""
    h = max(0, (T.R-.01)**2-(z-T.z0)**2)**.5; return max(h, .20) if z < 1.6 else h
def verde(P, n):
    for i in range(n, len(P.f)): q = [P.v[k] for k in P.f[i]]; m = (q[1]-q[0]).cross(q[2]-q[0]); k = max(range(3), key=lambda a: abs(m[a])); r = [a for a in (1, 0, 2) if a != k]; P.uvq[i] = [tex.uv_zona(VE, v[r[0]]+8, v[r[1]]+1.6) for v in q]; P.c[i] = '#uv'
BIS = (-BOCA_A/2-.07, 0, 4.165)                                                                  # eje de la tapa
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; L = BOCA_L/2; ra = BOCA_A/2
    T.cuerpo(P, tex, VE, tx.CORTES, (L, ra))
    # interior: camisa, lomos y embocadura de la boca de carga
    vs, fs = [], []; n = (24, 14, 8)[P.lv]; an = np.arcsin(ra/T.R); A = [pi/2-an-(2*pi-2*an)*i/n for i in range(n+1)]; r = T.R-.01; Y = [-T.L, -L, L, T.L]
    P.ab.add(P.npr); P.add([(r*cos(a), y, T.z0+r*sin(a)) for y in Y for a in A], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(3) for i in range(n)], '@int')
    for e in (1, -1):
        q = [(r*cos(2*pi*i/n), e*T.L, T.z0+r*sin(2*pi*i/n)) for i in range(n)]; P.ab.add(P.npr); P.add(q, [tuple(range(n)) if e > 0 else tuple(range(n))[::-1]], '@int')          # fondo
        for (y0, z0), (y1, z1) in zip(FON, FON[1:]):
            if z0 == z1: continue
            m = (4, 2, 1)[P.lv]; za, zb = max(z0, z1), 1.22; ya, yb = (y0, y1) if z0 > z1 else (y1, y0); zs = [za+(zb-za)*k/m for k in range(m+1)]; ys = [ya+(yb-ya)*(za-z)/(za-.80) for z in zs]
            for k in range(m): P.chapa(*[(s*ancho(z), e*y, z) for s, y, z in ((-1, ys[k], zs[k]), (1, ys[k], zs[k]), (1, ys[k+1], zs[k+1]), (-1, ys[k+1], zs[k+1]))], 1, 1, '@int', (0, e*(yb-ya), 1.2))
        for a, b, w in BOCAS:                                                                    # embudos por fuera, con su compuerta corredera
            k = .60; a1, b1 = (a-k, b+k) if b < 5 else (a-k, b+.02); w /= 2; P.loft([[(s*x, e*y, z) for s, y in ((-1, p), (1, p), (1, q), (-1, q))] for p, q, x, z in ((a1, b1, w+.10, 1.34), (a, b, w, DESC_Z+.06))], R); [P.box((s*w, e*(a-.04) if e > 0 else e*(b+.04), DESC_Z-.03), (s*(w+.05), e*(b+.04) if e > 0 else e*(a-.04), DESC_Z+.07), B, 0) for s in (1, -1)]
            P.box((-w, min(e*a, e*b)-.04, DESC_Z-.01), (w, max(e*a, e*b)+.04, DESC_Z+.05), 'hierro', 0)
            if d2:
                y = e*(a+b)/2; [P.box((s*(w+.05), y-.03, DESC_Z), (s*1.08, y+.03, DESC_Z+.05), B, .003) for s in (1, -1)]
                for s in (1, -1): P.cyl((s*1.06, y, DESC_Z+.025), (s*1.20, y, DESC_Z+.025), .05, 10, B); P.viga((s*1.21, y, DESC_Z+.03), (s*1.21, y+.17, DESC_Z+.10), .035, .012, (s, 0, 0), 'amarillo', .003); P.cyl((s*1.20, y+.17, DESC_Z+.10), (s*1.29, y+.17, DESC_Z+.10), .014, 7, 'hierro')          # manivelas
                    
    m = len(P.f)
    for s in (1, -1): P.box((s*ra, -L-.03, Zt(ra)-.04), (s*(ra+.04), L+.03, 4.165), R, 0)
    for e in (1, -1): P.box((-ra-.04, min(e*L, e*(L+.04)), Zt(ra)-.04), (ra+.04, max(e*L, e*(L+.04)), 4.165), R, 0)
    for y in np.linspace(-L+1.5, L-1.5, 6) if d2 else (): P.box((-ra, y-.02, 4.03), (ra, y+.02, 4.07), '@int', 0)
    for s in (1, -1):                                                                            # faldon que abraza el tanque, larguero y cartelas
        X = (s, 0, 0); y0, y1 = 6.55, 6.85; P.chapa((s*W, -YT+.06, ZL), (s*W, YT-.06, ZL), (s*W, YT-.06, ZT), (s*W, -YT+.06, ZT), 14 if d1 else 6, 1, '@lado', X); P.box((s*(W-.014), -YT+.06, ZL), (s*(W-.001), YT-.06, ZT), R, 0)
        xf = (T.R**2-(ZF-T.z0)**2)**.5+.01; P.chapa((s*W, -y1, ZT), (s*W, y1, ZT), (s*xf, y0, ZF), (s*xf, -y0, ZF), 12 if d1 else 5, 1, '@lado', (s, 0, .4)); P.chapa((s*(W-.012), -y1, ZT), (s*(W-.012), y1, ZT), (s*(xf-.012), y0, ZF), (s*(xf-.012), -y0, ZF), 1, 1, B, (-s, 0, -.4))
        for z in (ZL, ZT-.014): P.box((s*(W-.10), -YT+.06, z), (s*(W+.03), YT-.06, z+.014), R, .003 if d1 else 0)
        for y in (.9, 3.4, 5.9) if d2 else ():
            for e in (1, -1): P.prism([(s*.55, ZT), (s*(W-.02), ZT), (s*(xf-.02), ZF-.02), (s*.55, Zt(.55)-2*(Zt(.55)-T.z0)-.0)], 'y', e*y-.006, e*y+.006, B)
def tapa(P):
    """tapa de tubo aplastado, cerrada, con su bisagra y sus cierres"""
    L = BOCA_L/2+.07; x = BOCA_A/2+.055; q = [(-x, 4.165), (-x, 4.182), (-.18, 4.21), (0, 4.22), (.18, 4.21), (x, 4.182), (x, 4.12), (x-.012, 4.12), (x-.012, 4.17)] if P.lv < 2 else [(-x, 4.165), (-x, 4.182), (0, 4.22), (x, 4.182), (x, 4.14)]; n = len(P.f); P.prism(q, 'y', -L, L, R, 0); verde(P, n)
    if P.lv == 2: return
    for y in np.linspace(-L+.10, L-.10, 13):
        P.viga((-x, y, 4.180), (0, y, 4.216), .06, .012, (0, 0, 1), R, 0); P.viga((0, y, 4.216), (x+.004, y, 4.180), .06, .012, (0, 0, 1), R, 0); P.box((x-.002, y-.025, 4.10), (x+.018, y+.025, 4.185), 'hierro', 0)
        if P.lv == 0: P.cyl((BIS[0], y-.06, BIS[2]), (BIS[0], y+.06, BIS[2]), .018, 7, 'hierro')
def detalles(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0
    for M in (Matrix(), pl.ROT):
        P.M = M; pl.topes(P, -YT, -TOPES/2, 1.05, 'redondo'); pl.enganche(P, -YT, 1.0); pl.estribo(P, W+.05, -YT+.12, .95, 1); P.box((-1.28, -YT, .86), (1.28, -YT+.07, 1.21), R, bv); P.box((-1.24, -YT+.06, 1.19), (1.24, -T.L+.35, 1.215), B, 0)
        P.box((-W+.02, -YB-.22, .955), (W-.02, -YB+.22, ZT-.004), R, bv); P.cyl((0, -YB, .84), (0, -YB, .97), .20, 16, B)
        for s in (1, -1):
            P.prism([(s*.30, 1.19), (s*(W-.03), 1.19), (s*1.02, 1.62), (s*.65, 1.36), (s*.30, 1.24)], 'y', -T.L+.16, -T.L+.18, R); pl.gancho(P, W+.045, -6.55, 1.03, s)
            if d2: P.tube([(s*1.20, -YT+.05, 1.20), (s*1.20, -YT+.05, 1.72), (s*1.20, -6.75, 1.72), (s*1.16, -6.66, 1.40)], .015, 7, R, bend=.10); P.box((s*1.20-.025, -YT-.02, 1.55), (s*1.20+.025, -YT+.03, 1.68), 'rojo', .003)
        for y in (.75, 3.5) if d2 else (3.5,): P.box((-W+.02, -y-.05, ZL+.02), (W-.02, -y+.05, ZT-.01), R, 0)
        pl.volante(P, (W+.13, 0, 1.24), .26, 1, 'amarillo', .9)                                   # volante que abre la tapa
        if d2: P.box((W-.02, -.07, 1.14), (W+.03, .07, 1.34), R, bv); P.box((-.05+1.0, -.05, 1.30), (1.0+.05, .05, 1.52), B, bv)
        pl.volante(P, (W+.08, 3.05, .84), .17, 1, 'rojo', .8); P.box((W-.05, 3.01, .78), (W+.02, 3.09, ZL+.02), R, 0)
    P.M = Matrix(); pl.freno(P, .55, -.62, .76)
    if d2:
        # escala hasta la boca de carga, en el costado -X
        a = [T.pto(0, t, .10) for t in np.linspace(pi+.62, pi/2+.32, 9 if d1 else 5)]
        for y in (.66, 1.02): P.tube([(-W-.05, y, .62), (-W-.05, y, 1.30)]+[(p.x, y, p.z) for p in a]+[(a[-1].x+.02, y, a[-1].z-.09)], .017, 7, R, bend=0)
        zs = np.arange(.70, 3.95, .30)
        for z in zs: x = -W-.05 if z < 1.32 else -max((max(0, (T.R+.10)**2-(z-T.z0)**2))**.5, .3); P.cyl((x, .66, z), (x, 1.02, z), .012, 6, R)
        for z in (1.0, 2.67): x = -W if z < 1.3 else -T.R; [P.box((x-.10, y-.012, z-.015), (x+.01, y+.012, z+.015), R, 0) for y in (.66, 1.02)]
        P.tube([(.40, -YT+.03, .90), (.40, -6.3, .90), (.78, -5.9, .905), (.78, 5.9, .905), (.40, 6.3, .90), (.40, YT-.03, .90)], .02, 7, B, bend=.15)
        for e in (1, -1):                                                                        # tubo de mando de la tapa por el fondo
            P.tube([(.12, e*(T.L+.42), 3.42), (.12, e*(T.L+.24), 4.02), (.12, e*(T.L-.35), 4.17)], .020, 7, R, bend=.12) if e < 0 else None
# ================= GRANO =================
def carga(lv):
    nx, ny = ((18, 110), (8, 44), (4, 16))[lv]; m = .035; Lc = T.L; vs, v0, uv = [], [], []
    def alt(x, y): return 3.86-.42*abs(x)**1.2-.10*max(0, abs(y)-5.6)+(.05*noise.fractal(V((x*1.1, y*.8, 7.)), .8, 2., 3) if lv < 2 else 0)
    # el paso es irregular: hay puntos en cada cumbrera y en cada borde de boca, para que vacia no asome por los lomos
    K = [q[0] for q in FON]; K = [-k for k in K[:0:-1]]+K; Y = [K[0]]
    for a, b in zip(K, K[1:]): k = max(1, round((b-a)/(2*Lc)*ny)); Y += [a+(b-a)*(i+1)/k for i in range(k)]
    for y in Y:
        for i in range(nx+1):
            u = i/nx*2-1; x = u*1.2
            for _ in range(6): z = alt(x, y); x = u*(ancho(z)-m)
            zf = max(fondo(y), 1.21); vs.append((x, y, z)); v0.append((u*max(0, ancho(zf)-m), y, zf-.03)); uv.append((x/.6, y/.6))
    n = nx+1; fs = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(Y)-1) for i in range(nx)]
    me = bpy.data.meshes.new('Carga'); me.from_pydata(vs, [], fs); me.materials.append(GR[0] if GR else GR.append(tt5.mat_grano()) or GR[0]); U = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices): U.data[li].uv = uv[vi]
    o = bpy.data.objects.new('Carga', me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='Vaciado'); k.data.foreach_set('co', np.array(v0, np.float32).ravel()); k.value = 0; return o
GR = []; ABRE = -2.0
def pistas(O): pl.animar(O['Tapa'], 'Tapa_abrir', [(f, ABRE*(lambda v: v*v*(3-2*v))((f-1)/45)) for f in range(1, 47, 5)], 1)
if __name__ == '__main__': pl.generar('Renfe_TT8', 'TT8', SAL, tex, PIVOTES, {'Caja': caja, 'Detalles': detalles, 'Tapa': tapa}, carga, pistas=pistas, giros={'Tapa': BIS})
