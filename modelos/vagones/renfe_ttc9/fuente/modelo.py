"""Tolva de cemento y cenizas Renfe TTC9 (Uacns): geometria en tres niveles de detalle. El deposito es el de renfe_rr92/fuente/cisterna.py; lo comun con las plataformas, de renfe_mmc3/fuente/plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y (el de la escalera), Z = 0 en la cabeza del carril."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_rr92/fuente'))
import cisterna as ci; from cisterna import pl, V, sin, cos, pi, Matrix, B; co = pl.co; tx = co.cargar('texturas_ttc9', AQUI+'/texturas.py'); tex = tx.tex; VE = tex.Z['verde']; R, G = '@rojo', '@verde'
rejilla = co.cargar('modelo_rr92b', co.RAIZ+'/vagones/renfe_rr92/fuente/modelo.py').rejilla
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, BOCA, DESC_Z, TUBO, AIRE = 14.24, 9.20, 4.29, .488, .443, .102, .0508
# ---- medidas tomadas del plano de la ficha (ver README)
YB, YT, W = PIVOTES/2, 6.50, 1.205; ZL, ZT, ZD = .98, 1.195, 1.70                             # larguero: canto bajo y alto; doblez donde el faldon deja el deposito
T = ci.Tanque(tx.RT, 4.86, .61, tx.EJE, tx.EJE, tx.ZU); YC = 2.0                                 # bocas de carga, a YC del centro
YD, FONDO = 2.25, .59                                                                         # centro y fondo de los dos conos de descarga
BIS = {f'Tapa_{i}': (-.285, s*YC, 4.262) for i, s in ((1, -1), (2, 1))}                         # bisagras de las tapas
FUERA = [(ZT, 5.88), (1.27, 5.82), (1.38, 5.70), (1.70, 5.38), (1.84, 5.31), (1.97, 5.27), (2.045, 5.22)]; DENTRO = [(1.70, 4.72), (1.725, 4.90), (1.77, 5.00), (1.86, 5.08), (1.96, 5.12), (2.02, 5.14), (2.045, 5.18)]          # contorno de los cuernos del faldon: (z, y)
def en(q, z): return float(np.interp(z, [a for a, _ in q], [b for _, b in q]))
def faldon_x(y, z):
    """semiancho del faldon: un plano inclinado del larguero al deposito, que arriba se pega a la chapa de este"""
    r, d = T.radio(y), z-T.z0; h = max(0, r*r-d*d)**.5; return max(W-(W-.955)*(z-ZT)/(ZD-ZT), h+.010+.014*(d > ZD-T.z0+.01))
def faldon(P, s):
    d1, d2 = P.lv == 0, P.lv < 2; bajas = [ZT, 1.27, 1.38, 1.54, ZD] if d2 else [ZT, ZD]; altas = [q[0] for q in (DENTRO if d1 else DENTRO[::2])] if d2 else [ZD, 2.045]
    def pano(zs, ys, col, k=0.):
        """ys(z): posiciones de los puntos de cada fila. k: cuanto se mete hacia dentro"""
        F = [[(s*(faldon_x(y, z)-k-((0, .012, .055)[P.lv] if zs is bajas and z == ZD else 0)), y, z) for y in ys(z)] for z in zs]; n = len(F[0]); vs = [p for f in F for p in f]; fs = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(F)-1) for i in range(n-1)]
        if zs is altas: fs = [t for a, b, c, d in fs for t in ((a, b, c), (a, c, d))]                # las dos caras de la chapa, partidas por la misma diagonal: si no, se cruzan
        if (s < 0) != (k > 0): fs = [f[::-1] for f in fs]
        P.ab.add(P.npr); P.add(vs, fs, col, None if col != '#uv' else [[(*tex.uv_lado(vs[i][1], vs[i][2], s), 0) for i in f] for f in fs])
    for k, col in ((0, '#uv'), (.014, G)):
        pano(bajas, lambda z: np.linspace(-en(FUERA, z), en(FUERA, z), (20, 10, 5)[P.lv]), col, k)
        for e in (1, -1): pano(altas, lambda z: sorted(e*y for y in np.linspace(en(DENTRO, z), en(FUERA, z), 5 if d1 else 3)), col, k)
    if not d1: return
    for e in (1, -1):                                                                          # canto del cuerno y cordon de soldadura
        P.tube([(s*(faldon_x(y, z)-.006), e*y, z) for z, y in FUERA], .008, 5, G); P.tube([(s*(faldon_x(y, z)+.002), e*y, z) for z, y in [(ZD+.005, 3.65), (ZD+.005, 4.2), *DENTRO, (2.06, 5.20), FUERA[-1]]], .010, 6, G)
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; T.cuerpo(P, tex, VE, tx.CORTES)
    for s in (1, -1): faldon(P, s)
    for y in (4.60, 5.02) if d2 else (4.60,):                                                   # cunas bajo los extremos del deposito
        a = [(T.radio(y)*cos(t), T.z0+T.radio(y)*sin(t)) for t in np.linspace(-pi/2-.58, -pi/2+.58, 13 if d1 else 7)]
        for e in (1, -1): P.prism([(-W+.06, ZT-.01), (W-.06, ZT-.01), *[(x, z+.01) for x, z in a[::-1]]], 'y', e*y-.007, e*y+.007, G)
    for e in (1, -1):                                                                          # conos de descarga
        P.loft([[(sx*x, e*YD+sy*l+dy*e, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, l, dy, z in ((1.02, 1.30, -.09, 1.32), (.80, 1.00, -.09, ZL), (.24, .18, 0, FONDO+.02), (.24, .18, 0, FONDO))], G if d2 else B)
def tapa(e):
    def f(P):
        """tapa abombada, cerrada, con sus tornillos de mariposa"""
        if P.lv == 2: return
        y = e*YC; z = 4.235; P.lathe((0, y, z), (0, 0, 1), [(.284, 0), (.284, .022), (.20, .044), (.004, .054)], 24, 'acero'); P.box((-.31, y-.09, z+.002), (-.22, y+.09, z+.030), 'hierro', .004)
        if P.lv == 0: [P.cyl((.284*cos(a), y+.284*sin(a), z-.028), (.284*cos(a), y+.284*sin(a), z+.045), .015, 7, 'hierro') for a in (-2.2, -1.3, -.45, .45, 1.3, 2.2)]; P.tube([(.19, y-.07, z+.030), (.23, y-.07, z+.052), (.23, y+.07, z+.052), (.19, y+.07, z+.030)], .008, 6, 'hierro', bend=.02)
    return f
def detalles(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .003 if d1 else 0
    for s in (1, -1):                                                                          # largueros
        P.chapa((s*W, -YT+.05, ZL), (s*W, YT-.05, ZL), (s*W, YT-.05, ZT), (s*W, -YT+.05, ZT), 16 if d2 else 4, 1, '@lado', (s, 0, 0)); P.box((s*(W-.014), -YT+.05, ZL), (s*(W-.001), YT-.05, ZT), R, 0)
        for z in (ZL, ZT-.016): P.box((s*(W-.10), -YT+.05, z), (s*(W+.03), YT-.05, z+.016), R, bv)
        for e in (1, -1):
            pl.gancho(P, W+.045, e*5.2, 1.04, s)
            if d2: P.viga((s*.16, e*(YB+.2), 1.09), (s*(W-.05), e*(YT-.12), 1.09), .14, .05, (0, 0, 1), R, 0); [P.box((s*W, e*y-.012, ZL), (s*(W+.028), e*y+.012, ZT), R, 0) for y in (3.7, 5.5)]
    for e in (1, -1):
        for y in (.75, 3.55) if d2 else (.75,): P.box((-W+.015, e*y-.05, ZL+.01), (W-.015, e*y+.05, ZT-.01), R, 0)
        P.box((-W+.015, e*YB-.22, .955), (W-.015, e*YB+.22, ZT-.004), R, .008); P.cyl((0, e*YB, .84), (0, e*YB, .97), .20, 16, B)
        a, b = sorted((e*YT, e*(YT-.06))); P.box((-1.28, a, .86), (1.28, b, 1.21), R, .008); a, b = sorted((e*(YT-.03), e*5.05)); P.box((-W+.03, a, ZT-.02), (W-.03, b, ZT+.004), R, 0)          # testero y chapa de los extremos
    for M in (Matrix(), pl.ROT):
        P.M = M; pl.topes(P, -YT, -TOPES/2, 1.05, 'rect', col='claro'); pl.enganche(P, -YT, 1.0); pl.estribo(P, W+.10, -YT+.10, .95, 1)
        if d2: P.box((1.15, -YT-.012, 1.20), (1.19, -YT+.03, 1.60), G, .003); P.box((1.11, -YT-.02, 1.48), (1.21, -YT-.008, 1.62), 'rojo', .003)          # portasenales
        # ---- descarga: un tubo a cada lado de cada cono, con su valvula de mariposa y su tapon
        for y in (-YD, YD): descarga(P, y)
        # ---- toma de aire a presion, y el colector que la lleva a los conos
        r = AIRE/2; P.tube([(1.16, -1.38, .80), (.92, -1.38, .80), (.92, -1.38, .72), (.92, -1.95, .72), (.40, -1.95, .72)], r, 9 if d1 else 6, 'acero', bend=.06)
        if d2: P.lathe((1.10, -1.38, .80), (1, 0, 0), [(r, 0), (.055, 0), (.055, .025), (.040, .025), (.040, .09), (.004, .10)], 12, 'amarillo'); P.box((1.03, -1.41, .77), (1.09, -1.35, .83), 'hierro', .005); P.viga((1.06, -1.38, .83), (1.06, -1.26, .87), .022, .008, (0, 0, 1), 'rojo', .002); P.box((1.0, -1.42, .82), (1.012, -1.34, ZL+.02), B, 0)
        pl.volante(P, (W+.08, 3.15, .82), .17, 1, 'rojo', .8); P.box((W-.05, 3.11, .76), (W+.02, 3.19, ZL+.02), R, .005)
        if d2: P.box((W-.02, -3.35, .76), (W+.005, -3.15, ZL+.01), R, .004); P.viga((W+.02, -3.25, .88), (W+.02, -3.16, .77), .035, .012, (1, 0, 0), 'amarillo', .003)          # cambio de vacio a cargado
    P.M = Matrix(); pl.freno(P, .45, -.55, .74)
    # ---- bocas de carga
    for y in (-YC, YC): P.lathe((0, y, 4.0), (0, 0, 1), [(.272, 0), (.272, .215), (.30, .215), (.30, .235), (BOCA/2, .235), (BOCA/2, .06)] if d2 else [(.29, 0), (.29, .262), (.004, .290)], 24, 'acero'); P.cyl((0, y, 4.19), (0, y, 4.207), BOCA/2+.002, 20, 'negro') if d2 else None
    # ---- pasarela, a los dos lados de las bocas
    ys = np.linspace(-4.95, 2.95, 9 if d2 else 2); zp = 4.268
    for a, b in zip(ys, ys[1:]):
        for s in (1, -1) if not d2 else (): P.box((min(s*.33, s*.62), a, zp-.03), (max(s*.33, s*.62), b, zp), G, 0)
    for s in (1, -1) if d2 else ():
        for x in np.linspace(.335, .615, 7 if d1 else 4): h, w = (.045, .008) if x in (.335, .615) else (.028, .006 if d1 else .02); P.box((s*x-w, ys[0], zp-h), (s*x+w, ys[-1], zp), G, 0)
    for y in ys if d2 else ():
        for s in (1, -1): P.box((s*.60-.02, y-.02, T.z0+(T.R**2-.6**2)**.5-.03), (s*.60+.02, y+.02, zp-.072), G, 0); P.box((s*.35-.015, y-.02, T.z0+(T.R**2-.35**2)**.5-.03), (s*.35+.015, y+.02, zp-.072), G, 0)
        if min(abs(y-YC), abs(y+YC)) > .4: P.box((-.62, y-.02, zp-.068), (.62, y+.02, zp-.048), G, 0)
        else: [P.box((min(s*.32, s*.62), y-.02, zp-.068), (max(s*.32, s*.62), y+.02, zp-.048), G, 0) for s in (1, -1)]
    if d2: P.lathe((0, 0, 4.15), (0, 0, 1), [(.06, 0), (.06, .09), (.08, .09), (.08, .11), (.05, .12), (.004, .135)], 14, 'acero')          # valvula de seguridad
    # ---- plataforma, escalera y freno de mano del extremo 1
    z0 = 1.255; rejilla(P, -1.12, 1.12, -YT+.02, -5.95, z0); yl = lambda z: -5.93+.55*(z-z0)/2.85
    for x in (-.24, .24): P.tube([(x, yl(z0), z0-.03), (x, yl(3.95), 3.95), (x, -5.22, 4.262), (x, -4.98, 4.262)], .02, 8, G, bend=.10)
    zs = np.linspace(1.55, 3.95, 9 if d2 else 5); [P.cyl((-.24, yl(z), z), (.24, yl(z), z), .013, 6, G) for z in zs]
    for x in (-.24, .24) if d2 else (): P.tube([(x, yl(3.55), 3.55), (x, yl(3.55)-.13, 3.62), (x, -5.42, 4.20), (x, -5.30, 4.26), (x, -5.15, 4.266)], .014, 7, G, bend=.05); P.box((x-.012, yl(2.72)+.01, 2.70), (x+.012, -T.L-T.H+.04, 2.735), G, 0)          # pasamanos y sujecion
    for s in (1, -1):
        P.tube([(s*1.10, -YT+.05, z0-.03), (s*1.10, -YT+.05, 2.18), (s*.42, -YT+.05, 2.18), (s*.42, -YT+.05, z0-.03)], .019, 8, G, bend=.09)
        if d2: P.cyl((s*.42, -YT+.05, 1.72), (s*1.10, -YT+.05, 1.72), .014, 6, G)
    P.cyl((.76, -6.05, z0-.03), (.76, -6.05, 2.16), .030, 10, G); P.cyl((.76, -6.05, 2.16), (.76, -6.05, 2.28), .018, 8, 'acero')          # freno de estacionamiento
    if d2: P.viga((.76, -6.05, 2.27), (.54, -6.05, 2.27), .035, .014, (0, 0, 1), 'hierro', .003); P.cyl((.55, -6.05, 2.26), (.55, -6.05, 2.40), .015, 8, 'rojo'); P.box((.70, -6.11, 1.60), (.82, -5.99, 1.74), B, .008)
    if d2: P.tube([(.38, -YT+.03, .90), (.38, -6.0, .90), (.70, -5.7, .905), (.70, 5.7, .905), (.38, 6.0, .90), (.38, YT-.03, .90)], .02, 7, B, bend=.15)
def descarga(P, y):
    """tubo de descarga del costado +X"""
    d1, d2 = P.lv == 0, P.lv < 2; r = TUBO/2; z = DESC_Z+r; P.cyl((0, y, z), (1.12, y, z), r+.004, 14 if d1 else 8, 'acero')
    P.lathe((1.05, y, z), (1, 0, 0), [(r, 0), (.092, 0), (.092, .022), (.066, .022), (.066, .10), (.080, .10), (.080, .15), (.004, .16)] if d2 else [(.09, 0), (.08, .15), (.004, .16)], 16, 'acero')
    if not d2: return
    P.box((.84, y-.085, z-.075), (.93, y+.085, z+.075), 'hierro', .015); P.cyl((.885, y, z+.07), (.885, y, z+.13), .014, 7, 'hierro'); P.viga((.885, y, z+.125), (1.10, y+.10, z+.145), .032, .010, (0, 0, 1), 'amarillo', .003)
    for k in (-.17, .17): P.box((1.0, y+k-.02, z-.03), (1.012, y+k+.02, ZL+.02), B, 0)                                         # soporte que cuelga del larguero
    P.box((.998, y-.19, z-.09), (1.014, y+.19, z-.05), B, 0); P.lathe((0, y, FONDO+.01), (0, 0, -1), [(.12, 0), (.12, .03), (.08, .03), (.07, .10), (.004, .11)], 12, B)
    if d1: [P.cyl((1.045, y+.075*cos(a), z+.075*sin(a)), (1.08, y+.075*cos(a), z+.075*sin(a)), .008, 6, 'hierro') for a in np.arange(6)*pi/3]
def con_verde(f):
    """@verde es una zona del atlas: se resuelve aqui, con las mismas coordenadas que las demas zonas"""
    def g(P):
        f(P)
        for i in [i for i, c in enumerate(P.c) if c == G]: q = [P.v[k] for k in P.f[i]]; n = (q[1]-q[0]).cross(q[2]-q[0]); k = max(range(3), key=lambda a: abs(n[a])); r = [a for a in (1, 0, 2) if a != k]; P.uvq[i] = [tex.uv_zona(VE, v[r[0]]+8, v[r[1]]+1.6) for v in q]; P.c[i] = '#uv'
    return g
def pistas(O):
    for n in BIS: pl.animar(O[n], n+'_abrir', [(f, -2.0*(lambda v: v*v*(3-2*v))((f-1)/45)) for f in range(1, 47, 5)], 1)
PARTES = {'Caja': con_verde(caja), 'Detalles': con_verde(detalles), 'Tapa_1': tapa(-1), 'Tapa_2': tapa(1)}
if __name__ == '__main__': print('volumen', round(T.volumen(), 1)); pl.generar('Renfe_TTC9', 'TTC9', SAL, tex, PIVOTES, PARTES, FONDO, pistas=pistas, giros=BIS)
