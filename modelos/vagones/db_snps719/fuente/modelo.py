"""Plataforma de teleros Snps 719 de la DB, cargada de troncos: geometria en tres niveles de detalle. Lo comun esta en renfe_mmc3/fuente/plataforma.py y la textura de los troncos, en renfe_xx.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys, math; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi, np; co = pl.co; tex = co.cargar('texturas_snps', AQUI+'/texturas.py').tex; xx = co.cargar('modelo_xx', co.RAIZ+'/vagones/renfe_xx/fuente/modelo.py'); xx.SAL = SAL; B, R = '@sucio', '@rojo'
# ---- medidas de la ficha de DB Cargo; los pivotes, de una ficha de aficionados (ver README)
TOPES, PIVOTES, LARGO, ANCHO, HTEL = 20.84, 15.80, 19.00, 2.723, 2.00
# ---- medidas supuestas
PISO = 1.26; YT = TOPES/2-.62; W = ANCHO/2; XA = 1.15; ZE, ZB, Y1, Y2 = .93, .52, 3.2, 5.4          # traviesa, alma del larguero y su vientre de pez
PAR = [LARGO/8*(k+.5) for k in range(4)]; SEP = .36; TEL = sorted(e*p+k*SEP for p in PAR for e in (1, -1) for k in (1, -1)); GT = .115          # ocho parejas por costado; separacion a su centro y fondo del telero
ZT = PISO+HTEL
def fondo(y): y = abs(y); return ZB if y < Y1 else ZE if y > Y2 else ZB+(ZE-ZB)*(y-Y1)/(Y2-Y1)
def telero(P, s, y):
    """perfil en doble T que se afina hacia arriba, con su pie, su cuna y la punta redondeada"""
    d1, d2 = P.lv == 0, P.lv < 2; x0 = W; zs = (PISO-.30, PISO+.25, ZT-.03); a = lambda z: .075-.025*max(0, z-PISO-.25)/1.75; h = lambda z: GT-.045*max(0, z-PISO-.25)/1.75
    if d2:
        for i in (0, 1): P.loft([[(s*(x0+(h(z)-.014)*i), y-a(z), z), (s*(x0+(h(z)-.014)*i+.014), y-a(z), z), (s*(x0+(h(z)-.014)*i+.014), y+a(z), z), (s*(x0+(h(z)-.014)*i), y+a(z), z)] for z in zs], R)
        P.loft([[(s*(x0+.012), y-.007, z), (s*(x0+h(z)-.012), y-.007, z), (s*(x0+h(z)-.012), y+.007, z), (s*(x0+.012), y+.007, z)] for z in zs], R); P.box((s*(x0-.001), y-.052, ZT-.035), (s*(x0+.072), y+.052, ZT), R, .012 if d1 else 0)
        for z in (PISO+.62, PISO+1.25) if d1 else (): P.box((s*(x0+.012), y-.05, z-.005), (s*(x0+.080), y+.05, z+.005), R, 0)
    else: P.loft([[(s*x0, y-a(z), z), (s*(x0+h(z)), y-a(z), z), (s*(x0+h(z)), y+a(z), z), (s*x0, y+a(z), z)] for z in (zs[0], ZT)], R)
def bastidor(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .005 if d1 else 0; ye = YT-.05; LF = [(-ye, ZE), (-Y2, ZE), (-Y1, ZB), (Y1, ZB), (Y2, ZE), (ye, ZE)]
    P.box((-W+.05, -ye, PISO-.05), (W-.05, ye, PISO-.004), R, 0)
    for e in (1, -1): q = [(-W+.05, 0, PISO), (W-.05, 0, PISO), (W-.05, e*(YT-.06), PISO), (-W+.05, e*(YT-.06), PISO)]; q = q if e > 0 else q[::-1]; P.uvq[len(P.f)] = [tex.uv_zona(tex.INT, abs(y)+.02, e*x+W) for x, y, z in q]; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@int')
    for s in (1, -1):
        X = (s, 0, 0)
        for (a, za), (b, zb) in zip(LF, LF[1:]):
            P.chapa((s*XA, a, za), (s*XA, b, zb), (s*XA, b, 1.20), (s*XA, a, 1.20), 6 if d2 else 2, 1, '@lado', X); P.chapa((s*(XA-.012), a, za), (s*(XA-.012), b, zb), (s*(XA-.012), b, 1.20), (s*(XA-.012), a, 1.20), 1, 1, R, (-s, 0, 0)); P.viga((s*(XA-.01), a, za), (s*(XA-.01), b, zb), .24, .022, (0, -(zb-za), b-a), R, .003 if d1 else 0)
        P.box((s*(XA-.10), -ye, 1.196), (s*(W-.004), ye, 1.214), R, 0); P.box((s*(W-.06), -ye, 1.214), (s*(W-.004), ye, PISO+.012), R, bv)          # ala de arriba y bordillo
        for y in TEL:
            telero(P, s, y)
            if d2: [P.prism([(s*(XA+.004), .98), (s*(W+.06), 1.03), (s*(W+.06), 1.196), (s*(XA+.004), 1.196)], 'y', y+k-.006, y+k+.006, R) for k in ((-.082, .082) if d1 else (0,))]; P.box((s*(W-.03), y-.10, .955), (s*(W+GT+.012), y+.10, 1.0), R, bv)
        for p in PAR:
            for e in (1, -1):                                                    # placa que une cada pareja
                P.box((s*(W+.02), e*p-SEP+.07, PISO-.02), (s*(W+.034), e*p+SEP-.07, PISO+.16), R, 0) if d2 else None
        for e in (1, -1):
            pl.gancho(P, XA+.10, e*8.95, .96, s); P.prism([(e*(YT-.01), .86), (e*(YT-.01), 1.21), (e*(YT-.35), 1.21), (e*(YT-.62), .95), (e*(YT-.58), .86)], 'x', s*(W-.02), s*(W-.004), R, .003 if d1 else 0)
    for y in sorted(e*p for p in PAR for e in (1, -1)): P.box((-XA+.014, y-.09, max(fondo(y)+.06, .97)), (XA-.014, y+.09, 1.205), R, 0) if d2 else None; P.box((-W+.06, y-.10, PISO-.001), (W-.06, y+.10, PISO+.045), R, .008 if d1 else 0)          # traviesa y durmiente de cada pareja
    P.box((-.17, -YT+.06, .97), (.17, YT-.06, 1.21), R, 0)
    for e in (1, -1):
        P.box((-XA+.014, e*PIVOTES/2-.25, .955), (XA-.014, e*PIVOTES/2+.25, 1.206), R, 0); P.cyl((0, e*PIVOTES/2, .84), (0, e*PIVOTES/2, .97), .20, 16, B); a, b = sorted((e*YT, e*(YT-.07))); P.box((-W, a, .85), (W, b, 1.25), R, .008 if d1 else 0); testero(P, e)
def testero(P, e):
    """parrilla de los extremos: impide que los troncos resbalen a lo largo"""
    d1, d2 = P.lv == 0, P.lv < 2; y = e*(YT-.13); zt = ZT-.35
    for x in (-1.15, -.42, .42, 1.15): P.box((x-.05, y-.045, PISO), (x+.05, y+.045, zt), R, .008 if d1 else 0)
    for z in (PISO+.42, PISO+.95, zt-.05): P.box((-1.24, y-e*.055-.028, z-.05), (1.24, y-e*.055+.028, z+.05), R, .006 if d1 else 0)
    if d2:
        for s in (1, -1): P.tube([(s*1.02, y+e*.05, zt-.08), (s*1.02, y+e*.12, zt-.08), (s*1.02, y+e*.12, PISO+.12), (s*1.02, y+e*.05, PISO+.12)], .013, 6, R, bend=.04)
def detalles(P):
    d2 = P.lv < 2
    for M in (pl.Matrix(), pl.ROT): P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'rect'); pl.enganche(P, -YT, 1.0); pl.estribo(P, W, -YT+.12, .90, 1)
    P.M = pl.Matrix(); pl.freno(P, 2.2, -.55, .82)
    for s in (1, -1):
        pl.volante(P, (s*(XA+.13), s*-2.35, .80), .21, s, 'amarillo', .3)
        if d2: P.box((s*XA, s*1.9-.05, .66), (s*(XA+.05), s*1.9+.05, .82), B, .006); P.viga((s*(XA+.06), s*1.9, .74), (s*(XA+.06), s*1.9+.10, .63), .035, .012, (s, 0, 0), 'amarillo', .003)
    if d2:
        P.tube([(.38, -YT+.03, .90), (.38, -9.1, .90), (.55, -8.7, .905), (.55, -6.7, .905), (.35, -6.2, .92), (.35, 6.2, .92), (.55, 6.7, .905), (.55, 8.7, .905), (.38, 9.1, .90), (.38, YT-.03, .90)], .02, 7, B, bend=.15)
        for e in (1, -1): P.viga((0, e*1.2, .72), (0, e*6.3, .60), .05, .025, (0, 0, 1), B, 0)
def bogie(P): P.M = P.M @ pl.Matrix.Diagonal((1, .9, 1, 1)); pl.bogie(P)          # el Y-21 de los otros vagones, acortado a 1,80 m entre ejes
# ================= TRONCOS =================
XM = W-.012; Z0 = PISO+.047; LT = 4.35; PILAS = [(LARGO/4*(k+.5), k) for k in (-2, -1, 0, 1)]          # cuatro pilas, cada una sujeta por dos parejas
def cima(x): return ZT-.10+.34*(1-(x/XM)**2)
def apilar(semilla):
    """troncos vistos de punta: cada uno cae en el hueco mas bajo que dejan los de debajo y los teleros. Devuelve x, z, radio y si se ve por fuera"""
    g = np.random.default_rng(semilla); C = []; X = np.linspace(-XM, XM, 260); rad = lambda: float(np.clip(g.lognormal(math.log(.135), .24), .085, .215))
    def altura(x, r): z = Z0+r; A = np.array(C) if C else np.zeros((0, 3)); d = np.abs(A[:, 0]-x); m = d < A[:, 2]+r; return max(z, (A[m, 1]+np.sqrt((A[m, 2]+r)**2-d[m]**2)).max()+.002 if m.any() else z)
    fallos = 0
    while fallos < 14:
        r = rad(); q = [(altura(x, r), x) for x in X if abs(x)+r <= XM]; z, x = min(q)
        if z+r > cima(x): fallos += 1; continue
        C.append((x, z, r)); fallos = 0
    A = np.array(C); vis = [abs(x)+r > XM-.06 or all(not (abs(a-x) < r*1.1 and b > z) for a, b, _ in C) for x, z, r in C]; return [(*c, v) for c, v in zip(C, vis)]
MONTONES = [apilar(s) for s in (12, 5)]
def carga(lv):
    n0, ns = ((9, 3), (6, 1), (5, 1))[lv]; vs, v0, fs, uv, plano = [], [], [], [], set(); g = np.random.default_rng(21); t = xx.tex
    for yc, k in PILAS:
        for x, z, r, vis in MONTONES[k % 2]:
            q = g.uniform(size=9); n = 4 if lv == 2 else n0 if vis or lv == 0 else 5; x = x if k < 0 else -x; L = LT*(.93+.07*q[0]); y0 = yc+(q[1]-.5)*(LT-L); sg = 1 if q[2] < .5 else -1; kt, kc = int(q[3]*3), int(q[4]*7); zb = PISO+.05+r; solo = lv == 2 and not vis; W_ = n+1; b = len(vs)
            for i in range(ns+1):
                u = i/ns; rr = r*(1-.13*(u if sg > 0 else 1-u)); f = (q[5]-.5)*.02*(1-(2*u-1)**2)
                for j in range(n+1): a = 2*pi*j/n+6.28*q[6]; vs.append((x+f+rr*cos(a), y0+(u-.5)*L, z+rr*sin(a))); v0.append((*vs[-1][:2], zb+rr*sin(a))); uv.append(t.uv_tronco(kt, .25*q[7]+.75*(u if sg > 0 else 1-u), j/n))
            if not solo: fs += [(b+i*W_+j, b+(i+1)*W_+j, b+(i+1)*W_+j+1, b+i*W_+j+1) for i in range(ns) for j in range(n)]
            for i, o in ((0, 1), (ns, -1)):
                c = len(vs)
                for j in range(n): a = 2*pi*j/n+6.28*q[8]; vs.append(vs[b+i*W_+j]); v0.append(v0[b+i*W_+j]); uv.append(t.uv_corte((kc+(o > 0)*3) % 7, cos(a), sin(a)))
                plano.add(len(fs)); fs.append(tuple(range(c, c+n))[::o])
        if lv == 2:                                                              # de lejos, los troncos de dentro son solo sus puntas: un bulto oscuro cierra los huecos
            b = len(vs); y1 = LT/2*.90; p = [(x, yc+y, z) for y in (-y1, y1) for x, z in ((-XM+.12, PISO+.06), (XM-.12, PISO+.06), (XM-.12, ZT-.35), (0, ZT-.05), (-XM+.12, ZT-.35))]; vs += p; v0 += [(x, y, PISO+.06) for x, y, _ in p]; uv += [(.94, .12)]*10; fs += [(b, b+1, b+2, b+3, b+4), (b+9, b+8, b+7, b+6, b+5)]+[(b+i, b+5+i, b+5+(i+1) % 5, b+(i+1) % 5) for i in range(1, 5)]
    return pl.malla_carga(vs, v0, fs, uv, pl.bpy.data.materials.get('M_Madera') or xx.mat_madera(), plano)
if __name__ == '__main__': print('troncos', [len(m) for m in MONTONES]); pl.generar('DB_Snps719', 'Snps719', SAL, tex, PIVOTES, {'Caja': bastidor, 'Detalles': detalles}, carga, rodaje=(bogie, (-.9, .9)))
