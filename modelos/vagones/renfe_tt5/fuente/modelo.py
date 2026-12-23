"""Tolva de cereales Renfe TT5 (Tagpp): geometria en tres niveles de detalle, UV, oclusion, grano y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente'))                        # pintura, material y exportacion, de la MM1
import comun as co; from mathutils import Vector as V, Matrix, noise
tex = co.cargar('texturas_tt5', AQUI+'/texturas.py'); P3 = co.P3; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z')

# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, BOCA_L, BOCA_A, DESC_L, DESC_A, DESC_Z = 14.16, 8.87, 4.25, 10.47, .50, .90, .80, .70
# ---- medidas tomadas del plano y la foto, o supuestas (ver README)
EMPATE, RR = 2.0, co.tt4.RR                     # bogie y ruedas de la TT4 (Y-21 los dos)
YB = PIVOTES/2; LC, YT, SX, S1, S0 = 5.31, 6.46, 1.30, 1.26, 1.03     # semilargo de la caja, cara de la traviesa, larguero (cara, arriba, abajo)
ZQ = 3.05                                       # arista donde la caja es mas ancha y arranca el testero inclinado
SEC = [(.72, DESC_A/2), (1.55, 1.25), (ZQ, 1.55), (3.64, 1.46), (4.06, 1.07), (4.14, .30)]    # seccion: altura y semiancho
YC = 1.80; Y0, Y1 = YC-DESC_L/2, YC+DESC_L/2; ZL = 1.81                # centro y bordes de cada boca de descarga; altura del lomo central
ancho = lambda z: float(np.interp(z, [q[0] for q in SEC], [q[1] for q in SEC]))
Lt = lambda z: Y1+(min(z, ZQ)-.72)*(LC-Y1)/(ZQ-.72)                     # semilargo interior a la altura z
lomo = lambda z: max(0, Y0*(ZL-z)/(ZL-.72))                             # donde empieza el hueco, junto al lomo central
T_ = .010; BIS = (-BOCA_A/2-.055, 4.165)                                # grueso de la chapa y eje de la tapa (x, z)

def tolva(P):
    lv = P.lv
    for (z0, w0), (z1, w1) in zip(SEC[1:], SEC[2:]):                    # costados y techo
        l0, l1 = Lt(z0), Lt(z1); nv = max(1, round(math.hypot(z1-z0, w1-w0)/.25))
        for s in (1, -1):
            for d in (0, T_):
                q = [(s*(w0-d), -l0+d, z0-d*(z0 > 3.7)), (s*(w0-d), l0-d, z0-d*(z0 > 3.7)), (s*(w1-d), l1-d, z1-d*(z1 > 3.7)), (s*(w1-d), -l1+d, z1-d*(z1 > 3.7))]; sg = 1 if d == 0 else -1
                uv = [(*tex.uv_zona(tex.TECHO, p[1]+LC+.4, .05+abs(abs(p[0])-.3)), 0) for p in q] if z1 > 4.1 and not d else None
                P.chapa(*q, 40 if not d else 12, nv, ('@lado' if not uv else '#uv') if not d else '@int', (s*sg, 0, .6*sg if z0 > 3 else -.1*sg), uv)
    for s in (1, -1):                                                   # faldon bajo el costado, hasta la vertical del bastidor
        P.box((s*1.20, -3.42, 1.548), (s*1.255, 3.42, 1.572), '@rojo', .004); P.box((s*1.085, -3.30, S1-.02), (s*1.10, 3.30, 1.56), '@sucio', 0)      # y chapa de cierre, remetida
    for e in (1, -1):
        q = [(x, e*LC, z) for x, z in [(w, z) for z, w in SEC[2:]]+[(-w, z) for z, w in SEC[2:][::-1]]]; q = q[::-1] if e > 0 else q       # testero vertical, mirando hacia fuera
        P.ab.add(P.npr); P.add(q, [tuple(range(len(q)))], '#uv', [[(*tex.uv_frente(x, z, e), 0) for x, _, z in q]])
        for za, zb in ((ZQ, 1.55), (1.55, .72)):                        # fondo inclinado y lomo central
            for d in (0, T_):
                sg = e if d == 0 else -e; P.chapa((-ancho(za), e*(Lt(za)-d), za), (ancho(za), e*(Lt(za)-d), za), (ancho(zb), e*(Lt(zb)-d), zb), (-ancho(zb), e*(Lt(zb)-d), zb), 6, 6, '@rojo' if d == 0 else '@int', (0, sg, -sg*e))
        for za, zb in ((ZL, 1.55), (1.55, .72)):
            for d in (0, T_):
                sg = -1 if d == 0 else 1; P.chapa((-ancho(za), e*(lomo(za)+d), za), (ancho(za), e*(lomo(za)+d), za), (ancho(zb), e*(lomo(zb)+d), zb), (-ancho(zb), e*(lomo(zb)+d), zb), 6, 4, '@sucio' if d == 0 else '@int', (0, sg*e, sg))
        for s in (1, -1):                                               # costados de cada embudo
            for d in (0, T_):
                sg = s if d == 0 else -s; P.chapa((s*(1.25-d), e*lomo(1.55), 1.55), (s*(1.25-d), e*Lt(1.55), 1.55), (s*(.40-d), e*Y1, .72), (s*(.40-d), e*Y0, .72), 6, 5, '@sucio' if d == 0 else '@int', (sg, 0, -.5*(1 if d == 0 else -1)))
        a, b = sorted((e*Y0, e*Y1))                                     # boca: marco, compuerta corredera y guias
        for x in (-1, 1): P.box((x*.40, a-.05, DESC_Z-.04), (x*.455, b+.05, .78), '@sucio', .004); P.box((x*.46, min(e*.30, e*(Y1+.25)), DESC_Z-.05), (x*.50, max(e*.30, e*(Y1+.25)), DESC_Z), '@sucio', .004)
        for y, k in ((a, -1), (b, 1)): P.box((-.455, min(y, y+k*.05), DESC_Z-.04), (.455, max(y, y+k*.05), .78), '@sucio', .004)
        P.box((-.45, a-.02, DESC_Z-.012), (.45, b+.02, .735), 'hierro', 0)
        if lv < 2: P.cyl((0, e*.12, .74), (0, e*Y0, .72), .028, 8, 'acero'); P.box((-.09, min(e*(Y0-.10), e*Y0), .69), (.09, max(e*(Y0-.10), e*Y0), .77), 'hierro', .006)      # husillo
        P.box((-1.50, min(e*(LC-.01), e*(LC+.035)), ZQ-.035), (1.50, max(e*(LC-.01), e*(LC+.035)), ZQ+.02), '@rojo', .005)                    # canto inferior del testero
        n = V((0, e, -(LC-Y1)/(ZQ-.72))).normalized()                   # nervios del fondo y viga entre los caballetes
        for x in (-1.05, -.35, .35, 1.05): P.viga(V((x, e*Lt(2.97), 2.97))+n*.035, V((x, e*Lt(2.52), 2.52))+n*.035, .06, .07, n, '@rojo')
        P.viga(V((-1.42, e*Lt(2.45), 2.45))+n*.055, V((1.42, e*Lt(2.45), 2.45))+n*.055, .17, .11, n, '@rojo', .008)
    # embocadura de la boca de carga
    for s in (1, -1): P.box((s*BOCA_A/2, -BOCA_L/2, 4.10), (s*(BOCA_A/2+.05), BOCA_L/2, 4.175), '@rojo', .004); P.box((s*(BOCA_A/2-.002), -BOCA_L/2, 4.09), (s*(BOCA_A/2+.002), BOCA_L/2, 4.13), '@int', 0)
    for e in (1, -1): P.box((-BOCA_A/2-.05, min(e*BOCA_L/2, e*(LC+.012)), 4.10), (BOCA_A/2+.05, max(e*BOCA_L/2, e*(LC+.012)), 4.175), '@rojo', .004)
    if lv < 2:
        for y in (-3.5, -1.75, 0, 1.75, 3.5): P.box((-BOCA_A/2, y-.015, 4.06), (BOCA_A/2, y+.015, 4.11), '@int', .003)       # tirantes

def tapa(P):
    """tapa articulada, cerrada; coordenadas del vagon (al montar se pasa el origen a la bisagra)"""
    R = [(-.295, 4.18), (-.295, 4.21), (-.10, 4.232), (.10, 4.232), (.295, 4.21), (.295, 4.15), (.283, 4.15), (.283, 4.195), (0, 4.215), (-.283, 4.195), (-.283, 4.18)]
    if P.lv == 2: R = [(-.295, 4.18), (-.295, 4.21), (0, 4.232), (.295, 4.21), (.295, 4.16)]
    P.prism(R, 'y', -BOCA_L/2-.04, BOCA_L/2+.04, '@techo', 0)
    for i in range(14):                                                 # refuerzos, como en el plano
        y = -BOCA_L/2+.02+i*(BOCA_L-.04)/13
        if P.lv < 2: P.viga((-.30, y, 4.222), (0, y, 4.24), .045, .02, (0, 0, 1), '@rojo', .003); P.viga((0, y, 4.24), (.30, y, 4.222), .045, .02, (0, 0, 1), '@rojo', .003)
        if P.lv == 0: P.cyl((BIS[0], y-.05, BIS[1]), (BIS[0], y+.05, BIS[1]), .014, 7, 'hierro'); P.box((.292, y-.018, 4.13), (.312, y+.018, 4.20), 'hierro', .003)       # bisagras y cierres

def marco(P, ext, hueco, x, th, col):
    """chapa en el plano YZ con un hueco; x = semiancho en funcion de la altura (con signo)"""
    c = V((sum(p[0] for p in hueco)/len(hueco), sum(p[1] for p in hueco)/len(hueco)))
    def corte(pol, a):
        d = V((cos(a), sin(a))); m = 0
        for i in range(len(pol)):
            p, q = V(pol[i])-c, V(pol[(i+1) % len(pol)])-c; k = q-p; D = d.x*-k.y+k.x*d.y
            if abs(D) < 1e-12: continue
            t = (p.x*-k.y+k.x*p.y)/D; u = (d.x*p.y-d.y*p.x)/D
            if -1e-6 <= u <= 1+1e-6 and t > m: m = t
        return c+d*m
    an = sorted({round(math.atan2(p[1]-c.y, p[0]-c.x), 5) for p in list(ext)+list(hueco)}); n = len(an); E_ = [corte(ext, a) for a in an]; H_ = [corte(hueco, a) for a in an]
    s = 1 if x(1) > 0 else -1; vs = [(x(p[1])-s*t, p[0], p[1]) for t in (0, th) for L in (E_, H_) for p in L]; fs = []
    for i in range(n):
        j = (i+1) % n; fs += [(i, j, n+j, n+i), (2*n+i, 3*n+i, 3*n+j, 2*n+j), (i, 2*n+i, 2*n+j, j), (n+i, n+j, 3*n+j, 3*n+i)]
    P.add(vs, fs, col)

def bastidor(P):
    lv = P.lv; d2 = lv < 2
    for s in (1, -1):
        P.chapa((s*SX, -YT+.1, S1), (s*SX, YT-.1, S1), (s*SX, YT-.1, S0), (s*SX, -YT+.1, S0), 50, 2, '@lado', (s, 0, 0)); P.box((s*(SX-.014), -YT+.1, S0), (s*(SX-.001), YT-.1, S1), '@rojo', 0)
        for z in ((S0, S0+.016), (S1-.016, S1)) if d2 else (): P.box((s*(SX-.10), -YT+.1, z[0]), (s*(SX+.004), YT-.1, z[1]), '@rojo', .003)
        for e in (1, -1):
            P.box((s*.16, min(e*2.9, e*(YT-.12)), 1.0), (s*.24, max(e*2.9, e*(YT-.12)), 1.24), '@sucio', 0) if d2 else None                                  # larguero central, solo sobre los bogies
            ext = [(3.02, S1), (5.24, S1), (4.70, 2.42), (4.60, 2.50), (4.50, 2.455), (3.33, 1.55)]; hu = co.geo.roundpoly([(4.36, 2.13), (4.79, 1.48), (3.74, 1.48)], [.10, .11, .09], (4, 2, 1)[lv])
            x = lambda z, s=s: s*(1.262+(z-1.55)*.2-.008)
            marco(P, [(e*a, b) for a, b in ext], [(e*a, b) for a, b in hu], x, .016, '@rojo')                                                    # caballete en A con su hueco
            P.viga((s*1.13, e*5.245, S1), (s*1.36, e*4.665, 2.50), .17, .016, (0, e, .45), '@rojo', .003)
            for y in (.77, 1.84, 2.95): P.prism([(s*1.02, S1), (s*1.285, S1), (s*1.245, 1.55), (s*1.10, 1.55)], 'y', e*y-.012, e*y+.012, '@rojo', 0)     # cartelas bajo el costado
            # poste del testero con su tornapunta
            P.viga((s*1.40, e*5.35, 3.02), (s*1.27, e*5.64, S1), .075, .075, (s, 0, 0), '@rojo', .006); P.viga((s*1.385, e*5.42, 2.55), (s*1.05, e*5.34, 3.0), .06, .05, (0, e, 0), '@rojo')
            P.tube([(s*1.30, e*4.80, 2.18), (s*1.30, e*5.86, 2.18), (s*1.30, e*5.86, S1-.02)], .021, 8, '@rojo', bend=.16)                        # pasamanos curvo
            if lv == 0: P.box((s*1.262, e*3.30-.10, 1.30), (s*1.285, e*3.30+.10, 1.52), '@rojo', .004); P.tube([(s*1.30, e*5.3, 1.05), (s*1.35, e*5.3, 1.02), (s*1.35, e*5.3, .95), (s*1.30, e*5.3, .94)], .011, 5, 'hierro', bend=.02, seg=2)
            # mando de la descarga desde el costado
            P.cyl((s*.10, e*.42, .86), (s*1.27, e*.42, .86), .025, 8, 'hierro') if d2 else None
            P.viga((s*1.27, e*.42, .90), (s*1.27, e*.62, .60), .055, .022, (s, 0, 0), 'amarillo', .004); P.box((s*1.18, e*.42-.05, .80), (s*1.235, e*.42+.05, S0), '@rojo', .004)
    P.box((-.16, -.13, .66), (.16, .13, 1.02), '@sucio', .012)                                                                                    # caja del mando central
    for y in (-YB, YB): P.box((-SX+.02, y-.24, .98), (SX-.02, y+.24, 1.245), '@sucio', .01); P.cyl((0, y, .84), (0, y, 1.0), .19, 14, '@sucio')
    for y in (-3.05, 3.05) if d2 else (): P.box((-SX+.02, y-.05, 1.05), (SX-.02, y+.05, 1.24), '@sucio', .004)
    P.box((-1.16, -.05, 1.0), (1.16, .05, 1.2), '@sucio', .004) if d2 else None
    if d2:
        for x in (.62,): P.tube([(x, -6.2, .98), (x, -3.3, .93), (x+.38, -2.8, .90), (x+.38, 2.8, .90), (x, 3.3, .93), (x, 6.2, .98)], .022, 7, '@sucio', bend=.2)      # tuberia de freno
        P.cyl((-.95, -3.4, .93), (-.95, 3.4, .93), .018, 6, '@sucio')

def extremo(P, uno):
    """un extremo completo, dibujado hacia -Y. El 1 lleva plataforma, escalera y equipo de freno"""
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; yt = -YT; yb = -TOPES/2
    P.box((-SX, yt, .92), (SX, yt+.13, 1.29), '@rojo', .010)            # traviesa
    for s in (1, -1):                                                   # topes
        x = .975*s; z = 1.06
        P.box((x-.20, yt-.022, z-.165), (x+.20, yt+.004, z+.165), '@rojo', .006); P.cyl((x, yt, z), (x, yt-.36, z), .135, 20, '@rojo', bev=.01 if d1 else 0)
        P.cyl((x, yt-.34, z), (x, yb+.055, z), .105, 18, 'grasa'); P.lathe((x, yb+.07, z), (0, -1, 0), [(.12, -.03), (.225, 0), (.23, .025), (.215, .043), (.12, .058), (0, .07)], 24, '@rojo'); P.lathe((x, yb+.0695, z), (0, -1, 0), [(.19, .0475), (.12, .059), (0, .0695)], 24, 'tope', False)
        if d1:
            for a in (-1, 1):
                for b in (-1, 1): P.bolt((x+a*.165, yt-.022, z+b*.13), (0, -1, 0), .018, 'hierro')
        P.tube([(1.27*s, yt+.03, .94), (1.27*s, yt+.01, .48), (.80*s, yt+.01, .48), (.80*s, yt+.03, .94)], .016, 7, '@rojo', bend=.05); P.box((.82*s, yt-.07, .47), (1.26*s, yt+.15, .492), '@sucio', .003)      # estribo
        P.tube([(1.0*s, yt-.03, .96), (1.0*s, yt-.14, .94), (.72*s, yt-.14, .94), (.72*s, yt-.03, .96)], .012, 6, 'acero', bend=.04) if d1 else None
        if d2:
            for k, sg in ((.36, 1), (.56, -1)):                         # mangas de freno
                x_ = k*s; P.cyl((x_, yt+.02, .90), (x_, yt-.12, .88), .028, 8, 'hierro'); P.tube([(x_, yt-.10, .88), (x_, yt-.22, .80), (x_+.03*sg, yt-.24, .55), (x_+.10*sg, yt-.14, .42), (x_+.15*sg, yt-.02, .52)], .024, 8, 'goma', bend=.12)
                P.box((x_-.012, yt-.08, .92), (x_+.012, yt, 1.02), 'naranja' if k < .5 else '@rojo', .003)
    P.box((-.09, yt-.24, 1.0), (.09, yt+.01, 1.12), 'hierro', .015); P.tube([(0, yt-.20, 1.08), (0, yt-.34, 1.13), (0, yt-.42, 1.09), (0, yt-.42, 1.01), (0, yt-.34, .98)], .034, 8, 'hierro', bend=.04)       # enganche
    if d2:
        for x in (-.075, .075): P.box((x-.012, yt-.28, .78), (x+.012, yt-.20, 1.07), 'hierro', .006)
        y = yt-.24; P.cyl((-.10, y, .79), (.10, y, .79), .025, 8, 'hierro'); P.cyl((0, y, .86), (0, y, .50), .021, 8, 'hierro'); P.cyl((-.10, y, .64), (.10, y, .64), .02, 8, 'hierro')
        P.tube([(-.06, y, .58), (-.07, y, .42), (0, y, .37), (.07, y, .42), (.06, y, .58)], .02, 7, 'hierro', bend=.05, seg=3)
    if not uno:                                                         # extremo 2: sin piso, con dos diagonales a la vista
        for s in (1, -1): P.viga((s*.20, -5.30, 1.17), (s*.98, yt+.12, 1.17), .13, .10, (0, 0, 1), '@rojo', .006); P.tube([(s*1.24, yt+.05, 1.27), (s*1.24, yt+.05, 2.02), (s*1.24, yt+.42, 2.02), (s*1.24, yt+.42, 1.24)], .019, 8, '@rojo', bend=.09)
        P.box((-SX+.02, -5.42, 1.08), (SX-.02, -5.28, 1.24), '@rojo', .006); return
    # piso estriado
    cu = lambda: [(*tex.uv_rect(tex.CHAPA, a, b), 0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; zp = S1+.022
    for x0, x1 in ((-1.26, -.42), (-.42, .42), (.42, 1.26)): P.chapa((x0, yt+.02, zp), (x1, yt+.02, zp), (x1, -5.30, zp), (x0, -5.30, zp), 1, 1, '#uv', (0, 0, 1), cu())
    P.box((-1.26, yt+.02, zp-.022), (1.26, -5.30, zp-.002), '@sucio', 0)
    # barandilla
    for x in (-1.25, -.42, .42, 1.25): P.box((x-.022, yt+.03, 1.24), (x+.022, yt+.074, 2.22), '@rojo', .004)
    P.box((-1.272, yt+.03, 2.20), (1.272, yt+.074, 2.235), '@rojo', .004)
    for s in (1, -1): P.box((s*1.228, yt+.05, 2.20), (s*1.272, yt+.50, 2.235), '@rojo', .004); P.box((s*1.228, yt+.46, 1.24), (s*1.272, yt+.504, 2.22), '@rojo', .004)
    # escalera hasta el techo
    a, b = V((0, -5.40, 4.12)), V((0, -5.90, zp)); X = (.52, .90)
    for x in X: P.viga(V((x, 0, 0))+a, V((x, 0, 0))+b, .05, .018, (1, 0, 0), '@rojo', .003); P.tube([(x, -5.40, 4.05), (x, -5.44, 4.21), (x, -5.22, 4.235), (x, -5.12, 4.10+.06*(x < .7))], .014, 6, '@rojo', bend=.08)
    for i in range(11): p = b.lerp(a, (i+.7)/11); P.cyl((X[0], p.y, p.z), (X[1], p.y, p.z), .013, 6, '@rojo')
    for t in (.62, .96) if d2 else (): p = b.lerp(a, t); [P.cyl((x, p.y, p.z), (x, -LC, p.z), .012, 6, '@rojo') for x in X if p.z > ZQ]
    # mando de la tapa: caja en lo alto, varilla y manivela
    P.box((-.36, -LC-.20, 3.93), (.02, -LC+.01, 4.20), '@rojo', .012); P.cyl((-.17, -LC-.12, 3.95), (-.17, -LC-.12, 2.78), .014, 7, '@rojo')
    P.box((-.21, -LC-.14, 3.16), (-.13, -LC, 3.20), 'hierro', .003); P.tube([(-.17, -LC-.12, 2.80), (-.17, -LC-.12, 2.72), (-.42, -LC-.12, 2.72), (-.42, -LC-.12, 2.62)], .015, 7, 'hierro', bend=.03); P.cyl((-.42, -LC-.12, 2.64), (-.42, -LC-.12, 2.52), .022, 8, 'hierro')
    # freno: calderin a lo largo, cilindro, distribuidor y tubos
    P.cyl((-.62, -5.42, 1.62), (-.62, -4.05, 1.62), .245, 24, '@rojo', bev=.045)
    for y in (-5.05, -4.40): P.box((-.80, y-.03, 1.24), (-.44, y+.03, 1.45), '@rojo', .004); P.lathe((-.62, y-.03, 1.62), (0, 1, 0), [(.246, 0), (.256, 0), (.256, .06), (.246, .06)], 24, '@rojo', False) if d2 else None
    P.cyl((.58, -5.30, 1.55), (.58, -4.70, 1.55), .175, 20, '@rojo', bev=.03); P.cyl((.58, -4.70, 1.55), (.58, -4.30, 1.50), .03, 8, 'acero'); P.box((.50, -5.1, 1.24), (.66, -4.9, 1.42), '@rojo', .004)
    P.box((-.14, -5.36, 1.27), (.20, -5.05, 1.66), '@sucio', .02)
    if d2:
        P.cyl((.03, -5.2, 1.66), (.03, -5.2, 1.78), .09, 12, '@sucio', bev=.01 if d1 else 0); P.tube([(-.62, -5.42, 1.62), (-.62, -5.55, 1.62), (-.30, -5.55, 1.50), (-.14, -5.25, 1.45)], .017, 6, '@sucio', bend=.1)
        P.tube([(.20, -5.2, 1.5), (.40, -5.45, 1.5), (.58, -5.45, 1.55), (.58, -5.30, 1.55)], .017, 6, '@sucio', bend=.08); P.tube([(.03, -5.2, 1.78), (.03, -5.5, 1.9), (.03, -5.7, 1.6), (.03, -5.7, 1.26)], .015, 6, '@sucio', bend=.1)
        P.box((-.95, -5.52, 1.28), (-.92, -5.24, 1.86), '@rojo', .003); P.box((.90, -5.80, zp), (1.12, -5.62, zp+.34), '@sucio', .012)
    # freno de estacionamiento
    P.box((-.86, yt+.14, S1), (-.78, yt+.22, 1.98), '@rojo', .006); P.cyl((-.82, yt+.18, 1.98), (-.82, yt+.18, 2.10), .02, 8, 'acero'); P.tube([(-.82, yt+.18, 2.09), (-.60, yt+.18, 2.09), (-.60, yt+.18, 2.20)], .015, 7, '@rojo', bend=.03)

# ================= GRANO =================
def carga(lv, mat):
    nx, ny = ((18, 90), (8, 36), (4, 12))[lv]; m = .03; vs = []; v0 = []; uv = []      # ny par: la fila central cae sobre el lomo
    def alt(x, y):
        z = 3.90-.46*abs(x)**1.15-.10*max(0, abs(y)-4.3)
        if lv < 2: z += .05*noise.fractal(V((x*1.1, y*.8, 3.)), .8, 2., 3)
        return z
    for j in range(ny+1):
        for i in range(nx+1):
            u = i/nx*2-1; t = j/ny*2-1; y = t*(LC-m); x = u*1.3
            for _ in range(6): z = alt(x, y); x = u*(ancho(z)-m)
            y_ = t*(Y1-m); z_ = ZL-(ZL-.72)*abs(y_)/Y0-.006 if abs(y_) < Y0 else .716     # vacia: escondido bajo la chapa del lomo y de la compuerta
            vs.append((x, y, z)); v0.append((u*(DESC_A/2-m), y_, z_)); uv.append((x/.6, y/.6))
    W = nx+1; fs = [(j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('Carga'); me.from_pydata(vs, [], fs); me.materials.append(mat); U = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices): U.data[li].uv = uv[vi]
    o = bpy.data.objects.new('Carga', me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='Vaciado'); k.data.foreach_set('co', np.array(v0, np.float32).ravel()); k.value = 0; return o
def mat_grano(nombre='Grano'):
    m = bpy.data.materials.new('M_'+nombre); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .75
    def tx(t, cs): n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{SAL}/T_{nombre}_{t}.png'); n.image.colorspace_settings.name = cs; return n.outputs[0]
    nm = N.new('ShaderNodeNormalMap'); L.new(tx('Normal', 'Non-Color'), nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal']); L.new(tx('Color', 'sRGB'), b.inputs['Base Color']); return m

# ================= MONTAJE =================
def animar(o, nombre, claves, eje):
    """claves = [(fotograma, angulo)]; deja la accion en una pista NLA y la pieza en reposo"""
    act = bpy.data.actions.new(f'{nombre}|{o.name}'); o.animation_data_create(); o.animation_data.action = act
    for t, a in claves: r = [0, 0, 0]; r[eje] = a; o.rotation_euler = r; o.keyframe_insert('rotation_euler', frame=t)
    for fc in [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = nombre; st = tr.strips.new(nombre, 1, act); st.action_slot = slot; tr.mute = True; o.rotation_euler = (0, 0, 0)

def montar(lv, mat, mg):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo('Renfe_TT5'); root.empty_display_size = 2; ob = lambda P, n: co.objeto(P, n, mat, tex)
    P = P3(lv); tolva(P); caja = ob(P, 'Caja'); P = P3(lv); bastidor(P); extremo(P, True); P.M = ROT; extremo(P, False); det = ob(P, 'Detalles')
    P = P3(lv); P.M = Matrix.Translation((-BIS[0], 0, -BIS[1])); tapa(P); P.c = ['@rojo' if c == '@techo' else c for c in P.c]; ta = ob(P, 'Tapa'); ta.location = (BIS[0], 0, BIS[1]); ca = carga(lv, mg)
    for o in (caja, det, ta, ca): o.parent = root
    P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); co.tt4.bogie(P); b1 = ob(P, 'Bogie_1'); b2 = bpy.data.objects.new('Bogie_2', b1.data); sc.collection.objects.link(b2)
    b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); P = P3(lv); co.tt4.eje(P); e0 = ob(P, 'Eje_1'); ejes = [e0]
    for i in (2, 3, 4): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for b in (b1, b2): b.parent = root
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-EMPATE/2, EMPATE/2, EMPATE/2, -EMPATE/2)): e.parent = b; e.location = (0, y, 0)
    objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, ca)
    if lv == 0:
        sc.render.fps = 30; sc.frame_end = 46
        for i, e in enumerate(ejes): animar(e, 'Ruedas_avance', [(t, (1 if i < 2 else -1)*2*pi*(t-1)/30) for t in range(1, 32, 5)], 0)
        animar(ta, 'Tapa_abrir', [(1+45*k/9, -math.radians(ABRE)*(3*(k/9)**2-2*(k/9)**3)) for k in range(10)], 1)
    return co.nivel(objs, f'LOD{lv}', lv)
ABRE = 115                                       # grados que gira la tapa al abrirse

def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'TT5'); mg = mat_grano()
    for lv in (0, 1, 2):
        c = montar(lv, mat, mg); co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_TT5_LOD{lv}.glb', lv == 0)
    co.guardar_blend(SAL+'/Renfe_TT5.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
