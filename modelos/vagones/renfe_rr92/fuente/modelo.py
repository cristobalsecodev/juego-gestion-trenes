"""Cisterna de combustibles Renfe RR92 (Zans): geometria en tres niveles de detalle. El tanque esta en cisterna.py; lo comun con las plataformas, en renfe_mmc3/fuente/plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y (el de la escalera), Z = 0 en la cabeza del carril."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI)
import cisterna as ci; from cisterna import pl, V, sin, cos, pi, Matrix, B; tx = pl.co.cargar('texturas_rr92', AQUI+'/texturas.py'); tex = tx.tex; AZ = tex.Z['azul']; ROJO = tex.ROJO
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, LITROS, BOCA = 16.74, 11.70, 4.265, 85000, .498
# ---- medidas tomadas del plano de la ficha (ver README)
YB, YT, W = PIVOTES/2, 7.74, 1.16; ZL, ZT = .985, 1.185                                       # largueros: canto bajo y alto
T = ci.Tanque(1.40, 6.69, .56, 2.60, 2.75, tx.ZU); FONDO = T.z0-T.R                             # el tanque baja 15 cm hacia el centro, donde esta el desague
YD, ZD = -.32, 4.13; BIS = (-.27, YD, ZD+.055)                                                # boca de carga, su cuello y la bisagra de la tapa
R = '@rojo'
def azul(P, f, *a, **k):
    """dibuja con la pintura azul en vez de la del bastidor"""
    n = len(P.f); f(*a, **k); P.c[n:] = ['@azul' if c == R else c for c in P.c[n:]]
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; T.cuerpo(P, tex, AZ, tx.CORTES)
    T.aro(P, .03, .10, .035, -pi/2, 3*pi/2, B if d2 else '@rojo')                              # canal que recoge los derrames
    for s in (1, -1):
        for e in (1, -1):                                                                     # cunas: placa pegada al tanque que baja al larguero, con los extremos recortados
            ys = (6.62, 6.86, 7.02) if d2 else (6.8, 6.95); y0, y1 = 2.90, ys[0]
            q = [(y0+.10, 1.62), (y1-.02, 1.72), (ys[-2]-.04, 1.55), (ys[-2]+.02, 1.36), (ys[-1], ZT), (y0-.28, ZT), (y0-.05, 1.36), (y0+.02, 1.50)]
            x = lambda z: max(W-.03, T.R*(1-((z-T.zl)/T.R)**2)**.5-.10 if z > 1.36 else W-.03)
            vs = [(s*(x(z)+k), e*y, z) for k in (0, .014) for y, z in q]; n = len(q); f = [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
            P.add(vs, [g if s*e > 0 else g[::-1] for g in f], '@azul')
            for y in (3.4, 4.6, 5.85, 6.6) if d2 else (): P.prism([(s*.30, ZT-.01), (s*(W-.03), ZT-.01), (s*(W-.03), 1.40), (s*.75, T.eje(y)-1.18), (s*.30, T.eje(y)-1.36)], 'y', e*y-.006, e*y+.006, '@azul')
def placa(P, s):
    """placa de rotulos, a la izquierda de quien mira, con sus soportes"""
    a, b = sorted((-s*6.45, -s*4.45)); x = 1.30; z0, z1 = 1.22, 2.14; P.box((s*(x-.012), a, z0), (s*(x-.001), b, z1), '@azul', 0); q = [(s*x, a, z0), (s*x, b, z0), (s*x, b, z1), (s*x, a, z1)]; q = q if s > 0 else q[::-1]
    P.uvq[len(P.f)] = [tex.uv_lado(v[1], v[2]+tx.DP, s) for v in q]; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@lado')
    for y in (a+.12, b-.12) if P.lv < 2 else (): P.box((s*(W-.02), y-.03, ZT-.10), (s*(x-.01), y+.03, ZT-.08), R, 0); P.box((s*(x-.035), y-.03, ZT-.10), (s*(x-.012), y+.03, z1-.1), R, 0)
def bastidor(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .003 if d1 else 0
    for s in (1, -1):
        P.chapa((s*W, -YT+.05, ZL), (s*W, YT-.05, ZL), (s*W, YT-.05, ZT), (s*W, -YT+.05, ZT), 16, 1, '@lado', (s, 0, 0)); P.box((s*(W-.014), -YT+.05, ZL), (s*(W-.001), YT-.05, ZT), R, 0)
        for z in (ZL, ZT-.016): P.box((s*(W-.10), -YT+.05, z), (s*(W+.03), YT-.05, z+.016), R, bv)
        placa(P, s)
        for e in (1, -1):
            pl.gancho(P, W+.045, e*(YB+.55 if s*e > 0 else YB-1.35), 1.03, s)
            P.box((s*.14-.008, min(e*(YB-.1), e*(YT-.05)), ZL), (s*.14+.008, max(e*(YB-.1), e*(YT-.05)), ZT), R, 0) if d2 else None
            P.viga((s*.16, e*(YB+.2), 1.09), (s*(W-.05), e*(YT-.12), 1.09), .14, .05, (0, 0, 1), R, 0) if d2 else None
    for y in (1.0, 2.6, 4.3) if d2 else (2.6,): [P.box((-W+.015, e*y-.05, ZL+.01), (W-.015, e*y+.05, ZT-.01), R, 0) for e in (1, -1)]
    for e in (1, -1):
        P.box((-W+.015, e*YB-.22, .955), (W-.015, e*YB+.22, ZT-.004), R, .008); P.cyl((0, e*YB, .84), (0, e*YB, .97), .20, 16, B)
        a, b = sorted((e*YT, e*(YT-.06))); P.box((-1.30, a, .86), (1.30, b, 1.20), R, .008)
def rejilla(P, x0, x1, y0, y1, z, col=B):
    """piso de rejilla: marco y pletinas"""
    if P.lv == 2: P.box((x0, y0, z-.03), (x1, y1, z), col, 0); return
    for a, b, c, d in ((x0, x1, y0, y0+.02), (x0, x1, y1-.02, y1), (x0, x0+.02, y0, y1), (x1-.02, x1, y0, y1)): P.box((a, c, z-.04), (b, d, z), col, 0)
    n = max(2, round((x1-x0)/(.055 if P.lv == 0 else .16))); [P.box((x0+(x1-x0)*i/n-(.006 if P.lv == 0 else .03), y0+.01, z-.03), (x0+(x1-x0)*i/n+(.006 if P.lv == 0 else .03), y1-.01, z-.002), col, 0) for i in range(1, n)]
def tapa(P):
    """tapa de la boca de carga, cerrada, con sus tornillos de mariposa"""
    if P.lv == 2: return
    z = ZD+.05; P.lathe((0, YD, z), (0, 0, 1), [(.285, 0), (.285, .025), (.20, .050), (.004, .060)], 24, 'acero')
    P.box((BIS[0]-.02, YD-.09, z-.004), (BIS[0]+.06, YD+.09, z+.03), 'hierro', .004)
    if P.lv == 0: [P.cyl((.285*cos(a), YD+.285*sin(a), z-.03), (.285*cos(a), YD+.285*sin(a), z+.055), .016, 7, 'hierro') for a in (-2.2, -1.3, -.45, .45, 1.3, 2.2)]; P.tube([(.20, YD-.07, z+.035), (.24, YD-.07, z+.078), (.24, YD+.07, z+.078), (.20, YD+.07, z+.035)], .009, 6, 'acero', bend=.02)
def detalles(P):
    d1, d2 = P.lv == 0, P.lv < 2; bastidor(P)
    for M in (Matrix(), pl.ROT):
        P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'rect'); pl.enganche(P, -YT, 1.0); pl.estribo(P, W+.12, -YT+.10, .95, 1)
        if d2: P.box((1.16, -YT-.012, 1.20), (1.20, -YT+.03, 1.62), R, .003); P.box((1.10, -YT-.02, 1.48), (1.22, -YT-.008, 1.60), 'rojo', .003)                              # portasenales
    P.M = Matrix(); pl.freno(P, 2.6, -.55, .74); pl.freno(P, -1.5, .55, .74, -1) if d2 else None
    # ---- boca de carga y su plataforma
    P.lathe((0, YD, 3.92), (0, 0, 1), [(.249+.03, 0), (.279, ZD-3.92), (.31, ZD-3.92), (.31, ZD+.035-3.92), (.249, ZD+.035-3.92), (.249, .10), (.004, .09)] if d2 else [(.30, 0), (.30, .26), (.004, .30)], 24, 'acero'); zp = 4.10
    for s in (1, -1): rejilla(P, *sorted((s*.36, s*.86)), -.98, .60, zp)
    rejilla(P, -.36, .36, -.98, -.70, zp); rejilla(P, -.36, .36, .08, .60, zp)
    for y in (-.93, -.10, .55) if d2 else ():
        for s in (1, -1): P.viga((s*.84, y, zp-.03), (s*.62, y, T.pto(y, 1.114).z-.02), .05, .012, (0, 1, 0), B, 0)
    if d2:                                                                                    # valvulas de recuperacion de gases y de seguridad
        for x, y in ((.12, .36), (-.14, .36)): P.lathe((x, y, 3.95), (0, 0, 1), [(.075, 0), (.075, .14), (.10, .14), (.10, .17), (.06, .20), (.06, .25), (.004, .27)], 14, 'acero')
        P.tube([(-.10, .70, 4.0), (-.10, .70, 4.15), (-.10, 1.05, 4.15), (-.10, 1.05, 4.0)], .02, 8, R, bend=.05)
    # ---- pasarela hasta la escalera
    for a, b in ((-6.56, -5.03), (-4.95, -3.42), (-3.34, -1.80)):
        for s in (1, -1): rejilla(P, *sorted((s*.02, s*.30)), a, b, T.eje((a+b)/2)+T.R+.075)
        for y in (a+.15, b-.15) if d2 else ():
            for s in (1, -1): P.box((s*.26-.02, y-.02, T.eje(y)+T.R-.05), (s*.26+.02, y+.02, T.eje(y)+T.R+.05), B, 0)
    # ---- plataforma, escalera y freno de mano del extremo 1
    yl, z0 = -7.44, 1.24; rejilla(P, -1.12, 1.12, -YT+.02, -7.30, z0)
    for x in (-.24, .24): P.tube([(x, yl+.02, z0-.02), (x, yl+.02, 3.55), (x, -7.08, 4.245), (x, -6.72, 4.245), (x, -6.60, T.eje(6.6)+T.R)], .02, 8, R, bend=.08)
    n = 9 if d2 else 5
    for i in range(n): z = 1.55+(3.60-1.55)*i/(n-1); P.cyl((-.24, yl+.02, z), (.24, yl+.02, z), .013, 6, R)
    for y, z in ((-7.29, 3.80), (-7.15, 4.06)) if d2 else (): P.cyl((-.24, y, z), (.24, y, z), .013, 6, R)
    for x in (-.24, .24) if d2 else (): P.box((x-.012, yl+.03, 2.70), (x+.012, -T.L-T.H*(1-(abs(2.72-T.zl)/T.R)**2)**.5+.05, 2.735), R, 0)
    for s in (1, -1):
        P.tube([(s*1.10, -YT+.05, z0-.02), (s*1.10, -YT+.05, 2.24), (s*.42, -YT+.05, 2.24), (s*.42, -YT+.05, z0-.02)], .019, 8, R, bend=.09)
        if d2: P.cyl((s*.42, -YT+.05, 1.75), (s*1.10, -YT+.05, 1.75), .014, 6, R); P.tube([(s*1.12, -YT+.10, 1.0), (s*1.15, -7.62, 1.1), (s*1.15, -7.62, 1.92), (s*1.10, -YT+.05, 1.98)], .014, 6, R, bend=.04)
    P.cyl((.76, -7.60, z0-.02), (.76, -7.60, 2.14), .030, 10, R); P.cyl((.76, -7.60, 2.14), (.76, -7.60, 2.28), .018, 8, 'acero')                             # freno de estacionamiento
    if d2: P.viga((.76, -7.60, 2.27), (.54, -7.60, 2.27), .035, .014, (0, 0, 1), 'hierro', .003); P.cyl((.55, -7.60, 2.26), (.55, -7.60, 2.39), .015, 8, 'rojo'); P.box((.70, -7.66, 1.60), (.82, -7.54, 1.74), B, .008)
    # ---- desague: valvula de fondo, colector y las dos bocas laterales
    P.lathe((0, 0, FONDO+.03), (0, 0, -1), [(.16, 0), (.16, .10), (.21, .10), (.21, .14), (.13, .14), (.11, .42), (.004, .44)] if d2 else [(.16, 0), (.14, .44)], 16, B); P.cyl((-1.10, 0, .80), (1.10, 0, .80), .062, 14, B)
    for s in (1, -1):
        P.lathe((s*1.02, 0, .80), (s, 0, 0), [(.062, 0), (.10, 0), (.10, .03), (.075, .03), (.075, .11), (.095, .11), (.095, .17), (.004, .18)] if d2 else [(.10, 0), (.09, .17), (.004, .18)], 14, 'acero')
        if d2:
            P.box((s*.82, -.09, .71), (s*.94, .09, .89), 'hierro', .015); P.viga((s*.88, 0, .88), (s*1.10, .22*s, .95), .035, .012, (0, 0, 1), 'amarillo', .003); [P.cyl((s*1.215, k*.105, .80), (s*1.10, k*.10, .80), .009, 6, 'hierro') for k in (1, -1) if d1]
            P.box((s*1.0-.01, -.20, .74), (s*1.0+.01, -.17, ZL+.02), B, 0); P.box((s*1.0-.01, .17, .74), (s*1.0+.01, .20, ZL+.02), B, 0)
        pl.volante(P, (s*(W+.10), s*-3.55, .82), .17, s, 'rojo', .8); P.box((s*(W-.05), s*-3.55-.04, .76), (s*(W+.03), s*-3.55+.04, ZL+.02), R, .005)
        if d2: P.box((s*(W-.02), s*3.95-.10, .74), (s*(W+.005), s*3.95+.10, ZL+.01), R, .004); P.viga((s*(W+.02), s*3.95, .86), (s*(W+.02), s*3.95+.09, .75), .035, .012, (s, 0, 0), 'amarillo', .003)
    if d2:
        P.tube([(.38, -YT+.03, .90), (.38, -7.2, .90), (.70, -6.9, .905), (.70, 6.9, .905), (.38, 7.2, .90), (.38, YT-.03, .90)], .02, 7, B, bend=.15); [P.viga((0, e*.5, .66), (0, e*4.3, .60), .05, .025, (0, 0, 1), B, 0) for e in (1, -1)]
def pistas(O): pl.animar(O['Tapa'], 'Tapa_abrir', [(f, -2.0*(lambda v: v*v*(3-2*v))((f-1)/45)) for f in range(1, 47, 5)], 1)
def con_azul(f):
    """@azul es una zona del atlas: se resuelve aqui, con las mismas coordenadas que las demas zonas"""
    def g(P):
        f(P); az = [i for i, c in enumerate(P.c) if c == '@azul']
        for i in az: q = [P.v[k] for k in P.f[i]]; n = (q[1]-q[0]).cross(q[2]-q[0]); k = max(range(3), key=lambda a: abs(n[a])); r = [a for a in (1, 0, 2) if a != k]; P.uvq[i] = [tex.uv_zona(AZ, v[r[0]]+8, v[r[1]]+1.6) for v in q]; P.c[i] = '#uv'
    return g
PARTES = {'Caja': con_azul(caja), 'Detalles': con_azul(detalles), 'Tapa': tapa}
if __name__ == '__main__': print('volumen', round(T.volumen(), 1)); pl.generar('Renfe_RR92', 'RR92', SAL, tex, PIVOTES, PARTES, FONDO, pistas=pistas, giros={'Tapa': BIS})
