"""Plataforma de dos ejes Renfe M1 (Ks) con teleros y costados abatibles: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI)
import dos_ejes as de; from dos_ejes import pl, V, sin, cos, pi, B; tx = pl.co.cargar('texturas_m1', AQUI+'/texturas.py'); tex = tx.tex
# ---- medidas de la ficha de Renfe
TOPES, EMPATE, LARGO, ANCHO, PISO, ZTEL, ZEXT, ZCOS = 13.86, 8.0, 12.5, 2.77, 1.23, 1.23+1.18, 3.24, 1.23+.45
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
W, YT = ANCHO/2, LARGO/2+.03; XE = W+.045; ZB = .92                                # cara interior del costado, traviesa, cara exterior y canto inferior del larguero
TEL = (4.635, 2.57, .48); CIE = (0, 2.09, 4.11); XTE = .475                        # teleros, cierres entre paneles, teleros de testero
R = '@rojo'
def bastidor(P):
    d1, d2 = P.lv == 0, P.lv < 2
    P.box((-W+.01, -YT+.03, PISO-.05), (W-.01, YT-.03, PISO-.003), R, 0)
    for e in (1, -1):                                                              # piso de tablones, en dos mitades para que no se repita la textura
        q = [(-W, 0, PISO), (W, 0, PISO), (W, e*LARGO/2, PISO), (-W, e*LARGO/2, PISO)]; q = q if e > 0 else q[::-1]; P.uvq[len(P.f)] = [tex.uv_zona(tex.INT, abs(y)+.02, e*x+W) for x, y, z in q]; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@int')
    for s in (1, -1):
        X = (s, 0, 0); xl = 1.04
        for z0, z1, a in ((ZB, ZB+.018, .055), (1.165, 1.18, .055), (ZB, 1.18, .008)): P.box((s*xl-a, -YT+.03, z0), (s*xl+a, YT-.03, z1), B, 0)                       # larguero en I
        for a, b in (((-2.62, ZB), (-1.44, .52)), ((-1.44, .52), (1.44, .52)), ((1.44, .52), (2.62, ZB))): P.viga((s*xl, *a), (s*xl, *b), .09, .075, (0, -(b[1]-a[1]), b[0]-a[0]), B, .004 if d1 else 0)          # tirante del centro
        for y in (-1.30, 1.30): P.box((s*xl-.035, y-.05, .54), (s*xl+.035, y+.05, ZB+.01), B, .004)
        # larguero exterior y sus soportes: entre ellos se ve el hueco bajo el piso
        P.chapa(*[(s*W, y, z) for y, z in ((-YT+.02, .905), (YT-.02, .905), (YT-.02, 1.025), (-YT+.02, 1.025))], 8 if d2 else 2, 1, '@lado', X); P.box((s*(W-.06), -YT+.02, .905), (s*(W-.001), YT-.02, .918), R, 0); P.box((s*(W-.06), -YT+.02, 1.012), (s*(W-.001), YT-.02, 1.025), R, 0)
        P.chapa(*[(s*(W-.010), y, z) for y, z in ((-YT+.02, .905), (YT-.02, .905), (YT-.02, 1.025), (-YT+.02, 1.025))], 1, 1, R, (-s, 0, 0)); P.box((s*(W-.05), -YT+.02, 1.175), (s*(W+.012), YT-.02, 1.205), R, 0)
        for y in [e*t for t in ((.95, 1.55, 3.10, 3.65, 5.15, 5.75) if d2 else (1.5, 3.4, 5.4)) for e in (1, -1)]: P.box((s*(W-.05), y-.05, 1.02), (s*(W-.004), y+.05, 1.18), R, .004 if d1 else 0)
        for y in [e*t for t in (4.90, 4.0, 2.60, .80) for e in (1, -1)] if d2 else (): P.prism([(s*xl, .94), (s*(xl+.05), .94), (s*(W-.01), 1.02), (s*(W-.01), 1.17), (s*xl, 1.17)], 'y', y-.012, y+.012, B)          # mensulas
        costado(P, s)
        for y in [e*t for t in TEL for e in (1, -1)]: telero(P, s, y)
        for e in (1, -1):
            pl.gancho(P, W-.01, e*4.02, .93, s)
            if d1: P.tube(pl.anillo([(s*(W+.02), e*5.45+.045*cos(2*pi*k/8), .885+.045*sin(2*pi*k/8)) for k in range(8)]), .010, 5, 'hierro')          # argolla
    P.box((-.13, -YT+.05, .95), (.13, YT-.05, 1.18), R, 0)
    for y in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0) if d2 else (-3.0, 3.0): P.box((-1.03, y-.05, .97), (1.03, y+.05, 1.18), R, 0)          # traviesas
    for e in (1, -1):
        a, b = sorted((e*YT, e*(YT-.05))); P.box((-W, a, .86), (W, b, 1.20), R, .008); testero(P, e)
def panel(P, L, N, p, u, v, lis):
    """tablero de chapa con cordon arriba, banda lisa abajo y nervios. p(u, z, d): punto a u metros, altura z y saliente d; u crece hacia la derecha de quien mira. L: normal"""
    d1, d2 = P.lv == 0, P.lv < 2; z0, z1, z2, z3 = PISO-.015, 1.37, ZCOS-.065, ZCOS
    def caja(a, b, za, zb, da, db, col=R, bev=0): q, w = p(a, za, da), p(b, zb, db); P.box([min(i, j) for i, j in zip(q, w)], [max(i, j) for i, j in zip(q, w)], col, bev)
    caja(u, v, z0, z3-.01, 0, .012); caja(u, v, z2, z3, 0, .058, bev=.006); caja(u, v, z0, z0+.03, 0, .055, bev=.004 if d1 else 0)
    if not d2: P.chapa(p(u, z0+.03, .045), p(v, z0+.03, .045), p(v, z2, .045), p(u, z2, .045), 1, 1, N, L); return
    P.chapa(p(u, z0+.03, .045), p(v, z0+.03, .045), p(v, z1, .045), p(u, z1, .045), 1, 1, N, L); caja(u, v, z1-.012, z1, .01, .0445)
    for a, b in ((u, u+.012), (v-.012, v)): caja(a, b, z0+.03, z2, .01, .0445)
    n = max(2, round((v-u)/.155)); pa = (v-u)/n
    for i in range(n):
        c = u+pa*(i+.5)
        if any(a-.04 < c < b+.04 for a, b in lis): continue
        if d1 or i % 2 == 0: caja(c-pa*.27, c+pa*.27, z1-.01, z2+.01, .010, .042, bev=.006 if d1 else 0)
    for a, b in lis:
        if a >= u and b <= v: P.chapa(p(a, z1, .0445), p(b, z1, .0445), p(b, z2, .0445), p(a, z2, .0445), 1, 1, N, L); caja(a, a+.01, z1, z2, .01, .044); caja(b-.01, b, z1, z2, .01, .044)
def costado(P, s):
    d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0); C = sorted({e*t for t in CIE for e in (1, -1)}); B_ = [-YT+.03, *C, YT-.03]; j = .055
    for i, (a, b) in enumerate(zip(B_, B_[1:])): panel(P, X, '@lado', lambda u, z, d: (s*(W+d), s*u, z), a+(j if i else 0), b-(j if i < len(C) else 0), tx.LISOS)
    P.chapa(*[(s*(W-.008), y, z) for y, z in ((-YT+.036, PISO+.004), (YT-.036, PISO+.004), (YT-.036, ZCOS), (-YT+.036, ZCOS))], (30, 12, 3)[P.lv], (3, 2, 1)[P.lv], R, (-s, 0, 0))          # cara interior
    for y in C:                                                                    # cierre: montante, maneta y dos bisagras
        P.box((s*(W-.005), y-.045, 1.0), (s*(W+.062), y+.045, ZCOS-.05), R, .008 if d1 else 0)
        if not d2: continue
        P.box((s*(W+.055), y-.06, 1.44), (s*(W+.085), y+.06, 1.53), 'hierro', .006); P.cyl((s*(W+.03), y, 1.53), (s*(W+.03), y, ZCOS+.03), .022, 8, R)
        if d1: P.tube([(s*(W+.075), y-.05, 1.50), (s*(W+.12), y-.05, 1.55), (s*(W+.12), y+.07, 1.55), (s*(W+.075), y+.07, 1.50)], .010, 6, 'hierro', bend=.02)
        for e in (1, -1):
            c = y+e*.155; P.prism([(s*(W+.04), 1.36), (s*(W+.075), 1.33), (s*(W+.085), 1.17), (s*(W+.03), 1.04), (s*W, 1.04), (s*W, 1.17), (s*(W+.04), 1.20)], 'y', c-.035, c+.035, R, .004 if d1 else 0)
            if d1: P.cyl((s*(W+.055), c-.055, 1.165), (s*(W+.055), c+.055, 1.165), .022, 8, 'hierro')
    for y in ([e*t for t in (5.15,) for e in (1, -1)] if d1 else ()): P.tube(pl.anillo([(s*(W+.055), y+.028*cos(2*pi*k/7), 1.46+.028*sin(2*pi*k/7)) for k in range(7)]), .006, 5, 'hierro')          # argollas de la lona
def telero(P, s, y):
    """telero ahusado de perfil en H, con el pie en su cajera y un gancho en la punta"""
    d1, d2 = P.lv == 0, P.lv < 2; x0 = W+.072; zs = (.90, 1.24, ZTEL-.05); t = lambda z: max(0, (z-1.24)/(zs[2]-1.24)); an = lambda z: .062-.034*t(z); ho = lambda z: .085-.035*t(z)
    P.box((s*(W-.01), y-.10, .885), (s*(x0+.10), y+.10, .955), R, .010 if d1 else 0); P.box((s*W, y-.085, .95), (s*(x0+.005), y+.085, 1.20), R, 0) if d2 else None
    if not d2: P.loft([[(s*x0, y-an(z), z), (s*(x0+ho(z)), y-an(z), z), (s*(x0+ho(z)), y+an(z), z), (s*x0, y+an(z), z)] for z in (.90, 1.24, ZTEL)], R); return
    for f in (lambda z: (ho(z)-.011, ho(z)), lambda z: (0, .011)): P.loft([[(s*(x0+f(z)[0]), y-an(z), z), (s*(x0+f(z)[1]), y-an(z), z), (s*(x0+f(z)[1]), y+an(z), z), (s*(x0+f(z)[0]), y+an(z), z)] for z in zs], R)
    P.loft([[(s*(x0+.009), y-.006, z), (s*(x0+ho(z)-.009), y-.006, z), (s*(x0+ho(z)-.009), y+.006, z), (s*(x0+.009), y+.006, z)] for z in zs], R); P.cyl((s*(x0+.045), y-.08, 1.13), (s*(x0+.045), y+.08, 1.13), .02, 8, 'hierro')
    zt = ZTEL-.10; P.tube([(s*(x0+.025), y, zt), (s*(x0+.025), y, ZTEL-.022), (s*(x0+.05), y, ZTEL-.011), (s*(x0+.075), y, ZTEL-.03), (s*(x0+.075), y, ZTEL-.07)], .011, 6, R, bend=.02)
    if d1: P.box((s*(x0+.02), y-.075, 1.20), (s*(x0+.10), y+.075, 1.26), R, .008)
def testero(P, e):
    """testero abatible con sus dos teleros altos de perfil en U y las manetas de las esquinas"""
    d1, d2 = P.lv == 0, P.lv < 2; y0 = LARGO/2; p = lambda u, z, d: (-e*u, e*(y0+d), z); panel(P, (0, e, 0), R, p, -W+.02, W-.02, ())
    P.chapa(*[(x, e*(y0-.008), z) for x, z in ((-W, PISO+.004), (W, PISO+.004), (W, ZCOS), (-W, ZCOS))], (8, 4, 1)[P.lv], (3, 2, 1)[P.lv], R, (0, -e, 0))
    Y = lambda a, b: sorted((e*(YT+a), e*(YT+b)))
    for s in (1, -1):
        x = s*XTE; a, b = Y(.03, .115)
        if d2:
            for k in (-1, 1): P.box((x+k*.062-.006, a, .98), (x+k*.062+.006, b, ZEXT-.02), R, 0)
            q = Y(.03, .042); P.box((x-.06, q[0], .98), (x+.06, q[1], ZEXT), R, 0); q = Y(.0, .135); P.box((x-.085, q[0], .955), (x+.085, q[1], 1.02), R, .008)
            for z in (1.40, ZCOS-.02): q = Y(.02, .128); P.box((x-.080, q[0], z-.03), (x+.080, q[1], z+.03), R, .006 if d1 else 0)
            for k in (-1, 1): P.viga((x+s*.08, e*(YT+.07), ZCOS+.0), (x+s*.26, e*(YT+.035), 1.43), .05, .012, (0, e, 0), R, .003) if k > 0 else None
            P.tube([(x-.03, e*(YT+.036), ZEXT-.02), (x-.03, e*(YT+.036), ZEXT+.0), (x+.03, e*(YT+.036), ZEXT+.0), (x+.03, e*(YT+.036), ZEXT-.02)], .008, 5, R) if d1 else None
        else: P.box((x-.068, a, .96), (x+.068, b, ZEXT), R, 0)
        q = Y(-.05, .075); P.box((s*(W-.07), q[0], 1.0), (s*(W+.062), q[1], ZCOS+.005), R, .012 if d1 else 0)          # esquina
        if d2: P.tube([(s*(W-.16), e*(YT+.02), ZCOS), (s*(W-.13), e*(YT+.02), ZCOS+.055), (s*(W+.02), e*(YT+.02), ZCOS+.06), (s*(W+.05), e*(YT+.02), ZCOS)], .014, 6, R, bend=.03); P.tube([(s*(W-.20), e*(YT+.03), 1.28), (s*(W-.20), e*(YT+.12), 1.28), (s*(W-.20), e*(YT+.12), 1.0), (s*(W-.20), e*(YT+.02), 1.0)], .012, 6, R, bend=.04)
        if d2: q = Y(.055, .062); P.box((s*.93-.05, q[0], 1.42), (s*.93+.05, q[1], 1.50), 'rojo', 0)          # placas de cola
def detalles(P):
    d2 = P.lv < 2
    for M in (pl.Matrix(), pl.ROT): P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'rect'); pl.enganche(P, -YT, 1.0); pl.estribo(P, W-.02, -YT+.16, .88, 1)
    P.M = pl.Matrix(); de.freno(P, .1, ZB+.05)
    for y in (-EMPATE/2, EMPATE/2): de.suspension(P, y, ZB)
    for s in (1, -1):
        pl.volante(P, (s*(W+.03), s*2.30, .74), .24, s, 'amarillo', .34)
        if d2: P.box((s*(W-.02), s*-2.25-.15, .52), (s*(W-.005), s*-2.25+.15, .86), 'blanco', 0); P.viga((s*1.09, s*1.31, .64), (s*1.09, s*1.08, .74), .04, .012, (s, 0, 0), 'amarillo', .003); P.viga((s*1.09, s*-1.31, .64), (s*1.09, s*-1.08, .74), .04, .012, (s, 0, 0), 'amarillo', .003)          # carta de porte y mandos
    if d2: P.tube([(.38, -YT+.03, .90), (.38, -5.4, .90), (.30, -5.0, .90), (.30, 5.0, .90), (.38, 5.4, .90), (.38, YT-.03, .90)], .02, 7, B, bend=.12)
if __name__ == '__main__': de.generar('Renfe_M1', 'M1', SAL, tex, EMPATE, {'Caja': bastidor, 'Detalles': detalles}, PISO)
